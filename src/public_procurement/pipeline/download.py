from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener

from .discovery import DiscoveryError, _NoRedirect, _host_in, _load_catalog
from .presentation import present_download


class DownloadError(Exception):
    pass


REQUIRED_XLSX_MEMBERS = {"[Content_Types].xml", "xl/workbook.xml"}
BLOCK_SIZE = 1024 * 1024


@dataclass
class StreamResult:
    size: int
    attempts: int
    status_code: int
    headers: dict[str, str]


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _safe_filename(value: Any) -> str:
    name = str(value or "")
    if not name or Path(name).name != name or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.xlsx", name, re.I):
        raise DownloadError("El nombre observado no es un nombre de archivo XLSX seguro.")
    return name


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(BLOCK_SIZE), b""):
            digest.update(block)
    return digest.hexdigest()


def _validate_xlsx(path: Path) -> dict[str, bool]:
    if not path.is_file() or path.stat().st_size == 0:
        raise DownloadError("El archivo descargado está vacío.")
    with path.open("rb") as handle:
        first = handle.read(1024)
    if first.lstrip().lower().startswith((b"<html", b"<!doctype html", b"<?xml")) or b"<html" in first.lower():
        raise DownloadError("La respuesta parece HTML o un mensaje de error, no un XLSX.")
    if not first.startswith(b"PK"):
        raise DownloadError("El archivo no tiene firma ZIP (PK).")
    try:
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise DownloadError("El ZIP descargado está corrupto.")
            if not REQUIRED_XLSX_MEMBERS.issubset(set(archive.namelist())):
                raise DownloadError("El ZIP es válido, pero no tiene la estructura mínima de XLSX.")
    except zipfile.BadZipFile as error:
        raise DownloadError("El archivo con firma ZIP no es un ZIP válido.") from error
    return {"zip_signature": True, "valid_zip": True, "xlsx_structure": True}


def _atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as handle:
            value = json.load(handle)
    except (OSError, json.JSONDecodeError) as error:
        raise DownloadError(f"No se pudo leer el manifiesto {path}: {error}") from error
    if not isinstance(value, dict):
        raise DownloadError(f"El manifiesto {path} debe ser un objeto JSON.")
    return value


def _source_records(source_manifest: dict[str, Any], year: int, required_ids: set[str], selected: str | None) -> list[dict[str, Any]]:
    if source_manifest.get("manifest_version") != 2 or source_manifest.get("year") != year:
        raise DownloadError("El manifiesto de fuentes no es v2 o no corresponde al año solicitado.")
    records = source_manifest.get("sources")
    if not isinstance(records, list):
        raise DownloadError("El manifiesto de fuentes no contiene una lista sources válida.")
    by_id = {record.get("dataset_id"): record for record in records if isinstance(record, dict) and record.get("year") == year}
    missing = sorted(required_ids - set(by_id))
    unresolved = sorted(dataset_id for dataset_id in required_ids if dataset_id in by_id and by_id[dataset_id].get("status") != "resolved")
    if missing or unresolved:
        detail = ", ".join([*(f"ausente: {item}" for item in missing), *(f"no resuelta: {item}" for item in unresolved)])
        raise DownloadError(f"El manifiesto de fuentes está incompleto: {detail}.")
    if selected:
        if selected not in required_ids:
            raise DownloadError(f"Dataset no reconocido: {selected}.")
        return [by_id[selected]]
    return [by_id[dataset_id] for dataset_id in sorted(required_ids)]


class StreamingDownloader:
    def __init__(self, timeout_seconds: int, user_agent: str, max_size_bytes: int, retries: int, backoff_seconds: float, sleep: Callable[[float], None] = time.sleep) -> None:
        self.timeout_seconds = timeout_seconds
        self.headers = {"User-Agent": user_agent}
        self.max_size_bytes = max_size_bytes
        self.retries = retries
        self.backoff_seconds = backoff_seconds
        self.sleep = sleep
        self.opener = build_opener(_NoRedirect())

    def stream_to(self, url: str, temporary: Path, conditional_headers: dict[str, str] | None = None) -> StreamResult:
        last_error: Exception | None = None
        for attempt in range(1, self.retries + 1):
            try:
                request = Request(url, headers={**self.headers, **(conditional_headers or {})}, method="GET")
                with self.opener.open(request, timeout=self.timeout_seconds) as response:
                    if response.status != 200 or response.geturl() != url:
                        raise DownloadError(f"La descarga respondió HTTP {response.status} o redireccionó inesperadamente.")
                    size = 0
                    with temporary.open("wb") as output:
                        while block := response.read(BLOCK_SIZE):
                            size += len(block)
                            if size > self.max_size_bytes:
                                raise DownloadError("La descarga excede el tamaño máximo configurado.")
                            output.write(block)
                return StreamResult(size, attempt, response.status, dict(response.headers.items()))
            except HTTPError as error:
                if error.code == 304:
                    return StreamResult(0, attempt, 304, dict(error.headers.items()) if error.headers else {})
                last_error = error
                temporary.unlink(missing_ok=True)
                if attempt >= self.retries or error.code < 500:
                    break
                self.sleep(self.backoff_seconds * attempt)
            except (HTTPError, URLError, TimeoutError, OSError, DownloadError) as error:
                last_error = error
                temporary.unlink(missing_ok=True)
                transient = isinstance(error, (URLError, TimeoutError)) or (isinstance(error, HTTPError) and error.code >= 500)
                if attempt >= self.retries or not transient:
                    break
                self.sleep(self.backoff_seconds * attempt)
        raise DownloadError(f"No se pudo descargar el recurso después de {self.retries} intento(s): {last_error}")


def _header(headers: dict[str, str], name: str) -> str | None:
    return next((value for key, value in headers.items() if key.lower() == name.lower()), None)


def _remote_metadata(headers: dict[str, str], status_code: int) -> dict[str, Any]:
    etag = _header(headers, "ETag")
    content_length = _header(headers, "Content-Length")
    return {
        "etag": etag,
        "etag_is_weak": bool(etag and etag.strip().startswith("W/")),
        "last_modified": _header(headers, "Last-Modified"),
        "content_length": int(content_length) if content_length and content_length.isdigit() else None,
        "remote_status_code": status_code,
    }


def _conditional_headers(previous: dict[str, Any]) -> tuple[dict[str, str], str]:
    headers: dict[str, str] = {}
    etag = previous.get("etag")
    if etag and not previous.get("etag_is_weak"):
        headers["If-None-Match"] = str(etag)
    if previous.get("last_modified"):
        headers["If-Modified-Since"] = str(previous["last_modified"])
    if "If-None-Match" in headers:
        return headers, "conditional_etag"
    if "If-Modified-Since" in headers:
        return headers, "conditional_last_modified"
    return headers, "download_and_compare_hash"


def _archive_existing(path: Path, digest: str) -> None:
    archive = path.parent / "versions"
    archive.mkdir(exist_ok=True)
    stamp = _utc_now().replace(":", "").replace("-", "")
    os.replace(path, archive / f"{path.stem}.{stamp}.{digest[:12]}{path.suffix}")


def download(catalog: dict[str, Any], source_manifest: dict[str, Any], year: int, raw_root: Path, previous_manifest: dict[str, Any] | None = None, dataset: str | None = None, downloader: StreamingDownloader | None = None) -> dict[str, Any]:
    sources = [source for source in catalog["sources"] if source.get("enabled", True) and source.get("year") == year]
    if not sources:
        raise DownloadError(f"No hay fuentes habilitadas para el año {year} en el catálogo seleccionado. Añade entradas verificadas con year: {year} o utiliza otro catálogo mediante --catalog.")
    required_ids = {source["id"] for source in sources}
    records = _source_records(source_manifest, year, required_ids, dataset)
    source_by_id = {source["id"]: source for source in sources}
    policy = catalog.get("download_policy", {})
    downloader = downloader or StreamingDownloader(int(policy.get("timeout_seconds", 60)), catalog["request_policy"]["user_agent"], int(policy.get("max_size_bytes", 1_000_000_000)), int(policy.get("max_attempts", 3)), float(policy.get("backoff_seconds", 1)))
    allowed_final = set(catalog["trust"]["allowed_final_domains"])
    previous = {item.get("dataset_id"): item for item in (previous_manifest or {}).get("downloads", []) if isinstance(item, dict)}
    downloads: list[dict[str, Any]] = []
    for record in records:
        started = _utc_now()
        dataset_id = record["dataset_id"]
        entry: dict[str, Any] = {"dataset_id": dataset_id, "year": year, "source_manifest_version": 2, "source_url": record.get("resolved_url"), "relative_path": None, "observed_filename": record.get("observed_filename"), "size_bytes": None, "previous_sha256": None, "sha256": None, "etag": None, "etag_is_weak": None, "last_modified": None, "content_length": None, "remote_check_method": None, "remote_status_code": None, "content_changed": None, "download_started_at_utc": started, "download_finished_at_utc": None, "attempts": 0, "status": "error", "validation": None, "error": None}
        temporary: Path | None = None
        try:
            url = str(record.get("resolved_url") or "")
            if not _host_in(url, allowed_final):
                raise DownloadError("La URL resuelta no pertenece a un dominio institucional final permitido.")
            filename = _safe_filename(record.get("observed_filename"))
            source = source_by_id[dataset_id]
            expected = source.get("expected_filename")
            if expected and filename.casefold() != str(expected).casefold():
                raise DownloadError("El nombre observado no coincide con el archivo esperado para el dataset.")
            target = raw_root / "oece" / dataset_id / f"year={year}" / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            entry["relative_path"] = target.as_posix()
            prior = previous.get(dataset_id, {})
            local_digest: str | None = None
            if target.exists():
                try:
                    validation = _validate_xlsx(target)
                    local_digest = _sha256(target)
                    entry["previous_sha256"] = local_digest
                    if prior.get("source_url") == url:
                        headers, method = _conditional_headers(prior)
                        temporary = target.with_name(target.name + ".part")
                        temporary.unlink(missing_ok=True)
                        streamed = downloader.stream_to(url, temporary, headers)
                        metadata = _remote_metadata(streamed.headers, streamed.status_code)
                        entry.update(metadata)
                        entry["remote_check_method"] = method + ("_304" if streamed.status_code == 304 else "_download")
                        entry["attempts"] = streamed.attempts
                        if streamed.status_code == 304:
                            entry.update({"size_bytes": target.stat().st_size, "sha256": local_digest, "validation": validation, "status": "skipped_unchanged", "content_changed": False})
                            temporary.unlink(missing_ok=True)
                            downloads.append(entry)
                            continue
                        validation = _validate_xlsx(temporary)
                        digest = _sha256(temporary)
                        if digest == local_digest:
                            temporary.unlink(missing_ok=True)
                            entry.update({"size_bytes": target.stat().st_size, "sha256": local_digest, "validation": validation, "status": "skipped_unchanged", "content_changed": False})
                            downloads.append(entry)
                            continue
                        _archive_existing(target, local_digest)
                        os.replace(temporary, target)
                        entry.update({"size_bytes": target.stat().st_size, "sha256": digest, "validation": validation, "status": "updated", "content_changed": True})
                        downloads.append(entry)
                        continue
                except DownloadError:
                    pass
            temporary = target.with_name(target.name + ".part")
            temporary.unlink(missing_ok=True)
            streamed = downloader.stream_to(url, temporary)
            if streamed.status_code == 304:
                raise DownloadError("El servidor respondió 304 pero no existe una copia local válida para conservar.")
            entry.update(_remote_metadata(streamed.headers, streamed.status_code))
            entry["remote_check_method"] = "initial_download"
            validation = _validate_xlsx(temporary)
            digest = _sha256(temporary)
            status = "downloaded"
            if target.exists():
                old_digest = _sha256(target) if target.is_file() else "invalid"
                if old_digest == digest:
                    temporary.unlink(missing_ok=True)
                    status = "skipped_unchanged"
                else:
                    _archive_existing(target, old_digest)
                    os.replace(temporary, target)
                    status = "updated"
            else:
                os.replace(temporary, target)
            entry.update({"size_bytes": target.stat().st_size, "sha256": digest, "validation": validation, "status": status, "attempts": streamed.attempts, "content_changed": None if status == "downloaded" else status == "updated"})
        except DownloadError as error:
            if temporary:
                temporary.unlink(missing_ok=True)
            entry["error"] = str(error)
        finally:
            entry["download_finished_at_utc"] = _utc_now()
        downloads.append(entry)
    counts = {status: sum(item["status"] == status for item in downloads) for status in ("downloaded", "skipped_unchanged", "updated", "error")}
    return {"manifest_version": 1, "year": year, "generated_at_utc": _utc_now(), "source_manifest_version": 2, "summary": {"downloaded": counts["downloaded"], "skipped": counts["skipped_unchanged"], "updated": counts["updated"], "failed": counts["error"]}, "downloads": downloads}


def run_download(catalog_path: Path, source_manifest_path: Path, year: int, raw_root: Path, output: Path, dataset: str | None = None, quiet: bool = False) -> int:
    try:
        catalog = _load_catalog(catalog_path)
        source_manifest = _load_json(source_manifest_path)
        previous = _load_json(output) if output.exists() else None
        manifest = download(catalog, source_manifest, year, raw_root, previous, dataset)
    except (DiscoveryError, DownloadError, KeyError, OSError) as error:
        print(f"Error de descarga: {error}", file=sys.stderr)
        return 2
    _atomic_json(output, manifest)
    present_download(manifest, source_manifest_path, output, quiet)
    return 1 if manifest["summary"]["failed"] else 0

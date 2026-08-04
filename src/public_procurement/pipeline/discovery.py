from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

import yaml

from .presentation import present_discovery


class DiscoveryError(Exception):
    pass


@dataclass
class HttpResult:
    url: str
    status: int
    headers: dict[str, str]
    body: str = ""
    method: str = "GET"
    content: bytes = b""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        return None


def _header(headers: dict[str, str], name: str) -> str | None:
    return next((value for key, value in headers.items() if key.lower() == name.lower()), None)


def _mojibake_score(text: str) -> int:
    return sum(text.count(marker) for marker in ("Ã", "Â", "â€", "ðŸ"))


def _repair_mojibake(text: str) -> str:
    if _mojibake_score(text) == 0:
        return text
    for legacy_encoding in ("latin-1", "windows-1252"):
        try:
            repaired = text.encode(legacy_encoding).decode("utf-8")
        except (UnicodeDecodeError, UnicodeEncodeError):
            continue
        if _mojibake_score(repaired) < _mojibake_score(text):
            return repaired
    return text


def decode_html(payload: bytes, headers: dict[str, str]) -> str:
    """Decode HTML using declared transport/document encodings before safe fallbacks."""
    content_type = _header(headers, "Content-Type") or ""
    declared = re.search(r"charset\s*=\s*[\"']?([^;\s\"']+)", content_type, re.I)
    meta = re.search(rb"<meta[^>]+charset\s*=\s*[\"']?([^\s\"'/>;]+)", payload[:4096], re.I)
    encodings = [declared.group(1) if declared else None, meta.group(1).decode("ascii", "ignore") if meta else None, "utf-8", "windows-1252"]
    for encoding in dict.fromkeys(item for item in encodings if item):
        try:
            return _repair_mojibake(payload.decode(encoding))
        except (LookupError, UnicodeDecodeError):
            continue
    return _repair_mojibake(payload.decode("utf-8", errors="replace"))


class UrllibClient:
    def __init__(self, timeout: int, user_agent: str) -> None:
        self.timeout = timeout
        self.headers = {"User-Agent": user_agent}
        self.opener = build_opener(_NoRedirect())

    def request(self, url: str, method: str = "GET", headers: dict[str, str] | None = None) -> HttpResult:
        request_headers = {**self.headers, **(headers or {})}
        request = Request(url, headers=request_headers, method=method)
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                response_headers = dict(response.headers.items())
                content = response.read() if method == "GET" else b""
                body = decode_html(content, response_headers) if method == "GET" and "Range" not in request_headers else ""
                return HttpResult(response.geturl(), response.status, response_headers, body, method, content)
        except HTTPError as error:
            response_headers = dict(error.headers.items()) if error.headers else {}
            content = error.read() if method == "GET" and "Range" not in request_headers else b""
            body = decode_html(content, response_headers) if content else ""
            return HttpResult(error.geturl(), error.code, response_headers, body, method, content)
        except (URLError, TimeoutError) as error:
            raise DiscoveryError(str(error.reason if isinstance(error, URLError) else error)) from error


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict[str, Any]] = []
        self.links: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.stack.append({"tag": tag, "attrs": dict(attrs), "text": ""})

    def handle_data(self, data: str) -> None:
        for node in self.stack:
            node["text"] += data

    def handle_endtag(self, tag: str) -> None:
        if not self.stack:
            return
        node = self.stack.pop()
        if tag == "a" and node["attrs"].get("href"):
            context = " ".join(parent["text"] for parent in self.stack[-3:])
            self.links.append({"href": node["attrs"]["href"], "text": " ".join(node["text"].split()), "context": " ".join(context.split())})


def _host_in(url: str, allowed_domains: set[str]) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "https" and (parsed.hostname or "").lower() in allowed_domains


def _find_link(html: str, landing_page: str, source: dict[str, Any], year: int) -> tuple[str, str, str]:
    parser = LinkParser()
    parser.feed(html)
    label = (source.get("link_label") or "").casefold()
    candidates = [link for link in parser.links if str(year) in link["context"] and (not label or label in link["text"].casefold())]
    if not candidates:
        raise DiscoveryError(f"No se encontró enlace para {year} con la etiqueta configurada.")
    link = candidates[0]
    return urljoin(landing_page, link["href"]), link["text"], link["context"]


def _probe(client: UrllibClient, url: str) -> HttpResult:
    result = client.request(url, "HEAD")
    if result.status in {403, 405, 501}:
        result = client.request(url, "GET", {"Range": "bytes=0-1023"})
    return result


def _redirect_location(result: HttpResult, from_url: str) -> str | None:
    location = _header(result.headers, "Location")
    return urljoin(from_url, location) if location else None


def _resolve_redirects(client: UrllibClient, published_url: str, redirect_domains: set[str], final_domains: set[str], max_redirects: int) -> tuple[HttpResult, list[dict[str, Any]]]:
    if not _host_in(published_url, redirect_domains):
        raise DiscoveryError("El enlace publicado no pertenece a un redireccionador permitido.")
    current = published_url
    seen = {current}
    chain: list[dict[str, Any]] = []
    for _ in range(max_redirects + 1):
        probe = _probe(client, current)
        if 300 <= probe.status < 400:
            if len(chain) >= max_redirects:
                raise DiscoveryError("Se excedió el máximo de redirecciones permitido.")
            target = _redirect_location(probe, current)
            if not target:
                raise DiscoveryError("La redirección no declaró una ubicación de destino.")
            chain.append({"status_code": probe.status, "from_url": current, "to_url": target})
            if urlparse(target).scheme != "https":
                raise DiscoveryError("La cadena de redirección degradó HTTPS a HTTP o usa un esquema no permitido.")
            if target in seen:
                raise DiscoveryError("Se detectó un ciclo de redirecciones.")
            seen.add(target)
            if _host_in(target, redirect_domains):
                current = target
                continue
            if _host_in(target, final_domains):
                final = _probe(client, target)
                if 300 <= final.status < 400:
                    current = target
                    continue
                return final, chain
            raise DiscoveryError("El destino de la redirección no pertenece a un dominio institucional permitido.")
        return probe, chain
    raise DiscoveryError("Se excedió el máximo de redirecciones permitido.")


def _observed_filename(result: HttpResult) -> str | None:
    disposition = _header(result.headers, "Content-Disposition") or ""
    match = re.search(r"filename\*?=(?:UTF-8''|[\"'])?([^;\"']+)", disposition, re.I)
    return (match.group(1).strip() if match else Path(urlparse(result.url).path).name) or None


def _validate_resource(source: dict[str, Any], year: int, result: HttpResult, filename: str | None) -> str:
    if result.status >= 400:
        raise DiscoveryError(f"El recurso respondió HTTP {result.status}.")
    value = " ".join(filter(None, [urlparse(result.url).path, filename or ""])).casefold()
    if str(year) not in value:
        raise DiscoveryError("La URL o el nombre final no corresponde al año solicitado.")
    tokens = [str(token).casefold() for token in source.get("dataset_tokens", [])]
    if not tokens or not any(token in value for token in tokens):
        raise DiscoveryError("La URL o el nombre final no corresponde al dataset esperado.")
    expected_filename = source.get("expected_filename")
    if expected_filename and filename and filename.casefold() != str(expected_filename).casefold():
        raise DiscoveryError("El nombre final no corresponde al archivo esperado.")
    content_type = (_header(result.headers, "Content-Type") or "").casefold()
    if not ((filename or "").casefold().endswith(".xlsx") or ".xlsx" in urlparse(result.url).path.casefold() or "spreadsheetml" in content_type or result.content.startswith(b"PK")):
        raise DiscoveryError("No hay evidencia suficiente de que el recurso sea un XLSX.")
    if result.content.startswith(b"PK"):
        return "zip_signature"
    if (filename or "").casefold().endswith(".xlsx") or ".xlsx" in urlparse(result.url).path.casefold():
        return "xlsx_filename_or_url"
    return "spreadsheet_content_type"


def _record(source: dict[str, Any], year: int, client: UrllibClient, official_domains: set[str], redirect_domains: set[str], final_domains: set[str], max_redirects: int, checked_at: str) -> dict[str, Any]:
    record: dict[str, Any] = {"dataset_id": source["id"], "year": year, "landing_page_url": source.get("landing_page"), "published_url": None, "redirect_chain": [], "resolved_url": None, "final_domain": None, "expected_filename": source.get("expected_filename"), "observed_filename": None, "content_type": None, "verification_method": None, "checked_at_utc": checked_at, "status": "error", "evidence": None, "error": None}
    landing_page = source.get("landing_page")
    if not landing_page:
        record["error"] = "La fuente obligatoria no tiene página de aterrizaje configurada."
        return record
    if not _host_in(landing_page, official_domains):
        record["error"] = "La página de aterrizaje no pertenece a un dominio oficial permitido o no usa HTTPS."
        return record
    try:
        page = client.request(landing_page)
        if page.status >= 400:
            raise DiscoveryError(f"La página de aterrizaje respondió HTTP {page.status}.")
        published_url, link_text, context = _find_link(page.body, page.url, source, year)
        record["published_url"] = published_url
        record["evidence"] = {"method": "html_year_section", "link_text": link_text, "section_text": context}
        final, chain = _resolve_redirects(client, published_url, redirect_domains, final_domains, max_redirects)
        record["redirect_chain"] = chain
        if not _host_in(final.url, final_domains):
            raise DiscoveryError("La URL final no pertenece a un dominio institucional permitido o no usa HTTPS.")
        filename = _observed_filename(final)
        record["resolved_url"] = final.url
        record["final_domain"] = (urlparse(final.url).hostname or "").lower()
        record["observed_filename"] = filename
        record["content_type"] = _header(final.headers, "Content-Type")
        record["verification_method"] = _validate_resource(source, year, final, filename)
        record["status"] = "resolved"
    except DiscoveryError as error:
        record["error"] = str(error)
    return record


def discover(catalog: dict[str, Any], year: int, client: UrllibClient, checked_at: str | None = None) -> dict[str, Any]:
    trust = catalog["trust"]
    official_domains = set(trust["official_landing_domains"])
    redirect_domains = set(trust["allowed_redirect_domains"])
    final_domains = set(trust["allowed_final_domains"])
    max_redirects = int(catalog["request_policy"].get("max_redirects", 5))
    checked_at = checked_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    sources = sorted((source for source in catalog["sources"] if source.get("enabled", True) and source.get("year") == year), key=lambda source: source["id"])
    if not sources:
        raise DiscoveryError(f"No hay fuentes habilitadas para el año {year} en configs/sources.yml. Añade entradas verificadas con year: {year} o utiliza un catálogo alternativo mediante --catalog.")
    return {"manifest_version": 2, "year": year, "generated_at_utc": checked_at, "sources": [_record(source, year, client, official_domains, redirect_domains, final_domains, max_redirects, checked_at) for source in sources]}


def _load_catalog(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        catalog = yaml.safe_load(handle)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("sources"), list) or not isinstance(catalog.get("trust"), dict):
        raise DiscoveryError("El catálogo debe contener trust y una lista sources.")
    return catalog


def run_discovery(catalog_path: Path, year: int, output: Path | None = None, quiet: bool = False) -> int:
    try:
        catalog = _load_catalog(catalog_path)
        policy = catalog["request_policy"]
        manifest = discover(catalog, year, UrllibClient(policy["timeout_seconds"], policy["user_agent"]))
    except (DiscoveryError, KeyError, OSError, yaml.YAMLError) as error:
        print(f"Error de descubrimiento: {error}", file=sys.stderr)
        return 2
    destination = output or Path("data/manifests") / f"source_links_{year}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    present_discovery(manifest, catalog_path, destination, quiet)
    missing = [item["dataset_id"] for item in manifest["sources"] if item["status"] != "resolved"]
    if missing:
        print("Fuentes obligatorias no resueltas: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0

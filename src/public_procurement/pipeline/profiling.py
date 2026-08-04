from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from .download import DownloadError, _load_json, _validate_xlsx
from .presentation import present_profile


PROFILE_VERSION = "1.0"
CARDINALITY_LIMIT = 10_000
SAMPLE_LIMIT = 5
HEADER_SCAN_ROWS = 20


class ProfileError(Exception):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def _normalise(value: str) -> str:
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", value.casefold())).strip("_")


def _safe_source(entry: dict[str, Any], root: Path) -> Path:
    relative = Path(str(entry.get("relative_path") or ""))
    if relative.is_absolute() or ".." in relative.parts:
        raise ProfileError("La ruta relativa del manifiesto no es segura.")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ProfileError("La ruta del manifiesto sale del repositorio.")
    if not path.exists():
        raise ProfileError("El archivo fuente indicado por el manifiesto no existe.")
    try:
        _validate_xlsx(path)
    except DownloadError as error:
        raise ProfileError(str(error)) from error
    if _sha256(path) != entry.get("sha256"):
        raise ProfileError("El SHA-256 del archivo no coincide con el manifiesto de descarga.")
    return path


def _header(rows: list[tuple[Any, ...]]) -> tuple[int | None, list[str], str, dict[str, Any]]:
    best_index, best_values, best_score = None, [], -1
    for index, row in enumerate(rows):
        values = ["" if value is None else str(value).strip() for value in row]
        nonempty = [value for value in values if value]
        score = len(nonempty) + len(set(value.casefold() for value in nonempty)) / 10
        if nonempty and score > best_score:
            best_index, best_values, best_score = index, values, score
    if best_index is None:
        return None, [], "low", {"reason": "No se observaron filas no vacías."}
    nonempty = [value for value in best_values if value]
    duplicates = len(nonempty) != len(set(value.casefold() for value in nonempty))
    confidence = "high" if len(nonempty) >= 2 and not duplicates else "medium" if nonempty else "low"
    return best_index + 1, best_values, confidence, {"scanned_rows": len(rows), "nonempty_cells": len(nonempty), "duplicates": duplicates}


def _profile_sheet(sheet: Any) -> dict[str, Any]:
    initial = []
    iterator = sheet.iter_rows(values_only=True)
    for _ in range(HEADER_SCAN_ROWS):
        try: initial.append(next(iterator))
        except StopIteration: break
    header_row, headers, confidence, evidence = _header(initial)
    if not header_row:
        return {"name": sheet.title, "state": sheet.sheet_state, "declared_dimensions": sheet.calculate_dimension(), "rows_traversed": len(initial), "nonempty_rows": 0, "columns_observed": 0, "header": {"row": None, "confidence": confidence, "evidence": evidence}, "columns": [], "samples": []}
    width = len(headers)
    stats = [{"position": i + 1, "original_name": name or None, "suggested_normalized_name": _normalise(name) if name else None, "header_empty": not bool(name), "header_duplicate": bool(name and sum(value.casefold() == name.casefold() for value in headers) > 1), "non_null_count": 0, "empty_string_count": 0, "trimmed_whitespace_count": 0, "types": Counter(), "distinct": set(), "cardinality_exact": True, "frequencies": Counter(), "examples": [], "text_min_length": None, "text_max_length": None, "numeric_min": None, "numeric_max": None, "date_min": None, "date_max": None} for i, name in enumerate(headers)]
    samples, traversed, nonempty_rows = [], len(initial), 0
    for row in iterator:
        traversed += 1
        values = list(row[:width]) + [None] * max(0, width - len(row))
        if any(value not in (None, "") for value in values):
            nonempty_rows += 1
            if len(samples) < SAMPLE_LIMIT: samples.append(values)
        for index, value in enumerate(values):
            item = stats[index]
            if value is None: continue
            if isinstance(value, str) and not value: item["empty_string_count"] += 1; continue
            item["non_null_count"] += 1; item["types"][type(value).__name__] += 1
            if isinstance(value, str):
                item["trimmed_whitespace_count"] += value != value.strip()
                length = len(value); item["text_min_length"] = length if item["text_min_length"] is None else min(item["text_min_length"], length); item["text_max_length"] = length if item["text_max_length"] is None else max(item["text_max_length"], length)
            if isinstance(value, (int, float)) and not isinstance(value, bool): item["numeric_min"] = value if item["numeric_min"] is None else min(item["numeric_min"], value); item["numeric_max"] = value if item["numeric_max"] is None else max(item["numeric_max"], value)
            if isinstance(value, (date, datetime)): item["date_min"] = min(filter(None, [item["date_min"], value])); item["date_max"] = max(filter(None, [item["date_max"], value]))
            text = str(value)
            if len(item["distinct"]) < CARDINALITY_LIMIT: item["distinct"].add(text)
            else: item["cardinality_exact"] = False
            if item["cardinality_exact"]: item["frequencies"][text] += 1
            if len(item["examples"]) < SAMPLE_LIMIT and text not in item["examples"]: item["examples"].append(text)
    columns = []
    for item in stats:
        count = item.pop("non_null_count"); distinct = item.pop("distinct"); freq = item.pop("frequencies"); types = item.pop("types")
        unique = len(distinct); name = item["original_name"] or ""
        item.update({"non_null_count": count, "null_count": max(0, nonempty_rows - count), "null_percentage": round(100 * max(0, nonempty_rows - count) / nonempty_rows, 2) if nonempty_rows else 0, "types_observed": dict(types), "cardinality": unique, "frequent_values": freq.most_common(5) if item["cardinality_exact"] and unique <= 50 else [], "uniqueness_percentage": round(100 * unique / count, 2) if count else 0, "null_tokens": [sample for sample in item["examples"] if sample.strip().upper() in {"NULL", "N/A", "SIN DATO", "-"}], "identifier_hint": bool(re.search(r"(ruc|codigo|código|id|procedimiento|contrato|item|ítem)", name, re.I)) and count > 0, "date_hint": bool(re.search(r"fecha|date", name, re.I)) or bool(item["date_min"]), "amount_hint": bool(re.search(r"monto|importe|valor|precio", name, re.I))})
        columns.append(item)
    return {"name": sheet.title, "state": sheet.sheet_state, "declared_dimensions": sheet.calculate_dimension(), "rows_traversed": traversed, "nonempty_rows": nonempty_rows, "columns_observed": width, "header": {"row": header_row, "values": headers, "confidence": confidence, "evidence": evidence}, "columns": columns, "samples": samples}


def profile_entry(entry: dict[str, Any], root: Path, year: int) -> dict[str, Any]:
    path = _safe_source(entry, root)
    workbook = load_workbook(path, read_only=True, data_only=False)
    try: sheets = [_profile_sheet(workbook[name]) for name in workbook.sheetnames]
    finally: workbook.close()
    return {"profile_version": PROFILE_VERSION, "dataset_id": entry["dataset_id"], "year": year, "relative_path": entry["relative_path"], "observed_filename": entry["observed_filename"], "size_bytes": path.stat().st_size, "sha256": entry["sha256"], "profiled_at_utc": datetime.now(timezone.utc).isoformat(), "parameters": {"header_scan_rows": HEADER_SCAN_ROWS, "cardinality_limit": CARDINALITY_LIMIT, "sample_limit": SAMPLE_LIMIT}, "sheets": sheets}


def run_profile(manifest_path: Path, year: int, root: Path, output_root: Path, report_root: Path, dataset: str | None = None, quiet: bool = False) -> int:
    try:
        manifest = _load_json(manifest_path)
        if manifest.get("year") != year: raise ProfileError("El manifiesto de descargas no corresponde al año solicitado.")
        entries = [item for item in manifest.get("downloads", []) if item.get("status") in {"downloaded", "updated", "skipped_unchanged"}]
        if any(item.get("year") != year for item in entries): raise ProfileError("El manifiesto de descargas contiene entradas de otro año.")
        if dataset: entries = [item for item in entries if item.get("dataset_id") == dataset]
        if not entries: raise ProfileError("No hay datasets exitosos para perfilar.")
        profiles = [profile_entry(entry, root, year) for entry in entries]
        for profile in profiles:
            target = output_root / f"year={year}" / profile["dataset_id"] / "profile.json"
            _atomic(target, json.dumps(profile, ensure_ascii=False, indent=2, default=str) + "\n")
            main = next((sheet for sheet in profile["sheets"] if sheet["columns_observed"]), profile["sheets"][0])
            report = f"# Perfil: {profile['dataset_id']}\n\n- Archivo: `{profile['observed_filename']}`\n- SHA-256: `{profile['sha256']}`\n- Hoja principal: {main['name']}\n- Encabezado candidato: fila {main['header']['row']} ({main['header']['confidence']})\n- Filas no vacías: {main['nonempty_rows']}\n- Columnas: {main['columns_observed']}\n\n## Columnas\n\n" + "\n".join(f"- `{column['original_name']}`: nulos {column['null_percentage']}%, tipos {column['types_observed']}" for column in main["columns"])
            _atomic(report_root / f"year={year}" / f"{profile['dataset_id']}.md", report + "\n")
        summary = {"year": year, "profile_version": PROFILE_VERSION, "datasets": [{"dataset_id": p["dataset_id"], "sheets": [{"name": s["name"], "rows": s["nonempty_rows"], "columns": s["columns_observed"]} for s in p["sheets"]] } for p in profiles]}
        _atomic(output_root / f"year={year}" / "summary.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        _atomic(report_root / f"year={year}" / "summary.md", f"# Resumen de perfiles {year}\n\n" + "\n".join(f"- {item['dataset_id']}" for item in summary["datasets"]) + "\n")
    except (ProfileError, DownloadError, OSError, KeyError) as error:
        print(f"Error de perfilado: {error}", file=sys.stderr); return 2
    present_profile(summary, manifest_path, output_root, report_root, quiet)
    return 0

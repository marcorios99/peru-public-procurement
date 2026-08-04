from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any


def format_size(size_bytes: int | None) -> str:
    if size_bytes is None:
        return "size unavailable"
    value = float(size_bytes)
    if value < 1024:
        return f"{int(value)} bytes"
    for unit in ("KiB", "MiB", "GiB"):
        value /= 1024
        if value < 1024 or unit == "GiB":
            return f"{value:.1f} {unit}"
    return f"{value:.1f} TiB"


def _emit(lines: list[str], quiet: bool) -> None:
    if not quiet:
        print("\n".join(lines))


def present_discovery(manifest: dict[str, Any], catalog: Path, output: Path, quiet: bool = False) -> None:
    sources = manifest["sources"]
    lines = [f"Discovering sources for catalog year {manifest['year']}", f"Catalog: {catalog}", ""]
    for item in sources:
        if item["status"] == "resolved":
            lines.extend([f"[resolved] {item['dataset_id']} -> {item['observed_filename']}", f"           final domain: {item['final_domain']}"])
        else:
            lines.append(f"[failed] {item['dataset_id']}: {item.get('error') or 'unknown error'}")
    resolved = sum(item["status"] == "resolved" for item in sources)
    lines.extend(["", f"Source manifest: {output}", f"Completed: {resolved} resolved, {len(sources) - resolved} failed"])
    _emit(lines, quiet)


def _revalidation_label(method: str | None) -> str | None:
    if method == "conditional_etag_304":
        return "conditional ETag / 304"
    if method == "conditional_last_modified_304":
        return "conditional Last-Modified / 304"
    if method:
        return method.replace("_", " ")
    return None


def present_download(manifest: dict[str, Any], source_manifest: Path, output: Path, quiet: bool = False) -> None:
    entries = manifest["downloads"]
    unchanged_only = entries and all(item["status"] == "skipped_unchanged" for item in entries)
    action = "Revalidating" if unchanged_only else "Downloading"
    lines = [f"{action} datasets for catalog year {manifest['year']}", f"Source manifest: {source_manifest}", ""]
    labels = {"downloaded": "downloaded", "updated": "updated", "skipped_unchanged": "unchanged", "error": "failed"}
    for item in entries:
        lines.append(f"[{labels[item['status']]}] {item['dataset_id']}")
        if item.get("relative_path"):
            lines.append(f"             {item['relative_path']}")
        if item["status"] == "error":
            lines.append(f"             {item.get('error') or 'unknown error'}")
        else:
            lines.append(f"             {format_size(item.get('size_bytes'))}")
            method = _revalidation_label(item.get("remote_check_method"))
            if method and item["status"] != "downloaded":
                lines.append(f"             {method}")
            if item["status"] == "updated":
                lines.append("             previous version preserved")
    summary = manifest["summary"]
    lines.extend(["", f"Download manifest: {output}", f"Completed: {summary['downloaded']} downloaded, {summary['updated']} updated, {summary['skipped']} unchanged, {summary['failed']} failed"])
    _emit(lines, quiet)


def present_profile(summary: dict[str, Any], manifest_path: Path, output_root: Path, report_root: Path, quiet: bool = False) -> None:
    datasets = summary["datasets"]
    year = summary["year"]
    lines = [f"Profiling datasets for catalog year {year}", f"Download manifest: {manifest_path}", ""]
    for dataset in datasets:
        sheets = dataset["sheets"]
        dataset_id = dataset["dataset_id"]
        rows = sum(sheet["rows"] for sheet in sheets)
        columns = max((sheet["columns"] for sheet in sheets), default=0)
        suffix = "sheet" if len(sheets) == 1 else "sheets"
        json_path = output_root / f"year={year}" / dataset_id / "profile.json"
        report_path = report_root / f"year={year}" / f"{dataset_id}.md"
        lines.extend([f"[profiled] {dataset_id}", f"           {len(sheets)} {suffix}, {rows:,} rows, {columns} columns", f"           JSON: {json_path}", f"           Markdown: {report_path}"])
    lines.extend(["", f"Profile summary: {output_root / f'year={year}' / 'summary.json'}", f"Report summary: {report_root / f'year={year}' / 'summary.md'}", f"Completed: {len(datasets)} profiled, 0 failed"])
    _emit(lines, quiet)

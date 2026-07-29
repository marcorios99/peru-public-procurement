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
from urllib.request import Request, build_opener

import yaml


class DiscoveryError(Exception):
    pass


@dataclass
class HttpResult:
    url: str
    status: int
    headers: dict[str, str]
    body: str = ""
    method: str = "GET"


class UrllibClient:
    def __init__(self, timeout: int, user_agent: str) -> None:
        self.timeout = timeout
        self.headers = {"User-Agent": user_agent}
        self.opener = build_opener()

    def request(self, url: str, method: str = "GET", headers: dict[str, str] | None = None) -> HttpResult:
        request_headers = {**self.headers, **(headers or {})}
        request = Request(url, headers=request_headers, method=method)
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                body = response.read().decode(response.headers.get_content_charset() or "utf-8", errors="replace") if method == "GET" and "Range" not in request_headers else ""
                return HttpResult(response.geturl(), response.status, dict(response.headers.items()), body, method)
        except HTTPError as error:
            body = error.read().decode(error.headers.get_content_charset() or "utf-8", errors="replace") if method == "GET" else ""
            return HttpResult(error.geturl(), error.code, dict(error.headers.items()), body, method)
        except (URLError, TimeoutError) as error:
            raise DiscoveryError(str(error.reason if isinstance(error, URLError) else error)) from error


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict[str, Any]] = []
        self.links: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = {"tag": tag, "attrs": dict(attrs), "text": ""}
        self.stack.append(node)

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


def _official(url: str, allowed_hosts: set[str]) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in allowed_hosts or any(host.endswith("." + allowed) for allowed in allowed_hosts)


def _find_link(html: str, landing_page: str, source: dict[str, Any], year: int) -> tuple[str, str, str]:
    parser = LinkParser()
    parser.feed(html)
    label = (source.get("link_label") or "").casefold()
    candidates = []
    for link in parser.links:
        if str(year) not in link["context"]:
            continue
        if label and label not in link["text"].casefold():
            continue
        candidates.append(link)
    if not candidates:
        raise DiscoveryError(f"No se encontró enlace para {year} con la etiqueta configurada.")
    link = candidates[0]
    return urljoin(landing_page, link["href"]), link["text"], link["context"]


def _probe(client: UrllibClient, url: str) -> HttpResult:
    result = client.request(url, "HEAD")
    if result.status in {403, 405, 501}:
        result = client.request(url, "GET", {"Range": "bytes=0-0"})
    return result


def _record(source: dict[str, Any], year: int, client: UrllibClient, allowed_hosts: set[str], checked_at: str) -> dict[str, Any]:
    record: dict[str, Any] = {
        "dataset_id": source["id"], "year": year, "landing_page": source.get("landing_page"),
        "found_url": None, "resolved_url": None, "file_name": None, "content_type": None,
        "checked_at_utc": checked_at, "status": "error", "evidence": None, "error": None,
    }
    landing_page = source.get("landing_page")
    if not landing_page:
        record["error"] = "La fuente obligatoria no tiene página de aterrizaje configurada."
        return record
    if not _official(landing_page, allowed_hosts):
        record["error"] = "La página de aterrizaje no pertenece a un dominio oficial permitido."
        return record
    try:
        page = client.request(landing_page)
        if page.status >= 400:
            raise DiscoveryError(f"La página de aterrizaje respondió HTTP {page.status}.")
        found_url, link_text, context = _find_link(page.body, page.url, source, year)
        record["found_url"] = found_url
        record["evidence"] = {"method": "html_year_section", "link_text": link_text, "section_text": context}
        if not _official(found_url, allowed_hosts):
            raise DiscoveryError("El enlace encontrado no pertenece a un dominio oficial permitido.")
        probe = _probe(client, found_url)
        record["resolved_url"] = probe.url
        record["content_type"] = probe.headers.get("Content-Type")
        record["file_name"] = Path(urlparse(probe.url).path).name or None
        if not _official(probe.url, allowed_hosts):
            raise DiscoveryError("La URL final no pertenece a un dominio oficial permitido.")
        if probe.status >= 400:
            raise DiscoveryError(f"El recurso respondió HTTP {probe.status}.")
        record["status"] = "resolved"
    except DiscoveryError as error:
        record["error"] = str(error)
    return record


def discover(catalog: dict[str, Any], year: int, client: UrllibClient, checked_at: str | None = None) -> dict[str, Any]:
    if year != 2025:
        raise DiscoveryError("Este proyecto solo admite descubrimiento para 2025.")
    allowed_hosts = set(catalog["allowed_hosts"])
    checked_at = checked_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    sources = sorted((s for s in catalog["sources"] if s.get("enabled", True) and s.get("year") == year), key=lambda s: s["id"])
    records = [_record(source, year, client, allowed_hosts, checked_at) for source in sources]
    return {"manifest_version": 1, "year": year, "generated_at_utc": checked_at, "sources": records}


def _load_catalog(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        catalog = yaml.safe_load(handle)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("sources"), list):
        raise DiscoveryError("El catálogo debe contener una lista sources.")
    return catalog


def run_discovery(catalog_path: Path, year: int, output: Path | None = None) -> int:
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
    missing = [item["dataset_id"] for item in manifest["sources"] if item["status"] != "resolved"]
    if missing:
        print("Fuentes obligatorias no resueltas: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0

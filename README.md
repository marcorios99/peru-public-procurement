# Peru Public Procurement Data Pipeline

English | [Español](README.es.md)

## Overview

Reproducible Python pipeline to discover, validate, download, version and profile Peru's public procurement open datasets.

It works with five OECE/SEACE datasets identified by the official source as the 2025 edition or partition: procurement notices or calls, awards, contracts, individual suppliers, and consortia and their members.

The `2025` label identifies the official catalogued files. Individual rows may contain dates before or after calendar year 2025, according to the meaning of each source column.

## Features

- Official landing-page discovery with separate allowlists for landing, redirect and final domains.
- HTTPS-only redirect chains; TinyURL is accepted only as an intermediary published by an official page.
- Streaming downloads with explicit timeouts, retries, file-size limits and `.part` temporary files.
- Rejection of HTML and invalid payloads, ZIP/XLSX structural validation, SHA-256 calculation and atomic publication.
- Preservation of replaced files in `versions/`.
- ETag and Last-Modified conditional requests, with SHA-256 comparison when reliable remote validators are unavailable.
- Traceable JSON manifests.
- Read-only Excel profiling with header, type, null, cardinality and sample statistics, emitted as JSON and Markdown.
- Automated tests.

## Pipeline flow

```text
Official OECE/SEACE pages
        ↓
Source discovery and trust validation
        ↓
Source manifest
        ↓
Validated and versioned XLSX download
        ↓
Raw files and download manifest
        ↓
Read-only profiling
        ↓
JSON profiles and Markdown reports
```

## Requirements

- Python 3.10 or newer.
- Network access to the official sources when running discovery or download.

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install for normal use:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

For development and testing, install the optional test dependency instead:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Run the commands in order from the repository root:

```bash
python -m public_procurement.pipeline --help
python -m public_procurement.pipeline discover-sources --year 2025
python -m public_procurement.pipeline download --year 2025
python -m public_procurement.pipeline profile --year 2025
```

`--help` shows the available commands and options. `discover-sources` resolves official links and writes the source manifest without downloading complete XLSX files. `download` consumes that manifest, revalidates remote resources and writes the raw files plus a download manifest. `profile` consumes the download manifest and writes JSON profiles and Markdown reports without modifying raw XLSX files.

## Generated files

Generated data is intentionally ignored by Git:

```text
data/manifests/source_links_2025.json
data/manifests/downloads_2025.json
data/raw/oece/<dataset>/year=2025/
data/profiling/year=2025/
reports/profiling/year=2025/
```

All generated files are ignored by Git. `data/raw/` is immutable after an accepted XLSX is published. The manifests describe the most recent execution, profiles can be regenerated, and datasets are downloaded directly from the configured official sources. Profiles and reports are derived evidence, not transformed datasets or data contracts.

## Trust and integrity model

```text
Official landing page
        ↓
Published TinyURL (intermediary only)
        ↓
Allowed institutional final domain
```

Only configured official landing pages, approved redirect intermediaries and institutional final domains are trusted. TinyURL is not an official source: it is acceptable only when extracted from official HTML. Every hop must use HTTPS, the full chain is recorded, and the download validates structure and SHA-256. A locally valid copy is never skipped solely because its URL and local hash match a previous manifest: every run contacts the remote server.

When a strong ETag or Last-Modified value is available, the downloader sends `If-None-Match` and/or `If-Modified-Since`; `304 Not Modified` confirms that the remote resource is unchanged. Without reliable validators, it downloads to a temporary file and compares SHA-256. `Content-Length` is recorded as metadata but is never sufficient proof of equality.

## Testing

```bash
python -m pytest
```

## Official data sources

The pipeline uses the [OECE Open Data Portal](https://www.gob.pe/14272-acceder-al-portal-de-datos-abiertos-del-oece), based on information registered in SEACE. Source URLs, domain allowlists and request policies are declared in `configs/sources.yml`.

## Scope and limitations

The workflow is currently tested with the catalogued 2025 edition files. Official pages can change, and the pipeline may require adjustments if their HTML or source configuration changes. Profiles are exploratory, and column suggestions are not data contracts.

This project does not define relationships, clean or transform data, unify datasets, load a database, provide an API, dashboard or query interface, or replace institutional portals and tools. It is not an official OECE tool and does not claim that all rows belong to calendar year 2025.

## Project status

Version `0.1.0` provides the reproducible ingestion and profiling pipeline. See [the project documentation](docs/00-project-status.md) for operational status, architecture, sources and decisions.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

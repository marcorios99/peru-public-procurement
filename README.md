# Peru Public Procurement Data Pipeline

English | [Español](README.es.md)

## Overview

Reproducible Python pipeline to discover, validate, download, version and profile Peru's public procurement open datasets.

It works with five OECE/SEACE datasets for each explicitly configured catalog edition: procurement notices or calls, awards, contracts, individual suppliers, and consortia and their members. The original verified edition is 2025; 2024 is also configured and verified.

An edition label identifies official catalogued files. Individual rows may contain dates before or after that calendar year, according to the meaning of each source column.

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

By default, each command prints a concise per-dataset result and the paths of generated manifests, raw files, profiles and reports. Use `--quiet` to suppress successful progress output while keeping errors and exit codes.

## Adding another catalog year

`--year` does not make the pipeline invent sources. The requested year must have explicit entries in `configs/sources.yml`, one per dataset and year; its URLs, link labels and expected filenames must be verified on official pages. The logical source identity is `year + id` and outputs are separated automatically by year. An unconfigured year fails before any network request. Use `--catalog` to select an alternative verified catalog.

```yaml
sources:
  - id: convocatoria
    year: 2024
    landing_page: "https://bi.seace.gob.pe/pentaho/api/repos/%3Apublic%3Aportal%3Adatosabiertosconvocatorias.html/content?password=key&userid=public"
    link_label: "DESCARGAR TODOS LOS PROCESOS"
    expected_filename: "CONOSCE_CONVOCATORIAS2024_0.xlsx"
    dataset_tokens: ["convocatoria"]
    enabled: true
```

## Generated files

Generated data is intentionally ignored by Git:

```text
data/manifests/source_links_<year>.json
data/manifests/downloads_<year>.json
data/raw/oece/<dataset>/year=<year>/
data/profiling/year=<year>/
reports/profiling/year=<year>/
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

The workflow is configurable by catalog edition and currently verified for 2024 and 2025. It does not support every OECE/SEACE edition automatically. Official pages can change, and an edition may require adjusted labels, filenames or source configuration. Profiles are exploratory, and column suggestions are not data contracts.

This project does not define relationships, clean or transform data, unify datasets, load a database, provide an API, dashboard or query interface, or replace institutional portals and tools. It is not an official OECE tool. It does not claim that all rows belong to the calendar year indicated by the selected catalog edition.

## Project status

Version `0.2.0` provides the reproducible ingestion and profiling pipeline. See [the project documentation](docs/00-project-status.md) for operational status, architecture, sources and decisions.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

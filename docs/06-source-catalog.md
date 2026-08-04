# Official source catalog

## Primary source

The pipeline uses the [OECE Open Data Portal](https://www.gob.pe/14272-acceder-al-portal-de-datos-abiertos-del-oece), based on information registered in SEACE.

The portal publishes procurement datasets, is updated monthly, and documents its own coverage conditions. The pipeline preserves those source files; it does not replace the portal or reinterpret their contents.

## Catalogued datasets

| Internal ID | Dataset | Catalog edition | Status |
| --- | --- | ---: | --- |
| `convocatoria` | Procurement notices or calls | 2025 | Configured |
| `adjudicacion` | Awards | 2025 | Configured |
| `contrato` | Contracts | 2025 | Configured |
| `proveedor` | Individual awarded suppliers | 2025 | Configured |
| `consorcio` | Consortia and their members | 2025 | Configured |

`2025` identifies the official edition or partition selected by the catalog. It does not guarantee that every internal date value belongs to calendar year 2025.

## Discovery and trust boundaries

The source catalog is declared in `configs/sources.yml`. It separates:

- `official_landing_domains`: institutional pages from which links are extracted;
- `allowed_redirect_domains`: intermediaries, currently `tinyurl.com`;
- `allowed_final_domains`: institutional servers that host the XLSX files.

An intermediary is never an official source. It is accepted only when an official landing page published the link and the chain ends at an allowed institutional domain. The resolver requires HTTPS, records each redirect, limits redirect count and detects cycles. It probes with `HEAD`, falling back to a small range `GET` when needed, without downloading a complete XLSX.

The source manifest records landing page, published URL, redirect chain, resolved URL, final domain, observed filename, content type, validation method, timestamp and errors.

## Download and versioning

`python -m public_procurement.pipeline download --year 2025` consumes only a resolved source manifest. It streams each source into a `.part` file, applies explicit timeouts, retry limits and a 1 GB size limit, rejects HTML responses, validates the ZIP and XLSX structure, calculates SHA-256, and atomically publishes the accepted original.

Raw files are kept without transformation under:

```text
data/raw/oece/<dataset>/year=2025/<observed-name>.xlsx
```

`data/manifests/downloads_2025.json` records URL, relative path, size, hash, timestamps, attempts, state and validation. If content changes, the previous original is preserved under `versions/` before the new file is published. A corrupt local file is never accepted.

## Remote revalidation

A valid local copy is never skipped solely because its URL and local hash match a previous manifest: every execution contacts the remote server.

When the previous run provides a strong ETag or Last-Modified validator, the downloader sends `If-None-Match` and/or `If-Modified-Since`. A `304 Not Modified` confirms the remote resource has not changed and permits `skipped_unchanged` without transferring the XLSX.

A weak ETag is retained as evidence but is not trusted alone. When reliable validators are absent or a new representation is returned, the downloader streams a temporary file and compares SHA-256. Equal hashes retain the original; different hashes preserve the old version and publish the new one as `updated`. `Content-Length` is auxiliary metadata, never sufficient proof of equality.

## Profiling

`python -m public_procurement.pipeline profile --year 2025` consumes the download manifest, revalidates each XLSX and SHA-256, and opens the file with `openpyxl` in read-only mode. It writes atomic JSON profiles to `data/profiling/year=2025/` and Markdown reports to `reports/profiling/year=2025/`; both locations are ignored by Git.

Headers, normalized-name proposals and identifier observations are descriptive profiling output, not data contracts or relationship conclusions.

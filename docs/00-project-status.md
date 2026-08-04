# Project status

## Current release

**0.1.0 — reproducible ingestion and profiling pipeline.**

The repository discovers official sources, validates provenance and redirects, downloads and revalidates XLSX files, preserves replaced versions, and produces reproducible profiles for the five OECE/SEACE catalogued 2025 datasets. Raw files remain immutable; profiles are descriptive evidence, not transformations or data contracts.

The 0.1.0 scope is implemented: no additional product layers are planned within this repository scope.

The repository is distributed under the [MIT License](../LICENSE).

The `2025` designation refers to the edition or partition identified by the official catalog. It does not guarantee that every date stored inside every row belongs to calendar year 2025.

## Operational workflow

1. Run `discover-sources --year 2025` to refresh the source manifest.
2. Run `download --year 2025` to revalidate and retain the official XLSX files.
3. Run `profile --year 2025` to regenerate JSON profiles and Markdown reports.
4. Review generated artifacts without modifying source files.

`tinyurl.com` is accepted only as an intermediary published directly by an official page. It is never an official source or trusted final destination.

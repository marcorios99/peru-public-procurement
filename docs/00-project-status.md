# Project status

## Current release

**0.2.0 — reproducible ingestion and profiling pipeline.**

The repository discovers official sources, validates provenance and redirects, downloads and revalidates XLSX files, preserves replaced versions, and produces reproducible profiles for the five datasets of each configured OECE/SEACE catalog edition. Editions 2024 and 2025 are verified. Raw files remain immutable; profiles are descriptive evidence, not transformations or data contracts.

The original ingestion and profiling scope is implemented: no additional product layers are planned within this repository scope.

The 0.2.0 release adds catalog-configured multi-year execution and concise terminal reporting without changing source, download or profiling artifact formats.

The repository is distributed under the [MIT License](../LICENSE).

An edition designation refers to the partition identified by the official catalog. It does not guarantee that every date stored inside every row belongs to that calendar year.

## Operational workflow

1. Run `discover-sources --year <year>` for a configured edition to refresh the source manifest.
2. Run `download --year <year>` to revalidate and retain the official XLSX files.
3. Run `profile --year <year>` to regenerate JSON profiles and Markdown reports.
4. Review generated artifacts without modifying source files.

`tinyurl.com` is accepted only as an intermediary published directly by an official page. It is never an official source or trusted final destination.

# Scope and semantics

## Catalog scope

The pipeline handles five OECE/SEACE datasets for each explicitly configured catalog edition: procurement notices or calls, awards, contracts, individual awarded suppliers, and consortia and their members.

This designation applies to the official files selected by the catalog. Internal date columns can represent events before or after the labeled calendar year, depending on their source-specific meaning.

## In scope

- Official page and link discovery.
- Provenance, HTTPS and redirect validation.
- Safe, revalidatable and idempotent XLSX download.
- ZIP/XLSX validation, SHA-256, atomic publication and replaced-version preservation.
- Traceable source and download manifests.
- Reproducible JSON and Markdown profiling.
- Automated pipeline tests.

## Out of scope

- Catalog editions not explicitly configured and verified, other datasets, cleaning or transformations.
- Definitive keys, relationships, data models or dataset unification.
- Database loading, query services, user interfaces, dashboards or AI-assisted queries.
- Comprehensive analysis of Peru's public procurement domain.
- Replacement of institutional portals or tools.

## Traceability rule

Each profile identifies the dataset, catalog edition, observed filename, resolved URL, download time, SHA-256, analyzed sheet and row count. Profiles never change or replace the source XLSX.

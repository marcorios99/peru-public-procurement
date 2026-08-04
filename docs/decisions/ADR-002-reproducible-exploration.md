# ADR-002: Reproducible profiling is command-driven

- Status: accepted
- Date: 2026-07-29

## Context

The project needs repeatable, reviewable evidence of the observed XLSX structure. Manual inspection alone cannot reliably tie observations to a source file and its provenance.

## Decision

Maintain versioned commands that generate structured JSON profiles and Markdown reports from the download manifest.

## Consequences

- Profiling can be rerun and reviewed consistently.
- Artifacts retain source and hash evidence.
- Operational conclusions do not depend on manual sessions.

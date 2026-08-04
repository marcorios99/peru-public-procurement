# ADR-001: Single Python package

- Status: accepted
- Date: 2026-08-03

## Context

The repository is limited to reproducible ingestion and profiling of public procurement source files. It has one executable application: the Python pipeline.

## Decision

Maintain one `public_procurement` package in `src/`, tests in `tests/`, and package configuration at the repository root. Do not retain directories for nonexistent applications.

## Consequences

- Commands and tests run from the repository root.
- The layout follows a conventional Python project structure.
- Boundaries created for abandoned applications are removed.

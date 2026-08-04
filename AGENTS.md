# Code agent instructions

## Source of truth

Before modifying the repository, read in this order:

1. `docs/00-project-status.md`
2. `docs/02-scope-and-semantics.md`
3. `docs/03-architecture.md`
4. `docs/04-data-exploration-plan.md`
5. The ADR relevant to the task

## Project rules

- The pipeline processes only OECE/SEACE catalog editions explicitly configured and verified in `configs/sources.yml`.
- `data/raw/` contains immutable original files; never edit or overwrite an accepted XLSX in place.
- Downloaded data and generated manifests, profiles and reports are not versioned in Git.
- Preserve source URL, resolution time, observed filename, hash and other provenance in generated artifacts.
- Do not trust external domains unless they are explicitly configured in the relevant allowlist.
- Pipeline commands must remain reproducible, explicit and safe to rerun.
- Functional changes require appropriate automated tests for validation, parsing or idempotent behavior.
- Do not add transformations, databases, APIs, frontend applications, AI, or other products without an explicit scope decision.

## Completion

Inspect relevant files, implement only the requested scope, run proportional checks, update project status when appropriate, and report modified files, commands, results and outstanding decisions. Do not commit or push unless explicitly requested.

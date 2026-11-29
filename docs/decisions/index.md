# Decision Log

This log records significant decisions about the STEVFNs time-dependence model: what was decided, why, and what it changed.
It is written to track the development of the model from the original version to the current implementation.

Each decision is a short, numbered record (an ADR). Records are not re-written once accepted.
If a decision changes, add a new record and mark the old one as `Superseded by NNN`.

## Index

| # | Decision | Status | Date |
|---|----------|--------|------|
| [001](001_uv.md) | Use `uv` instead of conda for environments | Accepted | 2026-04-21 |
| [002](002_new_repo.md) | Rebuild in a new repository instead of forking | Accepted | 2026-11-23 |
| [003](003_decouple_data.md) | Decouple case study data from the model repository | Accepted | 2026-11-25 |
| [004](004_asset_restructure.md) | One module per asset | Accepted | 2026-04-21 |
| [005](005_zensical.md) | Document with Zensical | Accepted | 2026-05-01 |

## Statuses
 
`Proposed` → `Accepted` → (`Superseded by NNN` | `Deprecated`)
 
## Adding a decision
 
1. Copy the template from any existing decision, rename to `NNN-short-title.md` (NNN as the next free number).
2. Fill it in with relevant information. Keep it to about one page.
3. Add a row to the index above and to the site nav in `zensical.toml`.

## What belongs here (and what doesn't)
 
This repository is public. Records should explain technical reasoning. Do not
include credentials, licence details, private file paths, personal data or
internal discussion. Operational notes (data locations, access,
contacts) should be kept in the team's private documentation.
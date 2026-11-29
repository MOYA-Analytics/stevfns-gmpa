# 002. Rebuild in a new repository instead of forking

- **Status:** Accepted
- **Date:** 2026-11-23
- **Deciders:** MSB, AA

## Context

The legacy repository carries a very large git history and large committed
files. Cloning became slow and heavy, and the history makes the project hard to
navigate. The time-dependence implementation and restructure also changes the structure of the
model substantially (period-indexed stock assets, reinvestment periods, new
results compilation), so it is not a small increment on the legacy code.

## Options considered

1. **Fork and continue**: preserves history, but inherits the size and the
   legacy layout.
2. **Rewrite history in the existing repository**: risky, and disruptive to
   anyone with existing clones.
3. **New repository from scratch**: clean history, a small clone, and a
   deliberate layout.

## Decision

Create a new repository from scratch and bring code across deliberately,
rather than forking or continuing the legacy repository.

## Consequences

**Positive**

- Small, fast clone and a readable history.
- Freedom to restructure (see [004](004_asset_restructure.md),
  [003](003_decouple_data.md)).

**Negative / trade-offs**

- Legacy git history is not carried over. Anyone needing the blame/history for
  older code must consult the legacy repository.
- Code must be migrated deliberately, and import paths change.

## Trail

- Legacy repository: [STEVFNs](https://github.com/OmNomNomzzz/STEVFNs)
- Implemented in: initial commit of the new repository (Commit 5037805)
- Related decisions: [001](001_uv.md), [003](003_decouple_data.md), [004](004_asset_restructure.md)
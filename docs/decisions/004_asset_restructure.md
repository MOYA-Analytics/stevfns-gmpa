# 004. Asset restructure: one module per asset

- **Status:** Accepted
- **Date:** 2026-04-21
- **Deciders:** MSB

## Context

In the legacy repository, asset classes were stored inside asset subfolders,
and the `__init__.py` file in each folder contained the full asset class
implementation.

In the new repository, the `assets` package has been simplified so that:

- `assets/__init__.py` is empty or minimal
- each asset lives in its own module named after the asset
- the module contains the asset class implementation directly

This change is part of the broader rebuild of the repository from scratch
([002](002_new_repo.md)), rather than a direct continuation of the legacy
package layout.

## Decision

Adopt a one-module-per-asset structure for the new repository.

The `assets` package should:

- keep `__init__.py` lightweight
- place each asset class in its own file
- avoid storing full class implementations inside package initializer files

## Consequences

**Positive**

- Easier navigation and maintenance
- Simpler module discovery
- Better support for code review and collaboration
- Reduced risk of large `__init__.py` files becoming hard to manage

**Negative / trade-offs**

- Requires updating import paths from the legacy layout
- May require a central registry or explicit import list if dynamic asset
  loading is still needed
- Documentation and examples must match the new module structure

## Notes

This decision is structural rather than behavioural: it does not change the
model logic itself, but it does change how the codebase is organised and
extended.

Base classes (`Base_Assets`, `Base_Stock_Assets`, `Base_Trade_Assets`,
`Base_Vehicle_Assets`) sit alongside the asset modules.

## Trail

- Implemented in: Commit 05ea9d2
- Related decisions: [002](002_new_repo.md)
- Further reading: [Assets](../model-details/assets.md)
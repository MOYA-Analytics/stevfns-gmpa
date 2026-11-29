# 005. Document with Zensical

- **Status:** Accepted
- **Date:** 2026-05-01
- **Deciders:** MSB

## Context

The model has grown substantially: stock-based assets, reinvestment periods,
annual vs hourly granularity, results compilation. Knowledge of why things work
the way they do currently lives mostly in the lead's head and in code
docstrings. Onboarding and model review requires traceable detailed documentation.

## Options considered

1. **README and docstrings only**: low effort, but does not scale or navigate
   well.
2. **A hosted wiki**: easy to write, but drifts from the code and is not
   versioned with it.
3. **Docs-as-code with Zensical**: Markdown in the repository, built into a
   searchable site, reviewed in PRs like code.

## Decision

Maintain detailed documentation as Markdown under `docs/`, built with
Zensical. This includes the asset reference (formulations and assumptions per
asset class), this decision log, and setup/usage guides.

## Consequences

**Positive**

- Documentation is versioned and reviewed alongside the code.
- Searchable, navigable site with diagrams (Mermaid) and admonitions.
- The decision log is part of the same site.

**Negative / trade-offs**

- Documentation needs maintaining. Treat a model change without a docs update
  as incomplete.
- New pages must be added to the site navigation.

## Trail

- Implemented in: Commit 173fa26, Zensical config in the repository root
- Related decisions: [004](004_asset_restructure.md) (docs must match module structure)
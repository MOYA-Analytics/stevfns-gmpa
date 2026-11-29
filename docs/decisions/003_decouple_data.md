# 003. Decouple case study data from the model repository

- **Status:** Accepted
- **Date:** 2026-11-25
- **Deciders:** MSB

## Context

Case study inputs (network structures, scenario parameter files, profiles) and
outputs are numerous and change independently of the model code. Keeping them in
the repository was a major cause of repository bloat (see
[002](002_new_repo.md)).

## Options considered

1. **Keep all data in the repository**: simple, but bloats the repo and mixes
   data history with code history.
2. **Git LFS**: keeps data versioned, but adds tooling and storage cost.
3. **Separate shared storage, with a small test case in the repo.**

## Decision

- Keep one or two **small case studies in the repository** for testing and
  examples.
- All other case study data is **gitignored** and stored on a shared drive that
  users sync locally. The location and access process are documented in
  private team documentation, not here.

## Consequences

**Positive**

- Small repository, with code and data versioned independently.
- Tests and examples still run from a fresh clone.

**Negative / trade-offs**

- Users must obtain and place the data locally. The model expects it under
  `data/case_study/<CASE_STUDY_NAME>/` and selects the case with the
  `CASE_STUDY_NAME` environment variable (see `main.py`).
- Any local changes of data are gitignored. Case Study folders shall be 
  kept and maintained in internal 


## Open questions

- Asset parameter files and profile CSVs (e.g. RE profiles, CO2 budget and
  cost trajectories) are currently read from `src/assets/<asset>/`. Some asset input
  data is available in the repository but must still be updated or shared.

## Trail

- Implemented in: <PR / commit>, `.gitignore` rules
- Related decisions: [002](002_new_repo.md)
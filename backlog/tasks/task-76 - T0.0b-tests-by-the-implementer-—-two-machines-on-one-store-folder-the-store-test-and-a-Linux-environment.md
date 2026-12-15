---
id: TASK-76
title: >-
  T0.0b: tests, by the implementer — two machines on one store folder: the store
  test and a Linux environment
status: Done
assignee: []
created_date: '2026-12-15 08:19'
updated_date: '2026-12-15 12:48'
labels: []
milestone: m-10
dependencies:
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - GLOSSARY.md
  - docs/spec/architecture.md
  - docs/spec/configuration.md
  - docs/spec/product.md
  - docs/research/wsl-store-folder-2026-12.md
  - CLAUDE.md
modified_files:
  - docs/research/wsl-store-folder-check-<YYYY-MM>.md
  - tests/test_store_machines.py
  - docs/spec/ingestion.md
ordinal: 7600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.0b of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Store (the paragraph of a Linux environment); `GLOSSARY.md` › Linux environment, › Machine; `architecture.md` › Tests (store tests), › Concurrency, › Files of a machine; `configuration.md` › Writes; `product.md` › Phase 2 (criterion 7); `docs/research/wsl-store-folder-2026-12.md` (› Method, › What held, › What was not verified); `CLAUDE.md` › Privacy.

**Covers:** behaviours —; debt —; criteria C7; depends on T0.0a; marks — (O-2: a Linux environment is a machine, and its store can be the store folder of its host; the check of Steps 3 to 7 runs from the shell of the implementer on the computer of the owner).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.0b of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 Each step marked `[flag]` stopped the task until the owner ruled
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.0b: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings; the check of a Linux environment and its host on one store folder: all eight clauses of Step 4 held, the world put back; no note, no flag. After the merge: suite 1032 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-92
title: >-
  T0.15: ingestion — the size and the time of change of a file are recorded
  before the adapter reads it
status: Done
assignee: []
created_date: '2026-12-15 08:27'
updated_date: '2026-12-15 11:30'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/product.md
  - docs/spec/architecture.md
modified_files:
  - src/ai_effort_ledger/ingestion/run.py
  - src/ai_effort_ledger/ingestion/state.py
  - tests/test_ingestion.py
ordinal: 9200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.15 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Frequency (the record of each file of a session), › Store; `product.md` › Phase 1 (criterion 2); `architecture.md` › Data flow (steps 4 and 9).

**Covers:** behaviours —; debt Q-31, Q-27; criteria C10, P1-2 (kept); depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.15 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-31, Q-27; criteria C10, P1-2 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.15: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings; also fixes a crash: a session with only subagent files (main file None) no longer stops the ingestion, pinned by test_a_session_without_a_main_file_is_recorded. After the merge: suite 1017 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

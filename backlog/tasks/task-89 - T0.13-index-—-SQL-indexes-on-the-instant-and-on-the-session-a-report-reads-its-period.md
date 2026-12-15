---
id: TASK-89
title: >-
  T0.13: index — SQL indexes on the instant and on the session; a report reads
  its period
status: Done
assignee: []
created_date: '2026-12-15 08:25'
updated_date: '2026-12-15 11:39'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/product.md
modified_files:
  - src/ai_effort_ledger/index.py
  - tests/test_index.py
ordinal: 8900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.13 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Local index; `product.md` › Phase 2 (criterion 1); D10.

**Covers:** behaviours —; debt Q-08; criteria C1, C10; depends on D10; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.13 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-08; criteria C1, C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.13: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings; one extra test (D10: an older index file gains the indexes) and _chunks shared, both judged justified. After the merge: suite 1019 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-108
title: >-
  T0.32: tests of ingestion — the copy under the lock, no event of the hook, the
  settle time
status: Done
assignee: []
created_date: '2026-12-15 08:34'
updated_date: '2026-12-17 21:25'
labels: []
milestone: m-10
dependencies:
  - TASK-107
  - TASK-92
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/product.md
modified_files:
  - tests/test_ingestion_detach.py
ordinal: 10800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.32 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Store (the lock), › Frequency (the hook and the settle time); `product.md` › Phase 2 (criterion 7); behaviour A2c-33.

**Covers:** behaviours A2c-33; debt —; criteria C7; depends on T0.31, T0.15; marks — (tests; a failure is fixed where it shows, in the module that the test names).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.32 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-33; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.32: ...' (squash of 3 commit(s)). Review: APPROVED round 1, 0 findings; 1127 OK on 3.13, 3.11 and WSL. After the merge: suite 1127 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.32: ...' (squash of 3 commit(s)). Review: fix round: APPROVED on the measures in round 2; finding 1 fixed (sysconfig scripts); finding 2 (docstring) applied in the words of the reviewer, round 3. After the merge: suite 1153 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

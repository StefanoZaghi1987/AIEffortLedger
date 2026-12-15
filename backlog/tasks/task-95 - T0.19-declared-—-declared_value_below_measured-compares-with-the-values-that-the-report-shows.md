---
id: TASK-95
title: >-
  T0.19: declared — declared_value_below_measured compares with the values that
  the report shows
status: Done
assignee: []
created_date: '2026-12-15 08:28'
updated_date: '2026-12-15 11:49'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/declared.py
  - tests/test_declared.py
ordinal: 9500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.19 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Declared values (the comparison in whole seconds that the report shows).

**Covers:** behaviours —; debt Q-24; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.19 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-24; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.19: ...' (squash of 2 commit(s)). Review: APPROVED round 1, no findings; an unused loop variable removed on a note. After the merge: suite 1020 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

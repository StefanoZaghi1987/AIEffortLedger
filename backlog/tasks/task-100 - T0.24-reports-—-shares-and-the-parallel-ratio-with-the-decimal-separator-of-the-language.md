---
id: TASK-100
title: >-
  T0.24: reports — shares and the parallel ratio with the decimal separator of
  the language
status: Done
assignee: []
created_date: '2026-12-15 08:31'
updated_date: '2026-12-16 11:00'
labels: []
milestone: m-10
dependencies:
  - TASK-98
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/reports/text.py
  - tests/test_reports.py
  - tests/fixtures/text/timesheet-it.txt
ordinal: 10000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.24 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Output (shares and the parallel ratio).

**Covers:** behaviours —; debt Q-39; criteria C10, P1-9 (kept); depends on T0.22; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.24 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-39; criteria C10, P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.24: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings; four Deviations and the file outside the Files line ruled. After the merge: suite 1070 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

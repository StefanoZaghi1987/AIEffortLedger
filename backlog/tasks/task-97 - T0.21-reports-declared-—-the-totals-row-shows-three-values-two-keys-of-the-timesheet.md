---
id: TASK-97
title: >-
  T0.21: reports, declared — the totals row shows three values; two keys of the
  timesheet
status: Done
assignee: []
created_date: '2026-12-15 08:29'
updated_date: '2026-12-16 08:22'
labels: []
milestone: m-10
dependencies:
  - TASK-96
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/declared.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/reports/frozen.py
  - tests/test_declared.py
  - tests/test_reports.py
  - tests/test_reports_output.py
ordinal: 9700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.21 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (the totals row of a day), › JSON documents (`timesheet show`, `report timesheet`).

**Covers:** behaviours —; debt Q-02; criteria C10, P1-9 (kept); depends on T0.20; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.21 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-02; criteria C10, P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.21: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 2 findings fixed (1 blocking). After the merge: suite 1055 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

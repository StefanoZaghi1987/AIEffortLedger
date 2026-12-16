---
id: TASK-104
title: 'T0.28: tests — report tests en/it over the fixture store retraction'
status: Done
assignee: []
created_date: '2026-12-15 08:33'
updated_date: '2026-12-16 16:30'
labels: []
milestone: m-10
dependencies:
  - TASK-100
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
modified_files:
  - tests/fixtures/expected/en/report-timesheet_retraction.txt
  - tests/fixtures/expected/en/report-timesheet_retraction.json
  - tests/fixtures/expected/en/report-day_retraction.txt
  - tests/fixtures/expected/en/report-day_retraction.json
  - tests/fixtures/expected/it/report-timesheet_retraction.txt
  - tests/fixtures/expected/it/report-timesheet_retraction.json
  - tests/fixtures/expected/it/report-day_retraction.txt
  - tests/fixtures/expected/it/report-day_retraction.json
  - tests/test_reports_output.py
ordinal: 10400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.28 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `product.md` › Phase 1 (criterion 9); `metrics.md` › Declared values (a retracted manual entry counts nothing); `command-line.md` › Reports.

**Covers:** behaviours —; debt Q-21; criteria C10, P1-9 (kept); depends on T0.24; marks — (tests and expected files only).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.28 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-21; criteria C10, P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.28: ...' (squash of 2 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1108 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

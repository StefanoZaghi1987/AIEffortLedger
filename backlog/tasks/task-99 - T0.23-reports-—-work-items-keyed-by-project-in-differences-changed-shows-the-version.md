---
id: TASK-99
title: >-
  T0.23: reports — work items keyed by project in differences; changed shows the
  version
status: Done
assignee: []
created_date: '2026-12-15 08:31'
updated_date: '2026-12-18 12:27'
labels: []
milestone: m-10
dependencies:
  - TASK-98
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/reports/frozen.py
  - tests/test_reports.py
  - tests/test_frozen_files.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/report-day_frozen_day.json
  - tests/fixtures/expected/en/report-day_frozen_day.txt
  - tests/fixtures/expected/it/frozen-show_frozen_period.json
  - tests/fixtures/expected/it/frozen-show_frozen_period.txt
  - tests/fixtures/expected/it/report-day_frozen_day.json
  - tests/fixtures/expected/it/report-day_frozen_day.txt
  - tests/fixtures/expected/it/report-day_frozen_period.json
  - tests/fixtures/expected/it/report-day_frozen_period.txt
  - tests/fixtures/expected/it/report-timesheet_frozen_period.json
  - tests/fixtures/expected/it/report-timesheet_frozen_period.txt
ordinal: 9900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.23 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Frozen reports.

**Covers:** behaviours —; debt Q-04, Q-05; criteria C10; depends on T0.22; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.23 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-04, Q-05; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.23: ...' (squash of 3 commit(s)). Review: APPROVED round 2, 1 finding fixed. After the merge: suite 1094 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.23: ...' (squash of 1 commit(s)). Review: fix round F2 APPROVED round 1, 0 findings; F2 unreachable but right (ruling b); 1192 OK, style 0. After the merge: suite 1192 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

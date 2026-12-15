---
id: TASK-142
title: >-
  T2.7b: metrics, attribution, declared — the manual entries with an interval at
  each idle gap
status: To Do
assignee: []
created_date: '2026-12-15 08:43'
labels: []
milestone: m-12
dependencies:
  - TASK-141
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/metrics/classes.py
  - src/ai_effort_ledger/metrics/__init__.py
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/declared.py
  - tests/test_declared.py
  - tests/test_scenarios.py
  - tests/test_cli.py
  - tests/fixtures/expected/en/report-day_manual_entries.json
  - tests/fixtures/expected/en/report-day_manual_entries.txt
  - tests/fixtures/expected/en/report-timesheet_manual_entries.json
  - tests/fixtures/expected/en/report-timesheet_manual_entries.txt
  - tests/fixtures/expected/en/report-day_frozen_day.json
  - tests/fixtures/expected/en/report-day_frozen_day.txt
  - tests/fixtures/expected/it/report-day_manual_entries.json
  - tests/fixtures/expected/it/report-day_manual_entries.txt
  - tests/fixtures/expected/it/report-timesheet_manual_entries.json
  - tests/fixtures/expected/it/report-timesheet_manual_entries.txt
  - tests/fixtures/expected/it/report-day_frozen_day.json
  - tests/fixtures/expected/it/report-day_frozen_day.txt
ordinal: 14200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.7b of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Uncertainty (each manual entry with an interval combines with the measured human time by its mode at each idle gap), › Human time (the total human time of a measured day); `command-line.md` › Reports (the human time at idle gaps of 5, 10, and 15 minutes and at the idle gap in use), › Frozen reports (a figure that differs).

**Covers:** behaviours —; debt —; criteria C5; depends on T2.7a; marks — (P2-30: the manual entries with an interval at each idle gap).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.7b of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

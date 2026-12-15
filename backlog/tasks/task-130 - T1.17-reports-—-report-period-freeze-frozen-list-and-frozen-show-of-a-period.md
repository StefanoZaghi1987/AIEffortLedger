---
id: TASK-130
title: >-
  T1.17: reports — report period --freeze, frozen list and frozen show of a
  period
status: To Do
assignee: []
created_date: '2026-12-15 08:40'
labels: []
milestone: m-11
dependencies:
  - TASK-129
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
modified_files:
  - tests/fixtures/expected/en/frozen-list_frozen_period_report.txt
  - tests/fixtures/expected/en/frozen-list_frozen_period_report.json
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.json
  - tests/fixtures/expected/it/frozen-list_frozen_period_report.txt
  - tests/fixtures/expected/it/frozen-list_frozen_period_report.json
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.json
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/reports/__init__.py
  - src/ai_effort_ledger/cli/report_actions.py
  - tests/test_frozen_files.py
  - tests/test_reports.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/support.py
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.17 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Frozen reports (the frozen `report period`; the last two sentences: what 0.1.0 and 0.1.1 read as one), › JSON documents (`report period --freeze`, `frozen list`, `frozen show`); `architecture.md` › Report record.

**Covers:** behaviours A2b-27, A2b-28, A2b-30; debt —; criteria C10; depends on T1.16; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.17 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-27, A2b-28, A2b-30; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

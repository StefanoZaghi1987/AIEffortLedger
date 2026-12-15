---
id: TASK-131
title: >-
  T1.18: reports — the differences of a period against its latest frozen report
  period
status: To Do
assignee: []
created_date: '2026-12-15 08:41'
labels: []
milestone: m-11
dependencies:
  - TASK-128
  - TASK-130
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - tests/fixtures/expected/en/report-period_frozen_period_report.txt
  - tests/fixtures/expected/en/report-period_frozen_period_report.json
  - tests/fixtures/expected/it/report-period_frozen_period_report.txt
  - tests/fixtures/expected/it/report-period_frozen_period_report.json
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_reports.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.json
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.json
ordinal: 13100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.18 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (the paragraph on the differences: "in `report period`, for the totals of the period"), › Frozen reports, › JSON documents (`frozen show`: the rows of a `report period`, which holds no `day`).

**Covers:** behaviours A2b-26; debt Q-59; criteria —; depends on T1.15, T1.17; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.18 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-26; debt Q-59
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

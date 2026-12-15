---
id: TASK-127
title: >-
  T1.14: cli — cost runs for report period only: list-price cost by model and
  currency
status: To Do
assignee: []
created_date: '2026-12-15 08:40'
labels: []
milestone: m-11
dependencies:
  - TASK-120
  - TASK-123
  - TASK-124
  - TASK-126
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/__init__.py
  - tests/benchmark.py
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_cli.py
  - tests/support.py
  - tests/fixtures/expected/en/report-period_frozen_period.json
  - tests/fixtures/expected/en/report-period_manual_entries.json
  - tests/fixtures/expected/it/report-period_frozen_period.json
  - tests/fixtures/expected/it/report-period_manual_entries.json
ordinal: 12700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.14 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (the table of list-price cost), › JSON documents (`list_price_cost`, `list_price_totals`; "Only `report period` computes cost"), › Output (costs); `architecture.md` › Modules (the order of the data flow), › Data flow, › Tests; `metrics.md` › Cost.

**Covers:** behaviours A2b-20, A2b-43, A2c-02; debt —; criteria C1, C2; depends on T1.7a, T1.10, T1.11, T1.13; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.14 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-20, A2b-43, A2c-02; criteria C1, C2
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-152
title: 'T2.17: reports, cli, cost, language — the actual cost in report period'
status: To Do
assignee: []
created_date: '2026-12-15 08:46'
labels: []
milestone: m-12
dependencies:
  - TASK-151
  - TASK-146
  - TASK-131
  - TASK-128
  - TASK-127
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/research/cost-bound-flag-2026-11.md
modified_files:
  - tests/fixtures/expected/en/report-period_actual_cost.txt
  - tests/fixtures/expected/en/report-period_actual_cost.json
  - tests/fixtures/expected/it/report-period_actual_cost.txt
  - tests/fixtures/expected/it/report-period_actual_cost.json
  - src/ai_effort_ledger/cost/figures.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_cost.py
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_language.py
  - tests/test_cli.py
  - tests/support.py
  - tests/benchmark.py
  - tests/fixtures/text/period-en.txt
  - tests/fixtures/text/period-it.txt
  - tests/fixtures/text/period-declared-en.txt
  - tests/fixtures/expected/en/report-period_frozen_period.txt
  - tests/fixtures/expected/en/report-period_frozen_period.json
  - tests/fixtures/expected/it/report-period_frozen_period.txt
  - tests/fixtures/expected/it/report-period_frozen_period.json
  - tests/fixtures/expected/en/report-period_manual_entries.txt
  - tests/fixtures/expected/en/report-period_manual_entries.json
  - tests/fixtures/expected/it/report-period_manual_entries.txt
  - tests/fixtures/expected/it/report-period_manual_entries.json
  - tests/fixtures/expected/en/report-period_frozen_period_report.txt
  - tests/fixtures/expected/en/report-period_frozen_period_report.json
  - tests/fixtures/expected/it/report-period_frozen_period_report.txt
  - tests/fixtures/expected/it/report-period_frozen_period_report.json
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.json
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.txt
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.json
ordinal: 15200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.17 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the last paragraph: a figure of cost; the paragraph on a billing period that has not ended); `command-line.md` › Reports (the table of actual cost and its fixed note; the columns of the quantities with declared values), › JSON documents (`report period`: `actual_cost`, `actual_cost_totals`; `frozen show`; `billing_period_open`), › Frozen reports, › Output; `docs/research/cost-bound-flag-2026-11.md`.

**Covers:** behaviours A2a-36, A2a-37, A2b-21, A2b-40; debt Q-47; criteria C1 (the run of the benchmark by hand), C2, C3, C6; depends on T2.16, T2.11, T1.18, T1.15, T1.14 (the probe of the benchmark); marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.17 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-36, A2a-37, A2b-21, A2b-40; debt Q-47; criteria C1 (the run of the benchmark by hand), C2, C3, C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-126
title: 'T1.13: reports — the JSON document of report period'
status: To Do
assignee: []
created_date: '2026-12-15 08:39'
labels: []
milestone: m-11
dependencies:
  - TASK-96
  - TASK-117
  - TASK-119
  - TASK-120
  - TASK-125
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - docs/adr/0007-list-price-cost-and-typed-cost-sources.md
modified_files:
  - tests/fixtures/expected/en/report-period_frozen_period.json
  - tests/fixtures/expected/en/report-period_manual_entries.json
  - tests/fixtures/expected/it/report-period_frozen_period.json
  - tests/fixtures/expected/it/report-period_manual_entries.json
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/__init__.py
  - src/ai_effort_ledger/declared.py
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_cli.py
ordinal: 12600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.13 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (`report period`), › JSON documents (`report period`); `metrics.md` › Quantities, › Calendar time, › Agent time, › Days and weeks; `architecture.md` › Data flow, › Modules; ADR 0007.

**Covers:** behaviours A2b-19, A2b-22, A2b-29, A2c-06; debt Q-58; criteria C2, C5; depends on T0.20, T1.5, T1.7, T1.7a, T1.12, D11, D26; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.13 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-19, A2b-22, A2b-29, A2c-06; debt Q-58; criteria C2, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

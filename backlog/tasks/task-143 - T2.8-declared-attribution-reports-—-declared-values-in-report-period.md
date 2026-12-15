---
id: TASK-143
title: 'T2.8: declared, attribution, reports — declared values in report period'
status: To Do
assignee: []
created_date: '2026-12-15 08:44'
labels: []
milestone: m-12
dependencies:
  - TASK-140
  - TASK-126
  - TASK-128
  - TASK-131
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
modified_files:
  - tests/fixtures/text/period-declared-en.txt
  - src/ai_effort_ledger/declared.py
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/attribution/__init__.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/cli/figures.py
  - tests/test_declared.py
  - tests/test_attribution.py
  - tests/test_reports.py
  - tests/test_cli.py
  - tests/fixtures/text/period-en.txt
  - tests/fixtures/text/period-it.txt
ordinal: 14300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.8 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Declared values (declared usage: its values are declared values and take one attribution; they take no part in activity classes), › Agent time (declared agent time takes no part in the parallel ratio), › Attribution (names, `declared_project_unknown`); `command-line.md` › Reports (the three columns of the quantities with declared values), › JSON documents (`report period`: `agent_time`, `declared_agent_time`, `tokens`).

**Covers:** behaviours A2a-20, A2a-22; debt —; criteria C2, C3, C5; depends on T2.7, T1.13, T1.15, T1.18; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.8 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-20, A2a-22; criteria C2, C3, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-123
title: 'T1.10: cost — an unknown cost, the figures by model and currency, exit code 3'
status: Done
assignee: []
created_date: '2026-12-15 08:38'
updated_date: '2026-12-22 21:11'
labels: []
milestone: m-11
dependencies:
  - TASK-122
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
modified_files:
  - src/ai_effort_ledger/cost/figures.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/cli/output.py
  - tests/test_cost.py
  - tests/test_cli.py
ordinal: 12300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.10 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the last paragraph: a figure of cost); `command-line.md` › Output (costs), › Exit codes, › Reports (the table of list-price cost), › JSON documents (`list_price_cost`, `list_price_totals`); `architecture.md` › Modules (`reports` imports neither `metrics`, `attribution`, nor `cost`).

**Covers:** behaviours A2a-09, A2a-14, A2b-08, A2b-37, A2b-51; debt Q-48, Q-50, Q-52; criteria C2, C6; depends on T1.9; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.10 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-09, A2a-14, A2b-08, A2b-37, A2b-51; debt Q-48, Q-50, Q-52; criteria C2, C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-121
title: 'T1.8: cost — the module, and the layered provider table'
status: Done
assignee: []
created_date: '2026-12-15 08:37'
updated_date: '2026-12-22 20:52'
labels: []
milestone: m-11
dependencies:
  - TASK-84
  - TASK-114
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/configuration.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/adr/0007-list-price-cost-and-typed-cost-sources.md
modified_files:
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/cost/tables.py
  - tests/test_cost.py
  - src/ai_effort_ledger/language.py
  - docs/spec/metrics.md
  - tests/test_language.py
ordinal: 12100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.8 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the provider of a model); `configuration.md` › Format (the provider table; `dated_fact_conflict`); `architecture.md` › Modules, › Tests; `command-line.md` › JSON documents (`model_without_provider`); ADR 0007.

**Covers:** behaviours A2a-05, A2b-38, A2c-01; debt —; criteria C6; depends on T0.8, T1.4, D14, D25; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.8 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-05, A2b-38, A2c-01; criteria C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

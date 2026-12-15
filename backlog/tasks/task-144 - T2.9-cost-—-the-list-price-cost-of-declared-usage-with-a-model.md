---
id: TASK-144
title: 'T2.9: cost — the list-price cost of declared usage with a model'
status: To Do
assignee: []
created_date: '2026-12-15 08:44'
labels: []
milestone: m-12
dependencies:
  - TASK-143
  - TASK-123
  - TASK-124
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
modified_files:
  - src/ai_effort_ledger/cost/list_price.py
  - src/ai_effort_ledger/cost/__init__.py
  - tests/test_cost.py
ordinal: 14400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.9 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the paragraph that prices declared token usage; a category without a price makes the cost unknown; the warnings `model_without_price` and `model_without_provider`); `command-line.md` › JSON documents (`model_without_price`, `model_without_provider`), › Exit codes (3); `configuration.md` › Format (the layers of the price table).

**Covers:** behaviours A2a-23; debt —; criteria C5; depends on T2.8, T1.10, T1.11; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.9 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-23; criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

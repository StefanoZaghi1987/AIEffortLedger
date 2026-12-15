---
id: TASK-150
title: 'T2.15: cost — the division of the fee of a billing period'
status: To Do
assignee: []
created_date: '2026-12-15 08:46'
labels: []
milestone: m-12
dependencies:
  - TASK-149
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/research/cost-precision-2026-11.md
  - docs/adr/0013-subscription-divides-over-known-usage.md
modified_files:
  - src/ai_effort_ledger/cost/billing.py
  - src/ai_effort_ledger/cost/__init__.py
  - tests/test_cost.py
ordinal: 15000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.15 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the paragraphs "Each billing period divides alone" and "Those allocated costs are upper bounds"; the paragraph on a billing period that has not ended); `metrics.md` › Declared values (the largest-remainder method); `docs/research/cost-precision-2026-11.md`; ADR 0013.

**Covers:** behaviours A2a-33, A2c-17 (the division; the flags `provisional` and `upper_bound` of each allocated cost); debt —; criteria C3, C5; depends on T2.14; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.15 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-33, A2c-17 (the division; the flags `provisional` and `upper_bound` of each allocated cost); criteria C3, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

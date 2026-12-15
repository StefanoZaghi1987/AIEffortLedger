---
id: TASK-166
title: 'T5.4: tests — the benchmark of Phase 2: the store of one year and criterion 1'
status: To Do
assignee: []
created_date: '2026-12-15 08:50'
labels: []
milestone: m-15
dependencies:
  - TASK-165
  - TASK-120
  - TASK-127
  - TASK-152
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/product.md
  - docs/spec/metrics.md
  - docs/adr/0013-subscription-divides-over-known-usage.md
modified_files:
  - tests/test_benchmark.py
  - tests/benchmark.py
ordinal: 16600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.4 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Tests (the benchmark); `product.md` › Phase 2 (criterion 1); `metrics.md` › Cost (the division of the fee of a billing period), › Calendar time; ADR 0013.

**Covers:** behaviours A2c-21; debt —; criteria C1; depends on T5.3, T1.7a, T1.14, T2.17, D11, D23; marks [gate] (G5).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-21; criteria C1
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

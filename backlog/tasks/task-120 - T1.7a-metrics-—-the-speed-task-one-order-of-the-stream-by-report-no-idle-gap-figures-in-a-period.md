---
id: TASK-120
title: >-
  T1.7a: metrics — the speed task: one order of the stream by report, no
  idle-gap figures in a period
status: To Do
assignee: []
created_date: '2026-12-15 08:37'
labels: []
milestone: m-11
dependencies:
  - TASK-75
  - TASK-117
  - TASK-118
  - TASK-119
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/metrics/human.py
  - src/ai_effort_ledger/metrics/agent.py
  - src/ai_effort_ledger/metrics/classes.py
  - src/ai_effort_ledger/attribution/annotations.py
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/declared.py
  - src/ai_effort_ledger/cli/figures.py
  - tests/benchmark.py
  - docs/spec/product.md
  - docs/spec/architecture.md
  - tests/test_declared.py
  - tests/test_cli.py
ordinal: 12000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.7a of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `product.md` › Phase 2 (criterion 1); `architecture.md` › Tests (the benchmark); `command-line.md` › Reports (`report period` shows no human time at idle gaps); `metrics.md` › Uncertainty.

**Covers:** behaviours —; debt —; criteria C1; depends on T0.0a, T1.5, T1.6, T1.7, D11, D23, D37; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.7a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C1
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

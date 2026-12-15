---
id: TASK-132
title: 'T1.19: tests — the scenarios of P2.1, computed by hand'
status: To Do
assignee: []
created_date: '2026-12-15 08:41'
labels: []
milestone: m-11
dependencies:
  - TASK-116
  - TASK-131
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/product.md
  - docs/spec/metrics.md
  - docs/spec/configuration.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - tests/test_scenarios.py
ordinal: 13200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.19 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Tests (scenario tests; invented shipped rows); `product.md` › Phase 2 (criterion 5); `metrics.md` › Calendar time, › Cost, › Attribution; `configuration.md` › Format (the layers of the price table), › Matching (the work-item rule); ADR 0033.

**Covers:** behaviours —; debt —; criteria C5; depends on T1.4b, T1.18; marks [gate] G4.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.19 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

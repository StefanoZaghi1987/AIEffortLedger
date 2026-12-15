---
id: TASK-155
title: 'T2.20: tests — the scenarios of P2.2, computed by hand'
status: To Do
assignee: []
created_date: '2026-12-15 08:47'
labels: []
milestone: m-12
dependencies:
  - TASK-154
  - TASK-141
  - TASK-132
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - docs/spec/product.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - tests/test_scenarios.py
ordinal: 15500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.20 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Tests (scenario tests: every rule of `metrics.md` has a scenario from the phase that builds it); `product.md` › Phase 2, criteria 3 and 5; `metrics.md` › Declared values, › Cost, › Attribution (Labels), › Human time (a manual entry without an interval), › Activity classes; ADR 0034.

**Covers:** behaviours A2c-11; debt Q-49; criteria C2, C3, C4, C5; depends on T2.19, T2.7a, T1.19; marks [gate] G4. O-5: `ManualEntryScenario`, a manual entry without an interval beside measured human time and an interval.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.20 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-11; debt Q-49; criteria C2, C3, C4, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

---
id: TASK-96
title: >-
  T0.20: reports, declared — report day takes the whole seconds of the timesheet
  division
status: To Do
assignee: []
created_date: '2026-12-15 08:29'
labels: []
milestone: m-10
dependencies:
  - TASK-95
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/product.md
modified_files:
  - src/ai_effort_ledger/reports/documents.py
  - tests/test_reports.py
ordinal: 9600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.20 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Declared values (the division of the whole seconds of a day), › Agent time; `command-line.md` › JSON documents (`report day`); `product.md` › Phase 1 (criterion 4).

**Covers:** behaviours —; debt Q-23; criteria C10, P1-4 (kept); depends on T0.19; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.20 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-23; criteria C10, P1-4 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

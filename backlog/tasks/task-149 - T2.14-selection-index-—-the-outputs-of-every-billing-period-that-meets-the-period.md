---
id: TASK-149
title: >-
  T2.14: selection, index — the outputs of every billing period that meets the
  period
status: To Do
assignee: []
created_date: '2026-12-15 08:45'
labels: []
milestone: m-12
dependencies:
  - TASK-148
  - TASK-93
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - docs/spec/event-schema.md
modified_files:
  - src/ai_effort_ledger/index.py
  - src/ai_effort_ledger/selection.py
  - tests/test_index.py
  - tests/test_selection.py
ordinal: 14900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.14 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Data flow (the sentence on the usage of every billing period), › Local index; `metrics.md` › Cost (the division runs over the whole billing period); `event-schema.md` › Keys and invariants (the copies of an event, the purges).

**Covers:** behaviours A2c-14; debt —; criteria C1, C3; depends on T2.13, D11 (the light read), D9 (no index format change), T0.16; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.14 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-14; criteria C1, C3
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

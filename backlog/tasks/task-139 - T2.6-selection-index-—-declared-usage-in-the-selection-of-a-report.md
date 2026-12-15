---
id: TASK-139
title: 'T2.6: selection, index — declared usage in the selection of a report'
status: To Do
assignee: []
created_date: '2026-12-15 08:43'
labels: []
milestone: m-12
dependencies:
  - TASK-136
  - TASK-118
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - docs/spec/event-schema.md
modified_files:
  - src/ai_effort_ledger/selection.py
  - tests/test_selection.py
ordinal: 13900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.6 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Data flow (the paragraph of the selection of a report); `metrics.md` › Declared values (declared usage without an interval belongs to the local day of its `timestamp`); `event-schema.md` › Fields (`start` and `end`: the interval holds its start instant and excludes its end instant).

**Covers:** behaviours A2c-13; debt —; criteria C3, C5; depends on T2.4, T1.6, D9; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.6 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-13; criteria C3, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

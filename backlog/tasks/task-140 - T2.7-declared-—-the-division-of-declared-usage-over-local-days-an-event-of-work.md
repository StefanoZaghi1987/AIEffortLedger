---
id: TASK-140
title: >-
  T2.7: declared — the division of declared usage over local days; an event of
  work
status: To Do
assignee: []
created_date: '2026-12-15 08:43'
updated_date: '2026-12-17 15:42'
labels: []
milestone: m-12
dependencies:
  - TASK-139
  - TASK-137
  - TASK-119
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - docs/adr/0021-human-time-is-one-stream-of-human-signals.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - src/ai_effort_ledger/declared.py
  - tests/test_declared.py
  - tests/support.py
  - tests/test_selection.py
ordinal: 14000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.7 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Declared values (declared usage and its division; a usage without an interval belongs to the local day of its `timestamp`), › Calendar time (the events of work of a work item; a manual entry by the local days of its interval or by its day; declared usage by the local days of its interval or by the local day of its `timestamp`); `architecture.md` › Modules (the row `declared`), › Data flow (the whole history of a work item); ADR 0021 for the largest-remainder method; ADR 0034.

**Covers:** behaviours A2a-21, A2c-15; debt —; criteria C3, C5; depends on T2.6, T2.4a, T1.7; marks — (O-5: a manual entry without an interval is an event of work of its `day`).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.7 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-21, A2c-15; criteria C3, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

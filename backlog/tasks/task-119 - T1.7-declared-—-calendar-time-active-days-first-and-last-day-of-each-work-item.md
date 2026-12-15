---
id: TASK-119
title: >-
  T1.7: declared — calendar time, active days, first and last day of each work
  item
status: To Do
assignee: []
created_date: '2026-12-15 08:37'
labels: []
milestone: m-11
dependencies:
  - TASK-118
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - GLOSSARY.md
modified_files:
  - src/ai_effort_ledger/declared.py
  - tests/test_declared.py
  - tests/test_scenarios.py
ordinal: 11900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.7 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Calendar time; `architecture.md` › Modules (`declared`); `GLOSSARY.md` › Calendar time, Event of work, Active day.

**Covers:** behaviours A2a-03, A2c-04; debt —; criteria C5; depends on T1.6; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.7 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-03, A2c-04; criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

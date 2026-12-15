---
id: TASK-118
title: >-
  T1.6: selection — the whole history of the work items that have an active day
  in the period
status: To Do
assignee: []
created_date: '2026-12-15 08:36'
labels: []
milestone: m-11
dependencies:
  - TASK-89
  - TASK-91
  - TASK-93
  - TASK-115
  - TASK-116
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - docs/spec/configuration.md
  - GLOSSARY.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - src/ai_effort_ledger/index.py
  - src/ai_effort_ledger/selection.py
  - src/ai_effort_ledger/configuration/values.py
  - src/ai_effort_ledger/configuration/__init__.py
  - tests/test_index.py
  - tests/test_selection.py
  - tests/test_configuration.py
ordinal: 11800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.6 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Data flow (the paragraph of a report: what `report period` alone also selects, at any instant: the sessions that a session annotation names, the intervals of an interval annotation, and "the events of the sessions whose events a work-item rule gives that work item", on `HEAD`), › Local index (no result depends on the index); `metrics.md` › Calendar time, › Attribution (the identity that an event takes from the previous event of its session); `configuration.md` › Matching (a branch in a rule is a pattern); `GLOSSARY.md` › Event of work, Active day, Timesheet confirmation, Work-item rule; ADR 0033; D35.

**Covers:** behaviours A2c-05; debt —; criteria C1, C5; depends on T0.13, T0.14, T0.16, T1.4a, T1.4b, D9, D10, D35; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.6 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-05; criteria C1, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

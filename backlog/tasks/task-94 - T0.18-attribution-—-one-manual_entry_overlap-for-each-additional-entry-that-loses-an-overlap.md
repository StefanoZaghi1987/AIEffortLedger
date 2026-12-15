---
id: TASK-94
title: >-
  T0.18: attribution — one manual_entry_overlap for each additional entry that
  loses an overlap
status: To Do
assignee: []
created_date: '2026-12-15 08:28'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/attribution/split.py
  - tests/test_attribution.py
ordinal: 9400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.18 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Declared values (the modes), › Attribution (two entries of the same mode); `command-line.md` › JSON documents (`manual_entry_overlap`).

**Covers:** behaviours —; debt Q-34; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.18 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-34; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-162
title: >-
  T4.5: selection, declared, cli — the estimates of report period and
  estimate_after_work_started
status: To Do
assignee: []
created_date: '2026-12-15 08:49'
updated_date: '2026-12-17 15:42'
labels: []
milestone: m-14
dependencies:
  - TASK-119
  - TASK-126
  - TASK-140
  - TASK-137
  - TASK-93
  - TASK-118
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/spec/product.md
  - >-
    docs/adr/0029-an-estimate-is-an-event-so-its-instant-shows-that-it-precedes-the-work.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - src/ai_effort_ledger/selection.py
  - src/ai_effort_ledger/declared.py
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/language.py
  - tests/test_selection.py
  - tests/test_declared.py
  - tests/test_cli.py
  - tests/test_language.py
ordinal: 16200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T4.5 of `docs/plans/phase-2-implementation.md` (Milestone 4); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Estimates (an event of work that has no instant of its own counts from the start of its day), › Calendar time (the events of work); `architecture.md` › Data flow (`report period` selects the estimates at any instant), › Modules (the row `declared`); `command-line.md` › Reports (the warning), › JSON documents (`estimate_after_work_started`), › Exit codes (exit code 0); `product.md` › Phase 2, criterion 8; ADR 0029; ADR 0034.

**Covers:** behaviours A2a-17, A2b-23, A2c-27, A2c-28; debt —; criteria C5, C6, C8; depends on T4.4, T1.7, T1.13, T2.7, T2.4a, T0.16, T1.6; marks [gate] G4. O-5: the first instant of a manual entry without an interval is the start of its day.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T4.5 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-17, A2b-23, A2c-27, A2c-28; criteria C5, C6, C8
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

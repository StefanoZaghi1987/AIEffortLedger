---
id: TASK-91
title: 'T0.14: index — confirmations_of deduplicates the days and reads them in chunks'
status: To Do
assignee: []
created_date: '2026-12-15 08:26'
labels: []
milestone: m-10
dependencies:
  - TASK-89
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/index.py
  - tests/test_index.py
ordinal: 9100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.14 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Local index; `command-line.md` › Exit codes (a command that stops writes a stop error).

**Covers:** behaviours —; debt Q-22; criteria C10; depends on T0.13; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.14 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-22; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

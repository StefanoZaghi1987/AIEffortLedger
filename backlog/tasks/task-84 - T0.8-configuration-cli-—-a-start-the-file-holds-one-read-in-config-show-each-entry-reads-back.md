---
id: TASK-84
title: >-
  T0.8: configuration, cli — a start the file holds, one read in config show,
  each entry reads back
status: Done
assignee: []
created_date: '2026-12-15 08:22'
updated_date: '2026-12-16 09:49'
labels: []
milestone: m-10
dependencies:
  - TASK-83
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - docs/spec/product.md
modified_files:
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/configuration/values.py
  - src/ai_effort_ledger/days.py
  - src/ai_effort_ledger/cli/store_actions.py
  - tests/test_configuration.py
  - tests/test_days.py
  - tests/test_cli.py
ordinal: 8400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.8 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (two entries of one dated list with the same start), › Writes (the read after each append); `command-line.md` › Exit codes (`dated_fact_conflict`), › Commands (`config show`); `product.md` › Phase 2 (criterion 9).

**Covers:** behaviours —; debt Q-14, Q-40, Q-57; criteria C9, C10; depends on T0.7; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.8 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-14, Q-40, Q-57; criteria C9, C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.8: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 1 minor finding fixed (a duplicate definition of _instant_text in days.py); round 1 ruled the five points of the writer (private names imported by days, three deviations, four tests beyond the plan, two reads under the lock). After the merge: suite 1069 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

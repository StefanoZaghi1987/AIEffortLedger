---
id: TASK-138
title: >-
  T2.5: cli, index — declared list: declared usage, a manual entry by its day;
  declared retract
status: To Do
assignee: []
created_date: '2026-12-15 08:42'
labels: []
milestone: m-12
dependencies:
  - TASK-137
  - TASK-136
  - TASK-128
  - TASK-91
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - tests/fixtures/text/entries-declared-usage-en.txt
  - tests/fixtures/text/entries-manual-entry-day-en.txt
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_reports.py
  - src/ai_effort_ledger/index.py
  - tests/test_index.py
ordinal: 13800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.5 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Commands (`declared list`: the manual entries without an interval under their `day`; `declared retract`), › JSON documents (`declared list`), › Output (durations and costs in a table); `event-schema.md` › Keys and invariants (the key of an event that a command writes); ADR 0034.

**Covers:** behaviours A2b-16, A2b-17 (the part declared usage; T4.4 adds the estimate); debt —; criteria C5; depends on T2.4a, T2.4, T1.15, T0.14, T0.0a; marks — (O-5: a manual entry without an interval is listed under its `day`).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.5 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-16, A2b-17 (the part declared usage; T4.4 adds the estimate); criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

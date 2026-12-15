---
id: TASK-137
title: >-
  T2.4a: cli, events, language — declared add manual-entry --day --duration; the
  two forms of the reader
status: To Do
assignee: []
created_date: '2026-12-15 08:42'
labels: []
milestone: m-12
dependencies:
  - TASK-136
  - TASK-135
  - TASK-133
  - TASK-90
  - TASK-78
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - GLOSSARY.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - src/ai_effort_ledger/events.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_events.py
  - tests/test_cli.py
  - tests/test_index.py
  - tests/fixtures/expected/en/help_declared-add-manual-entry.txt
  - tests/fixtures/expected/it/help_declared-add-manual-entry.txt
ordinal: 13700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.4a of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** ADR 0034; `command-line.md` › Commands (the row of `declared add manual-entry`; the paragraph after the table: the commands that warn nothing for a machine whose ledger does not use their event), › Exit codes (`missing_argument`, `conflicting_arguments`, `wrong_value`, `day_after_today`); `event-schema.md` › Kinds (`manual_entry`), › Fields (`schema_version`, `start`, `end`, `day`, `duration`, `manual_mode`), › Encoding (the lowest schema version; a new form of a kind), › Keys and invariants (the two forms of a manual entry); `GLOSSARY.md` › Manual entry.

**Covers:** behaviours —; debt —; criteria C5; depends on T2.4, T2.3, T2.1, T0.13a, T0.2, T0.0a; marks — (O-5: a manual entry without an interval declares a duration of one local day).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.4a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

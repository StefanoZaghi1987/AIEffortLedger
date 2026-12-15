---
id: TASK-136
title: 'T2.4: cli, events, language — declared add usage writes declared usage'
status: To Do
assignee: []
created_date: '2026-12-15 08:42'
labels: []
milestone: m-12
dependencies:
  - TASK-133
  - TASK-135
  - TASK-75
  - TASK-90
  - TASK-114
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - docs/spec/metrics.md
  - docs/adr/0032-the-commands-of-the-declared-events-are-one-group.md
modified_files:
  - tests/fixtures/expected/en/help_declared-add-usage.txt
  - tests/fixtures/expected/it/help_declared-add-usage.txt
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/events.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_events.py
  - tests/test_language.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/help_declared-add.txt
  - tests/fixtures/expected/it/help_declared-add.txt
ordinal: 13600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.4 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Commands (`declared add usage`, the paragraphs after the table), › Form (a decimal, a currency, the token usage of declared usage, a key given twice), › Exit codes, › JSON documents (`event_uid`); ADR 0032 (the kind `usage` under `declared add`); `event-schema.md` › Fields (`tool`, `model`, `tokens`, `duration`, `cost` and `currency`, `project`), › Encoding (the currency), › Keys and invariants (what a declared usage holds); `metrics.md` › Declared values (declared usage).

**Covers:** behaviours A2b-03, A2b-05, A2b-14, A2b-46; debt Q-53 (the half `declared add usage`); criteria C5; depends on T2.1, T2.3, T0.0a, T0.13a, T1.4, D15, D28 (the grammar), D30 (a key given twice; closes R3-F09); marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-03, A2b-05, A2b-14, A2b-46; debt Q-53 (the half `declared add usage`); criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

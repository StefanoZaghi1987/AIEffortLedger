---
id: TASK-161
title: >-
  T4.4: cli, events, language — declared add estimate; declared list and
  declared retract take it
status: To Do
assignee: []
created_date: '2026-12-15 08:48'
updated_date: '2026-12-17 15:42'
labels: []
milestone: m-14
dependencies:
  - TASK-156
  - TASK-133
  - TASK-138
  - TASK-111
  - TASK-90
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - docs/spec/metrics.md
  - docs/adr/0032-the-commands-of-the-declared-events-are-one-group.md
  - >-
    docs/adr/0029-an-estimate-is-an-event-so-its-instant-shows-that-it-precedes-the-work.md
modified_files:
  - tests/fixtures/expected/en/help_declared-add-estimate.txt
  - tests/fixtures/expected/it/help_declared-add-estimate.txt
  - tests/fixtures/text/entries-estimate-en.txt
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_language.py
  - tests/test_reports_output.py
  - tests/test_reports.py
  - tests/fixtures/expected/en/help_declared-add.txt
  - tests/fixtures/expected/it/help_declared-add.txt
ordinal: 16100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T4.4 of `docs/plans/phase-2-implementation.md` (Milestone 4); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Commands (`declared add estimate`, `declared list`, `declared retract`; the paragraph after the table), › Form (a duration, a decimal, a currency, a work-item type, a size class, an AI mode), › JSON documents (`event_uid`, `declared list`); ADR 0032 (the kind `estimate` under `declared add`); `event-schema.md` › Kinds (`estimate`), › Fields (`human_time`, `agent_time`, `list_price_cost` and `currency`, `work_item_type`, `size_class`, `ai_mode`, `project` and `work_item`); `metrics.md` › Estimates; ADR 0029.

**Covers:** behaviours A2b-06, A2b-15, A2b-47, A2c-26 (and A2b-16, A2b-17 for the estimate); debt —; criteria C8; depends on T4.3, T3.1, T2.1, T2.5, T1.1, T0.13a, T0.0a, D16, D17, D28 (the grammar); marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T4.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-06, A2b-15, A2b-47, A2c-26 (and A2b-16, A2b-17 for the estimate); criteria C8
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-134
title: >-
  T2.2: configuration, cli — the reader of [[label_key]] and config add
  label-key
status: To Do
assignee: []
created_date: '2026-12-15 08:41'
labels: []
milestone: m-12
dependencies:
  - TASK-111
  - TASK-115
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_configuration.py
  - tests/test_cli.py
  - tests/fixtures/expected/en/help_config-add.txt
  - tests/fixtures/expected/it/help_config-add.txt
ordinal: 13400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.2 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (the row `[[label_key]]`), › Writes; `command-line.md` › Configuration entries (`label-key`), › Form (a label); `metrics.md` › Attribution (Labels: the allow-list).

**Covers:** behaviours A2a-27, A2c-20 (the part `config add label-key`); debt Q-45 (the part `config add label-key`); criteria C9; depends on T1.1, T1.4a; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-27, A2c-20 (the part `config add label-key`); debt Q-45 (the part `config add label-key`); criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

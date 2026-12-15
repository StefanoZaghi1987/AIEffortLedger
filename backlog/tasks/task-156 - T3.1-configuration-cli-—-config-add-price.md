---
id: TASK-156
title: 'T3.1: configuration, cli — config add price'
status: To Do
assignee: []
created_date: '2026-12-15 08:47'
labels: []
milestone: m-13
dependencies:
  - TASK-114
  - TASK-146
  - TASK-155
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - >-
    docs/adr/0028-a-value-of-a-price-factor-multiplies-the-token-prices-of-its-row.md
modified_files:
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/language.py
  - tests/test_configuration.py
  - tests/test_cli.py
  - tests/fixtures/expected/en/help_config-add.txt
  - tests/fixtures/expected/it/help_config-add.txt
ordinal: 15600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T3.1 of `docs/plans/phase-2-implementation.md` (Milestone 3); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Configuration entries (`price`), › Form (a decimal, a currency, the split of `<left>=<right>`, a key given twice); `configuration.md` › Writes (quoted keys and inline tables), › Format (the row `[[price]]`; a price takes any number of decimals); ADR 0028.

**Covers:** behaviours A2a-38, A2c-22 (the part `config add price`); debt —; criteria C9; depends on T1.4, T2.11, T2.20, D16, D30 (a key given twice; closes R3-F09); marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T3.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-38, A2c-22 (the part `config add price`); criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

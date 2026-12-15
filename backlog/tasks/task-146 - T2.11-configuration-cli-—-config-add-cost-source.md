---
id: TASK-146
title: 'T2.11: configuration, cli — config add cost-source'
status: To Do
assignee: []
created_date: '2026-12-15 08:44'
labels: []
milestone: m-12
dependencies:
  - TASK-145
  - TASK-134
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - >-
    docs/adr/0027-an-agent-output-is-paid-by-the-cost-source-that-the-person-dates-for-its-provider.md
modified_files:
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_configuration.py
  - tests/fixtures/expected/en/help_config-add.txt
  - tests/fixtures/expected/it/help_config-add.txt
ordinal: 14600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.11 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Configuration entries (`cost-source`), › Form (a decimal, a currency, a day), › Exit codes (`dated_fact_conflict`, `missing_argument`, `conflicting_arguments`, `wrong_value`); `configuration.md` › Writes, › Format (the name of a cost source is unique); ADR 0027.

**Covers:** behaviours A2a-29, A2b-31, A2c-20 (the part `config add cost-source`); debt —; criteria C9; depends on T2.10, T2.2, D15; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.11 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-29, A2b-31, A2c-20 (the part `config add cost-source`); criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-157
title: 'T3.2: configuration, cli — config add model-provider'
status: To Do
assignee: []
created_date: '2026-12-15 08:47'
labels: []
milestone: m-13
dependencies:
  - TASK-156
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - >-
    docs/adr/0028-a-value-of-a-price-factor-multiplies-the-token-prices-of-its-row.md
modified_files:
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/cli/store_actions.py
  - tests/test_configuration.py
  - tests/test_cli.py
ordinal: 15700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T3.2 of `docs/plans/phase-2-implementation.md` (Milestone 3); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Configuration entries (`model-provider`); `configuration.md` › Format (the row `[[model_provider]]`; a provider identifier; the key of a provider row is its model), › Writes; ADR 0028.

**Covers:** behaviours A2a-39, A2b-32 (with T3.1), A2c-22 (the part `config add model-provider`); debt —; criteria C9; depends on T3.1; marks [gate] G4.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T3.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-39, A2b-32 (with T3.1), A2c-22 (the part `config add model-provider`); criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

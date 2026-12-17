---
id: TASK-160
title: 'T4.3: configuration, cli — config add work-item-type'
status: To Do
assignee: []
created_date: '2026-12-15 08:48'
labels: []
milestone: m-14
dependencies:
  - TASK-159
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - docs/spec/product.md
  - >-
    docs/adr/0026-parts-of-later-phases-that-need-no-evidence-run-beside-phase-2.md
modified_files:
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/cli/store_actions.py
  - tests/test_cli.py
ordinal: 16000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T4.3 of `docs/plans/phase-2-implementation.md` (Milestone 4); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Configuration entries (`work-item-type`); `configuration.md` › Writes, › Format (the row `[[work_item_type]]`; `machine_cannot_read_entry`); `product.md` › Phases (4a); ADR 0026.

**Covers:** behaviours A2b-33, A2c-25; debt —; criteria C9; depends on T4.2; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T4.3 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-33, A2c-25; criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-159
title: >-
  T4.2: configuration, cli, store, language — config add warns
  machine_cannot_read_entry
status: To Do
assignee: []
created_date: '2026-12-15 08:48'
labels: []
milestone: m-14
dependencies:
  - TASK-158
  - TASK-115
  - TASK-93
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - >-
    docs/adr/0030-a-version-leaves-out-a-configuration-entry-that-it-does-not-know.md
modified_files:
  - src/ai_effort_ledger/store/segments.py
  - src/ai_effort_ledger/store/__init__.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/cli/output.py
  - src/ai_effort_ledger/language.py
  - tests/test_store.py
  - tests/test_cli.py
  - tests/test_language.py
  - docs/spec/configuration.md
ordinal: 15900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T4.2 of `docs/plans/phase-2-implementation.md` (Milestone 4); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (the sentences on `machine_cannot_read_entry`: the newest event of a machine, a machine with no event, a development version); `command-line.md` › Configuration entries, › JSON documents (`machine_cannot_read_entry`), › Exit codes (the warning keeps exit code 0); `event-schema.md` › Fields (`writer_version`); ADR 0030.

**Covers:** behaviours A2a-19, A2b-34, A2c-24; debt —; criteria C6; depends on T4.1, T1.4a (`config add work-item-rule`), T0.16 (`Decoded.known`), D21, D31; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T4.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-19, A2b-34, A2c-24; criteria C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

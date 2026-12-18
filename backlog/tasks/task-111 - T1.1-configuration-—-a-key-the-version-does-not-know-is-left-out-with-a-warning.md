---
id: TASK-111
title: >-
  T1.1: configuration — a key the version does not know is left out, with a
  warning
status: Done
assignee: []
created_date: '2026-12-15 08:35'
updated_date: '2026-12-18 21:45'
labels: []
milestone: m-11
dependencies:
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - >-
    docs/adr/0030-a-version-leaves-out-a-configuration-entry-that-it-does-not-know.md
modified_files:
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/language.py
  - src/ai_effort_ledger/setup.py
  - src/ai_effort_ledger/cli/output.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/cli/setup_actions.py
  - tests/test_configuration.py
  - tests/test_language.py
  - tests/test_cli.py
ordinal: 11100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.1 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format ("From version 0.1.2"); `command-line.md` › Exit codes, › JSON documents (`configuration_entry_unknown`); ADR 0030.

**Covers:** behaviours A2a-16, A2b-35, A2c-23; debt Q-43; criteria C6; depends on T0.0a, D12, D20; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-16, A2b-35, A2c-23; debt Q-43; criteria C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T1.1: ...' (squash of 2 commit(s)). Review: APPROVED round 1, 0 findings (WSL 1208 OK); one note applied by the master: a test name. After the merge: suite 1220 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

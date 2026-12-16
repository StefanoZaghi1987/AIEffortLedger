---
id: TASK-102
title: >-
  T0.26: cli, platform, setup, language — the entry runs the absolute path of
  the installed command
status: Done
assignee: []
created_date: '2026-12-15 08:33'
updated_date: '2026-12-16 19:03'
labels: []
milestone: m-10
dependencies:
  - TASK-101
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/cli/setup_actions.py
  - src/ai_effort_ledger/platform/scheduler.py
  - src/ai_effort_ledger/platform/__init__.py
  - src/ai_effort_ledger/setup.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_setup.py
  - tests/test_language.py
ordinal: 10200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.26 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Frequency (the entry of the scheduled ingestion); `command-line.md` › Exit codes (`installed_command_not_found`; its two rows are on `HEAD`), › Setup (step 6); D2.

**Covers:** behaviours —; debt Q-19; criteria C10; depends on T0.25, D2; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.26 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-19; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.26: ...' (squash of 6 commit(s)). Review: APPROVED round 2, 2 findings fixed. After the merge: suite 1103 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.26: ...' (squash of 1 commit(s)). Review: fix round of the red CI, APPROVED round 1, 0 findings; the reviewer ran tests/test_setup.py and the full suite in WSL too. After the merge: suite 1108 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

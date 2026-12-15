---
id: TASK-91
title: 'T0.14: index — confirmations_of deduplicates the days and reads them in chunks'
status: Done
assignee: []
created_date: '2026-12-15 08:26'
updated_date: '2026-12-15 12:08'
labels: []
milestone: m-10
dependencies:
  - TASK-89
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/index.py
  - tests/test_index.py
ordinal: 9100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.14 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Local index; `command-line.md` › Exit codes (a command that stops writes a stop error).

**Covers:** behaviours —; debt Q-22; criteria C10; depends on T0.13; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.14 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-22; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.14: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings; the read runs inside _read_transaction like session_events (justified). After the merge: suite 1028 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

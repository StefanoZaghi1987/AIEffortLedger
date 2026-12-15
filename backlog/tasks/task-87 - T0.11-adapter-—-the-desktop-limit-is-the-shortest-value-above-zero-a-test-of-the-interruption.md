---
id: TASK-87
title: >-
  T0.11: adapter — the desktop limit is the shortest value above zero; a test of
  the interruption
status: Done
assignee: []
created_date: '2026-12-15 08:24'
updated_date: '2026-12-15 10:53'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/claude-code-adapter.md
modified_files:
  - src/ai_effort_ledger/adapters/claude_code/retention.py
  - tests/test_adapter_claude_code.py
ordinal: 8700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.11 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `claude-code-adapter.md` › Retention (`desktopSessionCleanupPeriodDays`), › Records and events (the row of the interruption).

**Covers:** behaviours —; debt Q-28, Q-41; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.11 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-28, Q-41; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.11: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings. After the merge: suite 1013 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

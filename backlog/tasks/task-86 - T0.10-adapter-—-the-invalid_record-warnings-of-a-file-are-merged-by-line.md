---
id: TASK-86
title: 'T0.10: adapter — the invalid_record warnings of a file are merged by line'
status: Done
assignee: []
created_date: '2026-12-15 08:23'
updated_date: '2026-12-18 11:14'
labels: []
milestone: m-10
dependencies:
  - TASK-85
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/claude-code-adapter.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/adapters/claude_code/reading.py
  - tests/test_adapter_claude_code.py
ordinal: 8600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.10 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `claude-code-adapter.md` › Native logs (the first 10 records of a file); `command-line.md` › JSON documents (`invalid_record`, `invalid_records_summary`).

**Covers:** behaviours —; debt Q-25; criteria C10; depends on T0.9; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.10 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-25; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.10: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1183 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

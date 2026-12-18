---
id: TASK-85
title: 'T0.9: adapter, ingestion, language, cli — two folders that hold one session'
status: Done
assignee: []
created_date: '2026-12-15 08:23'
updated_date: '2026-12-18 06:33'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/adapters/claude_code/reading.py
  - src/ai_effort_ledger/ingestion/run.py
  - src/ai_effort_ledger/ingestion/state.py
  - src/ai_effort_ledger/language.py
  - src/ai_effort_ledger/cli/output.py
  - tests/test_adapter_claude_code.py
  - tests/test_ingestion.py
  - tests/test_cli.py
  - tests/test_language.py
ordinal: 8500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.9 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Adapters (two folders with the same session identifier); `command-line.md` › Exit codes, › JSON documents (`ambiguous_session_folder`, `session_copies_differ`).

**Covers:** behaviours —; debt Q-06; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.9 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-06; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.9: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 2 findings fixed (F1 blocking, F2 minor); WSL 1153 OK. After the merge: suite 1153 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.9: ...' (squash of 3 commit(s)). Review: APPROVED round 4 of the stale copy (reviews 3 and 4), 1 blocking finding fixed; suite 1169 OK on Windows and WSL. After the merge: suite 1169 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-174
title: >-
  T0.37: the code checks through uvx — one dated note; adopt, reject, or defer
  each tool by its numbers
status: Done
assignee: []
created_date: '2026-12-17 15:25'
updated_date: '2026-12-17 19:09'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - CLAUDE.md
  - docs/spec/architecture.md
  - docs/research/lint-tool-2026-11.md
modified_files:
  - docs/research/code-checks-2026-12.md
ordinal: 17400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.37 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `CLAUDE.md` › Core (the static check `python -I tests/style.py`; only the standard library and `tzdata` at run time, and any other dependency, also for development only, asks the owner first); `architecture.md` › Tests (the workflow and the static check); `docs/research/lint-tool-2026-11.md` (the comparison of the static checks of Phase 0, which chose the checker of the standard library); the ruling A4 of the owner of 2026-12-17 and the ruling by delegation R6 (issue #4); D42.

**Covers:** behaviours —; debt —; criteria —; depends on D42 (nothing that is not on `HEAD`: the tools read a copy of the tree); marks [master] (the master of the execution with a helper subagent; Step 2 is `[gate]`, because `uvx` fetches a tool at its first run, a command of the network; Step 5 is `[flag]`, because a tool is adopted only by a new decision of the owner).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.37 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #3 Each step marked `[flag]` stopped the task until the owner ruled
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.37: ...' (squash of 3 commit(s)). Review: APPROVED round 3, 5 findings fixed and 1 closed by a measurement. After the merge: suite 1129 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

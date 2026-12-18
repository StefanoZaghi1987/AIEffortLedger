---
id: TASK-90
title: >-
  T0.13a: cli, attribution, index — <project> takes also the name that a report
  shows
status: Done
assignee: []
created_date: '2026-12-15 08:25'
updated_date: '2026-12-18 11:19'
labels: []
milestone: m-10
dependencies:
  - TASK-75
  - TASK-89
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/attribution/names.py
  - src/ai_effort_ledger/attribution/__init__.py
  - src/ai_effort_ledger/index.py
  - tests/test_cli.py
  - tests/test_attribution.py
  - tests/test_index.py
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.13a of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Form (a project), › Exit codes (`ambiguous_name`); `metrics.md` › Attribution (the name that reports show for a project); G0, P1.

**Covers:** behaviours —; debt —; criteria C10; depends on T0.0a, T0.13; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.13a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.13a: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 2 minor findings fixed; one sentence of architecture.md by ruling. After the merge: suite 1191 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-83
title: >-
  T0.7: configuration — the reader refuses three values: a category, a folder, a
  reversed range
status: Done
assignee: []
created_date: '2026-12-15 08:22'
updated_date: '2026-12-16 08:18'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
modified_files:
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/__init__.py
  - tests/test_configuration.py
  - tests/test_cli.py
ordinal: 8300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.7 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (the values the reader cannot accept), › Matching (a folder in a rule), › Writes (the checks before an append).

**Covers:** behaviours —; debt Q-15, Q-35, Q-38; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.7 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-15, Q-35, Q-38; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.7: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1051 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

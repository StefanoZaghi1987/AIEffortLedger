---
id: TASK-82
title: 'T0.6: language — two Italian texts take the terms of the glossary'
status: Done
assignee: []
created_date: '2026-12-15 08:21'
updated_date: '2026-12-16 07:55'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - GLOSSARY.md
modified_files:
  - src/ai_effort_ledger/language.py
  - tests/test_language.py
  - tests/fixtures/text/timesheet-it.txt
ordinal: 8200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.6 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `GLOSSARY.md` › Invocation, › Minimum attention time.

**Covers:** behaviours —; debt Q-17; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.6 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-17; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.6: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1046 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

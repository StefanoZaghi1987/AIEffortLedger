---
id: TASK-106
title: 'T0.30: platform — a fully detached start of a command'
status: Done
assignee: []
created_date: '2026-12-15 08:34'
updated_date: '2026-12-16 09:40'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
modified_files:
  - src/ai_effort_ledger/platform/detached.py
  - tests/test_platform_detached.py
  - docs/spec/architecture.md
  - src/ai_effort_ledger/platform/__init__.py
ordinal: 10600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.30 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Runtime (a copy of itself), › Modules (the row of `platform`); D4, D6; behaviour A2c-31.

**Covers:** behaviours A2c-31; debt —; criteria C7; depends on D4, D6; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.30 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-31; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.30: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 1 minor finding fixed (the entry Detached copy of GLOSSARY.md, a file outside the Files line by plan 278); round 1 ruled the constant name, the row of architecture.md and the ResourceWarning. After the merge: suite 1059 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

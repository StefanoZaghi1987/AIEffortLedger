---
id: TASK-167
title: 'T5.5: Acceptance walk of Phase 2'
status: To Do
assignee: []
created_date: '2026-12-15 08:50'
updated_date: '2026-12-17 15:47'
labels: []
milestone: m-15
dependencies:
  - TASK-166
  - TASK-178
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - CLAUDE.md
modified_files:
  - README.md
ordinal: 16700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.5 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `product.md` › Phase 2 (acceptance criteria; End of the phase), › Phases; `CLAUDE.md` › Documents, › Privacy.

**Covers:** behaviours —; debt Q-60 (the rule of the walk); criteria C1–C7, C9, and C10; depends on T5.4, T5.1a; marks [gate] G4.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.5 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-60 (the rule of the walk); criteria C1–C7, C9, and C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

---
id: TASK-81
title: 'T0.5: repository — the root commit from the HEAD of the common git directory'
status: Done
assignee: []
created_date: '2026-12-15 08:21'
updated_date: '2026-12-18 16:59'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - >-
    docs/adr/0018-a-missing-folder-resolves-through-its-nearest-existing-parent.md
modified_files:
  - src/ai_effort_ledger/repository/objects.py
  - src/ai_effort_ledger/repository/discovery.py
  - src/ai_effort_ledger/repository/__init__.py
  - tests/test_repository.py
ordinal: 8100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.5 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Repository identity; ADR 0018.

**Covers:** behaviours —; debt Q-32; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.5 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-32; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.5: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no findings; two deviations judged justified. After the merge: suite 1014 tests OK; style exit 0.

Review of M0, third reader (2026-12-18, exec/reports/M0-review-3.md): H1 IMPORTANT and H2 SUGGESTION in repository/ (discovery.py:195-199; objects.py:184-185 and :298). A fix round of T0.5 is due: order exec/orders/T0.5-fix-m0.md (handoff part 101).

Landed on feat-phase-2-implementation by the commit 'Task T0.5: ...' (squash of 2 commit(s)). Review: APPROVED, round 2, 0 findings in two rounds. After the merge: suite 1201 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

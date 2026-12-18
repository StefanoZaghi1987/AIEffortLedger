---
id: TASK-117
title: >-
  T1.5: metrics — token usage by model and by token category, for the person and
  for each bucket
status: Done
assignee: []
created_date: '2026-12-15 08:36'
updated_date: '2026-12-18 21:27'
labels: []
milestone: m-11
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - docs/spec/event-schema.md
modified_files:
  - src/ai_effort_ledger/metrics/usage.py
  - src/ai_effort_ledger/metrics/__init__.py
  - src/ai_effort_ledger/attribution/split.py
  - tests/test_metrics.py
  - tests/test_attribution.py
  - tests/test_scenarios.py
ordinal: 11700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.5 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Quantities (token usage; the paragraph on the sums of the parts); `architecture.md` › Modules (`metrics`, `attribution`); `event-schema.md` › Fields (`model`, `tokens`, `token_parts`).

**Covers:** behaviours A2a-04, A2b-52, A2c-03; debt —; criteria C2; depends on D13; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.5 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-04, A2b-52, A2c-03; criteria C2
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T1.5: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1205 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

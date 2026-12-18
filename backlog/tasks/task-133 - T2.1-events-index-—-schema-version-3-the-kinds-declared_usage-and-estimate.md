---
id: TASK-133
title: 'T2.1: events, index — schema version 3: the kind declared_usage'
status: Done
assignee: []
created_date: '2026-12-15 08:41'
updated_date: '2026-12-18 21:35'
labels: []
milestone: m-12
dependencies:
  - TASK-78
  - TASK-93
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/event-schema.md
  - docs/spec/architecture.md
  - docs/adr/0023-event-keys-come-from-source-facts-and-the-schema-only-grows.md
  - docs/adr/0035-no-estimate-is-recorded-a-work-item-is-read-not-forecast.md
modified_files:
  - src/ai_effort_ledger/events.py
  - tests/test_events.py
  - src/ai_effort_ledger/index.py
  - tests/test_index.py
ordinal: 13300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.1 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `event-schema.md` › Kinds (the row `declared_usage`), › Fields (the rows `schema_version`, `duration`, `cost`, `currency`), › Encoding ("`3` for declared usage and for a manual entry without an interval"), › Keys and invariants (the bullet that begins "A declared usage (Phase 2) holds at least one of", and the bullet of the companion fields); `architecture.md` › Local index; ADR 0023, ADR 0035.

**Covers:** behaviours A2b-49, A2b-50, A2c-19; debt Q-53 (the half of the reader); criteria C6; depends on T0.2, T0.16, D10, D17, D38; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-49, A2b-50, A2c-19; debt Q-53 (the half of the reader); criteria C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T2.1: ...' (squash of 2 commit(s)). Review: APPROVED round 2, 1 finding fixed. After the merge: suite 1213 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

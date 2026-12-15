---
id: TASK-77
title: >-
  T0.1: events — the reader checks event_uid, the calendar, and the items of two
  fields
status: Done
assignee: []
created_date: '2026-12-15 08:20'
updated_date: '2026-12-15 10:44'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/event-schema.md
  - docs/adr/0023-event-keys-come-from-source-facts-and-the-schema-only-grows.md
modified_files:
  - src/ai_effort_ledger/events.py
  - tests/test_events.py
ordinal: 7700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.1 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `event-schema.md` › Encoding (the table and the limits of the reader), › Fields (`entries`, `purged_sessions`); ADR 0023.

**Covers:** behaviours —; debt Q-11, Q-12, Q-13; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-11, Q-12, Q-13; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.1: ...' (squash of 2 commit(s)). Review: APPROVED round 1, no findings; one docstring re-wrapped on a note. After the merge: suite 1011 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-93
title: >-
  T0.16: selection, index, events — newer_schema_version; left-out lines keep
  their fields
status: Done
assignee: []
created_date: '2026-12-15 08:27'
updated_date: '2026-12-16 07:48'
labels: []
milestone: m-10
dependencies:
  - TASK-91
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/event-schema.md
  - docs/spec/command-line.md
  - docs/adr/0023-event-keys-come-from-source-facts-and-the-schema-only-grows.md
modified_files:
  - src/ai_effort_ledger/events.py
  - src/ai_effort_ledger/index.py
  - src/ai_effort_ledger/selection.py
  - tests/test_events.py
  - tests/test_selection.py
  - tests/test_index.py
ordinal: 9300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.16 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `event-schema.md` › Encoding (the warning of an older ledger); `command-line.md` › JSON documents (`newer_schema_version`); ADR 0023; G0, P2.

**Covers:** behaviours —; debt Q-26; criteria C10; depends on T0.14; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.16 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-26; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.16: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1045 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

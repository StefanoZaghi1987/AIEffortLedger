---
id: TASK-78
title: 'T0.2: events, adapter — each written event takes its lowest schema version'
status: Done
assignee: []
created_date: '2026-12-15 08:20'
updated_date: '2026-12-15 12:39'
labels: []
milestone: m-10
dependencies:
  - TASK-77
  - TASK-75
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/event-schema.md
  - docs/adr/0023-event-keys-come-from-source-facts-and-the-schema-only-grows.md
modified_files:
  - src/ai_effort_ledger/events.py
  - src/ai_effort_ledger/adapters/claude_code/mapping.py
  - tests/test_events.py
  - tests/test_adapter_claude_code.py
  - tests/test_privacy.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/declared-list_annotations.json
  - tests/fixtures/expected/en/declared-list_declared_day.json
ordinal: 7800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.2 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `event-schema.md` › Encoding (the lowest schema version), › Fields (`schema_version`); ADR 0023.

**Covers:** behaviours —; debt Q-10; criteria C10; depends on T0.1, T0.0a; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-10; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.2: ...' (squash of 2 commit(s)). Review: APPROVED round 1, no findings; three deviations judged justified; FIELD_VERSIONS made private on a note. After the merge: suite 1031 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

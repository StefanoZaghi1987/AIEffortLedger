---
id: TASK-88
title: >-
  T0.12: adapter, metrics — an event whose record shows no invocation inherits
  the last one shown
status: Done
assignee: []
created_date: '2026-12-15 08:24'
updated_date: '2026-12-15 12:00'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/claude-code-adapter.md
  - docs/spec/event-schema.md
  - docs/adr/0015-a-purge-names-the-corrected-version.md
modified_files:
  - docs/spec/claude-code-adapter.md
  - docs/spec/event-schema.md
  - src/ai_effort_ledger/adapters/claude_code/mapping.py
  - src/ai_effort_ledger/metrics/human.py
  - tests/test_adapter_claude_code.py
  - tests/test_metrics.py
  - tests/test_scenarios.py
ordinal: 8800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.12 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `claude-code-adapter.md` › Session fields (`entrypoint`); `event-schema.md` › Fields (`invocation`); ADR 0015.

**Covers:** behaviours —; debt Q-30, Q-29; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.12 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-30, Q-29; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.12: ...' (squash of 3 commit(s)). Review: APPROVED round 1; rename to _warn_unknown_invocation, two docstrings, one test of the inherited invocation from a meta record added on notes. After the merge: suite 1025 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

---
id: TASK-175
title: 'T0.38: adapter — the page and the code after the rulings that T0.35 proposes'
status: Done
assignee: []
created_date: '2026-12-17 15:27'
updated_date: '2026-12-18 16:00'
labels: []
milestone: m-10
dependencies:
  - TASK-172
  - TASK-85
  - TASK-86
  - TASK-87
  - TASK-88
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/claude-code-adapter.md
  - docs/spec/event-schema.md
  - docs/spec/ingestion.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
  - CLAUDE.md
modified_files:
  - tests/fixtures/claude_code/turn_origin.jsonl
  - docs/spec/claude-code-adapter.md
  - src/ai_effort_ledger/adapters/claude_code/mapping.py
  - src/ai_effort_ledger/adapters/claude_code/tables.py
  - tests/test_adapter_claude_code.py
  - tests/test_privacy.py
  - tests/fixtures/claude_code/no_event_types.jsonl
ordinal: 17500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.38 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `claude-code-adapter.md` › To be confirmed (the items that the rulings close), › Records and events (the list of the record types that produce no event; the rule of the text tags of a `user` record that has no `origin`; the warning for a type that the table and the list do not name), › Forks; `event-schema.md` › Fields (`input_origin`), › Keys and invariants (the rule of forked sessions); `ingestion.md` › Adapters (a record type or a structure that the adapter does not know produces a warning with the record type and the format version, never an event with a guessed meaning); `command-line.md` › JSON documents (`unknown_record_type`); `architecture.md` › Tests (adapter fixtures); `docs/research/native-log-survey-2026-12.md` (the evidence of each ruling); `CLAUDE.md` › Documents (the ruling becomes a sentence in the body of the page), › Privacy.

**Covers:** behaviours —; debt —; criteria C10; depends on T0.35, T0.9, T0.10, T0.11, T0.12; marks [flag] (Step 1 stops the task until the three rulings are written: by the master on the delegation of the owner, or by the owner on the card of M0; T0.35 proposes, this task lands).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.38 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 Each step marked `[flag]` stopped the task until the owner ruled
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.38: ...' (squash of 3 commit(s)). Review: APPROVED round 2 (round 1 APPROVED with two notes, ruled as ruling 6 and its extension); 1160 OK. After the merge: suite 1160 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.38: ...' (squash of 4 commit(s)). Review: APPROVED round 6; the finding of round 5 fixed. After the merge: suite 1179 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.38: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings. After the merge: suite 1194 tests OK; style exit 0.

Review of M0, third reader (2026-12-18, exec/reports/M0-review-3.md): H3 SUGGESTION, two rules of subagents.py that no test pins (lines 115; 81-82). A fix round of T0.38, tests alone, is due: order exec/orders/T0.38-fix-m0-h3.md (handoff part 101).

Landed on feat-phase-2-implementation by the commit 'Task T0.38: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings (the fix round H3 of the third review of M0). After the merge: suite 1196 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

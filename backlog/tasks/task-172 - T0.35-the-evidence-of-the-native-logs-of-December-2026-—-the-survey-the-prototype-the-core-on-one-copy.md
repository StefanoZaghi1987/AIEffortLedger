---
id: TASK-172
title: >-
  T0.35: the evidence of the native logs of December 2026 — the survey, the
  prototype, the core on one copy
status: Done
assignee: []
created_date: '2026-12-17 15:24'
updated_date: '2026-12-17 22:42'
labels: []
milestone: m-10
dependencies:
  - TASK-78
  - TASK-88
  - TASK-92
  - TASK-100
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/claude-code-adapter.md
  - docs/spec/event-schema.md
  - docs/spec/ingestion.md
  - docs/spec/metrics.md
  - docs/spec/product.md
  - docs/research/native-log-survey-2026-11.md
  - docs/research/validation-2026-11.md
  - docs/research/fork-2026-11.md
  - CLAUDE.md
modified_files:
  - docs/research/native-log-survey-2026-12.md
  - docs/research/validation-2026-12.md
  - prototype/survey.py
  - prototype/validate.py
ordinal: 17200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.35 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `claude-code-adapter.md` › To be confirmed (the items that wait for a real sample of a native log), › Native logs, › Session fields, › Records and events, › Forks; `event-schema.md` › To be confirmed (the fork), › Keys and invariants (the rule of forked sessions); `ingestion.md` › Adapters (a record type or a structure that the adapter does not know produces a warning and no event), › To be confirmed; `metrics.md` › Human time, › Agent time, › Uncertainty, › To be confirmed; `product.md` › Phase 2 › End of the phase (an open point that waits for evidence closes when the evidence exists); `docs/research/native-log-survey-2026-11.md`, `docs/research/validation-2026-11.md`, and `docs/research/fork-2026-11.md` (the notes of Phase 0, the models of the two notes); `CLAUDE.md` › Documents, › Privacy, › Prototype; the rulings by delegation R1 and R5 of 2026-12-17 (issue #4: no diary protocol; no new mechanism for the format of the native logs).

**Covers:** behaviours —; debt —; criteria —; depends on T0.2, T0.12, T0.15, T0.24 (the adapter, the ingestion, and the reports of a day that the steps run, as the tasks of M0 give them on the commit of the run); marks [master] (the master of the execution with a helper subagent, never a writer in a wave: the copy holds the text of prompts, and the core and the prototype run on it in a temporary world; nothing after T0.24 is needed, so the task runs as soon as the copy is ready).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.35 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.35: ...' (squash of 6 commit(s)). Review: APPROVED round 2, 4 findings fixed. After the merge: suite 1160 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

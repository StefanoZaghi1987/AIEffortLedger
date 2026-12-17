---
id: TASK-173
title: >-
  T0.36: the projects of Claude — the dated note and the list of the check of
  the owner
status: Done
assignee: []
created_date: '2026-12-17 15:24'
updated_date: '2026-12-17 19:52'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - docs/spec/claude-code-adapter.md
  - docs/spec/ingestion.md
  - GLOSSARY.md
  - CLAUDE.md
modified_files:
  - docs/research/claude-projects-2026-12.md
ordinal: 17300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.36 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `product.md` › Phase 2 › Problem (work that leaves no native log on the machine stays out of each figure until the person declares it; a session that runs on a machine of the person counts, whatever device drives it and whatever starts it), › Non-goals (no network access: the ledger opens no connection in any phase); `claude-code-adapter.md` › Native logs (the folders of native logs and the session files that the adapter reads); `ingestion.md` › Frequency (the hook of Phase 3); `GLOSSARY.md` › Session, › Machine, › Project (a project of Claude, a conversation with threads at claude.ai, is not a project of the ledger), › Adapter; the handbook of Claude Code as it was fetched on 2026-12-17 (Projects, Remote Control, cloud sessions), quoted with its date; `CLAUDE.md` › Documents, › Privacy; D41.

**Covers:** behaviours —; debt —; criteria —; depends on D41 (nothing that is not on `HEAD`: the note reads the pages of the specification and the three pages of the handbook as they were fetched); marks [master] (the master of the execution with a helper subagent; the task blocks nothing — its check is not a gate, and its result goes to the card of M0).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.36 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
FLAG at the review (2026-12-17, session [39c889]): F1. CLAUDE.md Documents says ratios only for docs/research; the plan of this task says names and counts. The note on wt/T0.36 = 98f2683 holds twelve absolute counts of the folders of native logs of the machine. The owner rules: (a) keep the counts and name in the note the allowance of the plan; (b) the three totals and the rest as shares. The task blocks nothing else. Escalations line 1353; X/reports/T0.36-review-1.md. Its three minor findings are fixed in 98f2683.

Landed on feat-phase-2-implementation by the commit 'Task T0.36: ...' (squash of 3 commit(s)). Review: APPROVED round 2 (F1 ruled by delegation: road b; F2-F4 fixed). After the merge: suite 1129 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

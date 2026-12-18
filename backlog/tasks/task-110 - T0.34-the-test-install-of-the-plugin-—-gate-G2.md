---
id: TASK-110
title: 'T0.34: the test install of the plugin — gate G2'
status: In Progress
assignee: []
created_date: '2026-12-15 08:35'
updated_date: '2026-12-18 12:02'
labels: []
milestone: m-10
dependencies:
  - TASK-109
  - TASK-108
  - TASK-76
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - GLOSSARY.md
  - docs/spec/architecture.md
  - docs/research/claude-code-plugin-2026-11.md
  - docs/spec/product.md
  - docs/research/wsl-store-folder-2026-12.md
modified_files:
  - docs/research/plugin-test-install-<YYYY-MM>.md
  - .claude-plugin/marketplace.json
  - docs/spec/ingestion.md
  - docs/spec/architecture.md
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.34 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › To be confirmed (the first item: the `git-subdir` entry, the substitution of `ledger_command`, the async `SessionEnd` hook, the copy under a job object on Windows), › Frequency; `GLOSSARY.md` › Test install; `architecture.md` › Release (step 3, the procedure of a temporary store); `docs/research/claude-code-plugin-2026-11.md` › 2, › 8; D7, D8; behaviour A2c-34; `ingestion.md` › Store (a Linux environment), `product.md` › Phase 2 (criterion 7: the copy of `ingest --detach` in a Linux environment) and `docs/research/wsl-store-folder-2026-12.md` › What was not verified (O-2).

**Covers:** behaviours A2c-34; debt Q-54; criteria C7; depends on T0.33, T0.32, T0.0b, D7, D8; marks [gate] (two commits: the note before G2, the pages after it) — G2: the owner pushes the branch, then gives the result of the test install, and rules the two edits of the specification that the note proposes with `[flag]`; on a failure, the owner rules what becomes of the plugin and of C7 before T5.1, T6.2, and T6.4. G4 after this task: the owner says whether the branch is pushed, and the six jobs of the workflow pass before T1.1. O-2: Step 3 also checks that the copy of `ingest --detach` outlives, in a Linux environment, the session that started it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.34 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-34; debt Q-54; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 Each step marked `[flag]` stopped the task until the owner ruled
- [ ] #5 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-18: the fourth pass of the preparation runs (orders/T0.34-prep-fix-4.md); then Step 2 by the master, then the card of G2.

2026-12-18 [f5a939]: Step 2 done (2.1 to 2.17 ok). Waits at gate G2: the owner runs Parts B and C of the file of commands, then rules the six points of the card.
<!-- SECTION:NOTES:END -->

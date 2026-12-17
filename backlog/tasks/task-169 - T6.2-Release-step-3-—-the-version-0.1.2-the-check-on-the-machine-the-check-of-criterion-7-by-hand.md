---
id: TASK-169
title: >-
  T6.2: Release step 3 — the version 0.1.2, the check on the machine, the check
  of criterion 7 by hand
status: To Do
assignee: []
created_date: '2026-12-15 08:50'
updated_date: '2026-12-17 15:49'
labels: []
milestone: m-16
dependencies:
  - TASK-168
  - TASK-76
  - TASK-80
  - TASK-110
  - TASK-178
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/spec/product.md
  - docs/research/hidden-window-2026-12.md
  - docs/spec/ingestion.md
  - >-
    docs/adr/0026-parts-of-later-phases-that-need-no-evidence-run-beside-phase-2.md
  - docs/adr/0032-the-commands-of-the-declared-events-are-one-group.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - docs/research/wsl-store-folder-check-<YYYY-MM>.md
  - pyproject.toml
  - plugin/.claude-plugin/plugin.json
  - README.md
  - docs/research/benchmark-v0.1.2-<YYYY-MM>.md
  - docs/spec/architecture.md
  - docs/spec/ingestion.md
ordinal: 16900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T6.2 of `docs/plans/phase-2-implementation.md` (Milestone 6); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Release (steps 3 and 4), › Runtime (a version with a development mark), › Project structure; `command-line.md` › Setup, › Commands (`ingest` with `--detach`); `product.md` › Phase 2 (criterion 7); `hidden-window-2026-12.md` › 9; ADR 0026; ADR 0032 › Consequences and ADR 0033 (the notes of release 0.1.2); `ingestion.md` › Store (a Linux environment; O-2).

**Covers:** behaviours A2c-36; debt —; criteria C7; depends on T6.1, T0.0b, T0.4, T0.34, T5.1a, D28, D30, D31, D36; marks [gate] (G7). O-2: Step 2 repeats with the release the check of the two systems on one store folder.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T6.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-36; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

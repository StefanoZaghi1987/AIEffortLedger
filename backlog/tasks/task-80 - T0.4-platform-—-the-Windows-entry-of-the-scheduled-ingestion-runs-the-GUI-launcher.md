---
id: TASK-80
title: >-
  T0.4: platform — the Windows entry of the scheduled ingestion runs the GUI
  launcher
status: To Do
assignee: []
created_date: '2026-12-15 08:21'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/architecture.md
  - docs/research/hidden-window-2026-12.md
  - docs/adr/0031-the-scheduled-ingestion-on-windows-runs-a-gui-launcher.md
modified_files:
  - pyproject.toml
  - src/ai_effort_ledger/platform/scheduler.py
  - src/ai_effort_ledger/platform/__init__.py
  - src/ai_effort_ledger/setup.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/cli/output.py
  - tests/test_platform.py
  - tests/test_package.py
  - tests/test_cli.py
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.4 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Frequency (the entry of the scheduled ingestion); `architecture.md` › Runtime; `docs/research/hidden-window-2026-12.md` › 9; ADR 0031; D3.

**Covers:** behaviours —; debt Q-18; criteria C10; depends on D3; marks [gate] (G1 is met: the note landed and D3 is ruled).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-18; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

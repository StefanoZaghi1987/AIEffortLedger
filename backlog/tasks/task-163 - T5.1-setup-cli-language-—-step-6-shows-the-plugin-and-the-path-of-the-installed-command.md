---
id: TASK-163
title: >-
  T5.1: setup, cli, language — step 6 shows the plugin and the path of the
  installed command
status: To Do
assignee: []
created_date: '2026-12-15 08:49'
updated_date: '2026-12-17 15:44'
labels: []
milestone: m-15
dependencies:
  - TASK-110
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/ingestion.md
  - docs/spec/architecture.md
  - >-
    docs/adr/0026-parts-of-later-phases-that-need-no-evidence-run-beside-phase-2.md
modified_files:
  - src/ai_effort_ledger/setup.py
  - src/ai_effort_ledger/cli/setup_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_setup.py
  - tests/test_language.py
  - tests/fixtures/expected/en/setup_first.txt
  - tests/fixtures/expected/it/setup_first.txt
  - tests/fixtures/expected/en/setup_second.txt
  - tests/fixtures/expected/it/setup_second.txt
ordinal: 16300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.1 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Setup (the paragraph that starts "From the release that ends Phase 2"), › JSON documents (`setup`); `ingestion.md` › Frequency (the hook and its option `ledger_command`); `architecture.md` › Release; ADR 0026.

**Covers:** behaviours A2b-44; debt —; criteria C7, P1-9; depends on T0.34; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-44; criteria C7, P1-9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

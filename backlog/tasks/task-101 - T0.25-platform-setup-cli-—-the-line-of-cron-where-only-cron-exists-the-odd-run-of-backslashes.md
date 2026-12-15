---
id: TASK-101
title: >-
  T0.25: platform, setup, cli — the line of cron where only cron exists; the odd
  run of backslashes
status: To Do
assignee: []
created_date: '2026-12-15 08:32'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/ingestion.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/platform/scheduler.py
  - src/ai_effort_ledger/platform/__init__.py
  - src/ai_effort_ledger/setup.py
  - src/ai_effort_ledger/cli/setup_actions.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/language.py
  - tests/test_platform.py
  - tests/test_setup.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/setup_first.json
  - tests/fixtures/expected/en/setup_second.json
  - tests/fixtures/expected/en/schedule-show_entry.json
  - tests/fixtures/expected/en/schedule-show_no_entry.json
  - tests/fixtures/expected/it/setup_first.json
  - tests/fixtures/expected/it/setup_second.json
  - tests/fixtures/expected/it/schedule-show_entry.json
  - tests/fixtures/expected/it/schedule-show_no_entry.json
ordinal: 10100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.25 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `ingestion.md` › Frequency (where only cron exists); `command-line.md` › Commands (`schedule`), › JSON documents (`schedule show`, `setup`), › Exit codes.

**Covers:** behaviours —; debt Q-01; criteria C10; depends on G0b; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.25 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-01; criteria C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

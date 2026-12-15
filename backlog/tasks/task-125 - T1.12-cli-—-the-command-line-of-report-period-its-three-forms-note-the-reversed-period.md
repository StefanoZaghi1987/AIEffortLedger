---
id: TASK-125
title: >-
  T1.12: cli — the command line of report period: its three forms, --note, the
  reversed period
status: To Do
assignee: []
created_date: '2026-12-15 08:39'
labels: []
milestone: m-11
dependencies:
  - TASK-113
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - tests/fixtures/expected/en/help_report-period.txt
  - tests/fixtures/expected/it/help_report-period.txt
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/test_language.py
ordinal: 12500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.12 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Commands (`report period`; the paragraph on a reversed period), › Form (a day; a month), › Exit codes (`missing_argument`, `conflicting_arguments`, `wrong_value`), › Frozen reports (`--freeze`, `--note`).

**Covers:** behaviours A2b-18; debt —; criteria C2; depends on T1.3; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.12 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-18; criteria C2
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

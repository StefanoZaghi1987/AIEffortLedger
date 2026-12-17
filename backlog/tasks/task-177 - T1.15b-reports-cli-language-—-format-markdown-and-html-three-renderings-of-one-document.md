---
id: TASK-177
title: >-
  T1.15b: reports, cli, language — --format markdown and html: three renderings
  of one document
status: To Do
assignee: []
created_date: '2026-12-17 15:36'
labels: []
milestone: m-11
dependencies:
  - TASK-128
  - TASK-176
  - TASK-130
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - GLOSSARY.md
  - docs/spec/architecture.md
modified_files:
  - src/ai_effort_ledger/reports/markdown.py
  - src/ai_effort_ledger/reports/html.py
  - tests/fixtures/expected/en/report-timesheet_measured_day.md
  - tests/fixtures/expected/it/report-timesheet_measured_day.md
  - tests/fixtures/expected/en/report-timesheet_measured_day.html
  - tests/fixtures/expected/it/report-timesheet_measured_day.html
  - tests/fixtures/expected/en/report-day_measured_day.md
  - tests/fixtures/expected/it/report-day_measured_day.md
  - tests/fixtures/expected/en/report-day_measured_day.html
  - tests/fixtures/expected/it/report-day_measured_day.html
  - tests/fixtures/expected/en/report-period_frozen_period.md
  - tests/fixtures/expected/it/report-period_frozen_period.md
  - tests/fixtures/expected/en/report-period_frozen_period.html
  - tests/fixtures/expected/it/report-period_frozen_period.html
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.md
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.md
  - tests/fixtures/expected/en/frozen-show_frozen_period_report.html
  - tests/fixtures/expected/it/frozen-show_frozen_period_report.html
  - src/ai_effort_ledger/reports/__init__.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - docs/spec/architecture.md
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_cli.py
  - tests/test_language.py
  - tests/fixtures/expected/en/help_report-timesheet.txt
  - tests/fixtures/expected/it/help_report-timesheet.txt
  - tests/fixtures/expected/en/help_report-day.txt
  - tests/fixtures/expected/it/help_report-day.txt
  - tests/fixtures/expected/en/help_report-period.txt
  - tests/fixtures/expected/it/help_report-period.txt
  - tests/fixtures/expected/en/help_frozen-show.txt
  - tests/fixtures/expected/it/help_frozen-show.txt
ordinal: 17700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.15b of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Form ("`report timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase 2)"; "`--format` with `--json` stops the command with arguments that do not go together, the exit code for wrong use"; "an output format (Phase 2) is `text`, `markdown`, or `html`"), › Output ("In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts of the document, and the command writes none of them on standard error"; "in `text` the warnings and the configuration errors go to standard error, as the first bullet says, and the notes stay in the text"), › Commands (the four rows with `--format`), › Exit codes (`conflicting_arguments`; `wrong_value`); `GLOSSARY.md` › Output format; `architecture.md` › Modules (the row `reports`).

**Covers:** behaviours —; debt —; criteria P1-9 (kept); depends on T1.15, T1.15a, T1.17, D40; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.15b of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

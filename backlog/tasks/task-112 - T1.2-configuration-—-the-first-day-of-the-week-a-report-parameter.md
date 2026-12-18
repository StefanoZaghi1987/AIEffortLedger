---
id: TASK-112
title: 'T1.2: configuration — the first day of the week, a report parameter'
status: Done
assignee: []
created_date: '2026-12-15 08:35'
updated_date: '2026-12-18 22:18'
labels: []
milestone: m-11
dependencies:
  - TASK-99
  - TASK-111
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/configuration/values.py
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/language.py
  - tests/test_configuration.py
  - tests/test_cli.py
  - tests/test_reports.py
  - tests/test_language.py
  - tests/fixtures/expected/en/config-show_annotations.json
  - tests/fixtures/expected/en/config-show_annotations.txt
  - tests/fixtures/expected/en/config-show_name_conflict.json
  - tests/fixtures/expected/en/config-show_name_conflict.txt
  - tests/fixtures/expected/en/help_timesheet-show.txt
  - tests/fixtures/expected/en/help_timesheet-confirm.txt
  - tests/fixtures/expected/en/help_sessions.txt
  - tests/fixtures/expected/en/help_report-timesheet.txt
  - tests/fixtures/expected/en/help_report-day.txt
  - tests/fixtures/expected/it/config-show_annotations.json
  - tests/fixtures/expected/it/config-show_annotations.txt
  - tests/fixtures/expected/it/config-show_name_conflict.json
  - tests/fixtures/expected/it/config-show_name_conflict.txt
  - tests/fixtures/expected/it/help_timesheet-show.txt
  - tests/fixtures/expected/it/help_timesheet-confirm.txt
  - tests/fixtures/expected/it/help_sessions.txt
  - tests/fixtures/expected/it/help_report-timesheet.txt
  - tests/fixtures/expected/it/help_report-day.txt
ordinal: 11200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.2 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (`[report]` table, `first_day_of_week`), › Order; `command-line.md` › Form (report parameters; the value of the first day of the week), › Frozen reports (`changed`); `metrics.md` › Reproducibility.

**Covers:** behaviours A2a-02, A2b-01, A2c-07; debt Q-44; criteria C9; depends on T0.23, T1.1, D18; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-02, A2b-01, A2c-07; debt Q-44; criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T1.2: ...' (squash of 1 commit(s)). Review: APPROVED round 1, 0 findings (Python 3.11 and 3.13 on the help files). After the merge: suite 1229 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

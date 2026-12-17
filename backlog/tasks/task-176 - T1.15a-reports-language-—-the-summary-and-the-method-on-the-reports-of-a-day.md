---
id: TASK-176
title: 'T1.15a: reports, language — the summary and the method on the reports of a day'
status: To Do
assignee: []
created_date: '2026-12-17 15:29'
labels: []
milestone: m-11
dependencies:
  - TASK-96
  - TASK-97
  - TASK-98
  - TASK-99
  - TASK-100
  - TASK-104
  - TASK-128
  - TASK-130
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
  - GLOSSARY.md
modified_files:
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/language.py
  - docs/spec/command-line.md
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_frozen_files.py
  - tests/test_language.py
  - tests/fixtures/text/day-en.txt
  - tests/fixtures/text/timesheet-en.txt
  - tests/fixtures/text/timesheet_day-en.txt
  - tests/fixtures/text/timesheet-it.txt
ordinal: 17600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.15a of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Output ("A report for a person (Phase 2), the output of `report timesheet`, `report day`, `report period`, `timesheet show`, and `frozen show`, has three parts, in this order"; "a figure that they name and the document does not hold is added to the document"), › Reports ("The summary of `report timesheet` (Phase 2) gives the period, the number of its measured days and of its declared days, and the human time of the period"; "The summary of `report day` (Phase 2) gives the day, its state, the total human time of the person, the measured human time with manual entries, the agent time of the day with its parallel ratio, and the blocked time"; "The summary of `timesheet show <day>` (Phase 2) gives the day, the state of the day, the total human time of the day, and the sum of the proposed values"), › Frozen reports ("The summary of `frozen show` (Phase 2) is that of the frozen report, beside its differences against a report of now"), › JSON documents (`report timesheet`, `report day`, `timesheet show`, `frozen show`); `metrics.md` › Declared values, › Uncertainty; `GLOSSARY.md` › Summary, › Method.

**Covers:** behaviours —; debt —; criteria P1-9 (kept); depends on T0.20, T0.21, T0.22, T0.23, T0.24, T0.28, T1.15, T1.17, D39; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.15a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

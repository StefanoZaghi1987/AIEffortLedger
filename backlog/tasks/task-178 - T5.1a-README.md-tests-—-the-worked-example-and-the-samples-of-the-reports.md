---
id: TASK-178
title: 'T5.1a: README.md, tests — the worked example and the samples of the reports'
status: To Do
assignee: []
created_date: '2026-12-17 15:40'
labels: []
milestone: m-15
dependencies:
  - TASK-128
  - TASK-176
  - TASK-177
  - TASK-130
  - TASK-152
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - GLOSSARY.md
  - CLAUDE.md
modified_files:
  - tests/samples.py
  - tests/test_samples.py
  - docs/samples/worked_example/timesheet-show.txt
  - docs/samples/worked_example/report-day.txt
  - docs/samples/worked_example/report-day.md
  - docs/samples/worked_example/report-day.html
  - docs/samples/worked_example/report-timesheet.txt
  - docs/samples/worked_example/report-timesheet.md
  - docs/samples/worked_example/report-timesheet.html
  - docs/samples/actual_cost/report-period.txt
  - docs/samples/actual_cost/report-period.md
  - docs/samples/actual_cost/report-period.html
  - docs/samples/frozen_period_report/frozen-show.txt
  - docs/samples/frozen_period_report/frozen-show.md
  - docs/samples/frozen_period_report/frozen-show.html
  - README.md
  - docs/spec/architecture.md
  - tests/support.py
  - tests/test_reports_output.py
ordinal: 17800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.1a of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Tests ("Report tests: the text and JSON output of the commands, in English and Italian, against expected files"; the privacy test), › Project structure; `command-line.md` › Output ("A report for a person (Phase 2), the output of `report timesheet`, `report day`, `report period`, `timesheet show`, and `frozen show`, has three parts, in this order"; "In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts of the document, and the command writes none of them on standard error"), › Form ("`report timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase 2)"); `GLOSSARY.md` › Summary, › Method, › Output format, › Fixture, › Report test; `CLAUDE.md` › Privacy.

**Covers:** behaviours —; debt —; criteria —; depends on T1.15, T1.15a, T1.15b, T1.17, T2.17; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.1a of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

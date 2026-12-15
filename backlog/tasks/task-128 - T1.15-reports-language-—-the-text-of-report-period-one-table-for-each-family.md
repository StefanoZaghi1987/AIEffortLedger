---
id: TASK-128
title: >-
  T1.15: reports, language — the text of report period: one table for each
  family
status: To Do
assignee: []
created_date: '2026-12-15 08:40'
labels: []
milestone: m-11
dependencies:
  - TASK-100
  - TASK-127
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - GLOSSARY.md
modified_files:
  - tests/fixtures/text/period-en.txt
  - tests/fixtures/text/period-it.txt
  - tests/fixtures/expected/en/report-period_frozen_period.txt
  - tests/fixtures/expected/en/report-period_manual_entries.txt
  - tests/fixtures/expected/it/report-period_frozen_period.txt
  - tests/fixtures/expected/it/report-period_manual_entries.txt
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/language.py
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/test_language.py
ordinal: 12800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.15 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (the paragraph on the text of `report period`), › Output (durations; costs; shares and the parallel ratio), › JSON documents (`report period`); `GLOSSARY.md` (the Italian terms of the titles).

**Covers:** behaviours A2b-07, A2b-24, A2b-45; debt —; criteria C2; depends on T0.24, T1.14; marks [gate] G3.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.15 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-07, A2b-24, A2b-45; criteria C2
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

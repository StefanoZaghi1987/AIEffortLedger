---
id: TASK-154
title: >-
  T2.19: reports, cli, language — report period --by-label; frozen show grouped
  by its label key
status: To Do
assignee: []
created_date: '2026-12-15 08:47'
labels: []
milestone: m-12
dependencies:
  - TASK-153
  - TASK-152
  - TASK-141
  - TASK-130
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/product.md
  - GLOSSARY.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - tests/fixtures/expected/en/report-period_by_label.txt
  - tests/fixtures/expected/en/report-period_by_label.json
  - tests/fixtures/expected/it/report-period_by_label.txt
  - tests/fixtures/expected/it/report-period_by_label.json
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/attribution/__init__.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/figures.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_attribution.py
  - tests/test_reports.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/support.py
  - tests/fixtures/expected/en/help_report-period.txt
  - tests/fixtures/expected/it/help_report-period.txt
ordinal: 15400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.19 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Attribution (Labels: the division of a report that groups by a label key; the rule of a declared day); `command-line.md` › Commands (`report period`, `--by-label`), › Reports (the tables with `--by-label`; `No text`), › Frozen reports (`frozen show` of a frozen `report period`), › JSON documents (`label_key`, `groups`; the locator `text`), › Exit codes; `product.md` › Phase 2, criterion 4; `GLOSSARY.md` › Group of no text; ADR 0034.

**Covers:** behaviours A2a-26, A2b-25; debt Q-46; criteria C4, C5; depends on T2.18, T2.17, T2.7a, T1.17; marks — (O-5: the duration of a manual entry without an interval goes in the group of its text).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.19 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-26, A2b-25; debt Q-46; criteria C4, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

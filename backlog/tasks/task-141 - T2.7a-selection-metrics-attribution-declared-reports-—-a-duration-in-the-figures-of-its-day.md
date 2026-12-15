---
id: TASK-141
title: >-
  T2.7a: selection, metrics, attribution, declared, reports — a duration in the
  figures of its day
status: To Do
assignee: []
created_date: '2026-12-15 08:43'
labels: []
milestone: m-12
dependencies:
  - TASK-137
  - TASK-138
  - TASK-139
  - TASK-140
  - TASK-119
  - TASK-126
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
  - GLOSSARY.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - src/ai_effort_ledger/selection.py
  - src/ai_effort_ledger/metrics/classes.py
  - src/ai_effort_ledger/metrics/__init__.py
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/declared.py
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/language.py
  - tests/test_selection.py
  - tests/test_metrics.py
  - tests/test_attribution.py
  - tests/test_declared.py
  - tests/test_reports.py
  - tests/test_language.py
  - tests/test_cli.py
ordinal: 14100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.7a of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** ADR 0034; `metrics.md` › Quantities (every quantity adds up over the parts: the duration takes its own attribution), › Human time (the paragraph of a manual entry without an interval; the total human time of a measured day), › Activity classes (the person, a project, a work item: the classes person only and supervised add up to less, by the durations), › Uncertainty (a duration adds at each idle gap); `command-line.md` › Reports (the classes of `report day` against `human_time`; the text of `report day` on a day that holds one; no new key in the JSON document), › Timesheet (the proposal); `architecture.md` › Modules (the row `metrics`), › Data flow (the manual entries without an interval by their `day`); `GLOSSARY.md` › Measured day.

**Covers:** behaviours —; debt —; criteria C5; depends on T2.4a, T2.5, T2.6, T2.7, T1.7, T1.13; marks — (O-5: the figures of a manual entry without an interval).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.7a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

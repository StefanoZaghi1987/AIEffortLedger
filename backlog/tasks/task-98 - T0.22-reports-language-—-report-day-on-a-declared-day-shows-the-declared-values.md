---
id: TASK-98
title: >-
  T0.22: reports, language — report day on a declared day shows the declared
  values
status: Done
assignee: []
created_date: '2026-12-15 08:30'
updated_date: '2026-12-16 09:45'
labels: []
milestone: m-10
dependencies:
  - TASK-97
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/reports/documents.py
  - src/ai_effort_ledger/reports/text.py
  - src/ai_effort_ledger/reports/frozen.py
  - tests/test_reports.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/report-day_annotations.json
  - tests/fixtures/expected/en/report-day_annotations.txt
  - tests/fixtures/expected/en/report-day_declared_day.json
  - tests/fixtures/expected/en/report-day_declared_day.txt
  - tests/fixtures/expected/en/report-day_frozen_day.json
  - tests/fixtures/expected/en/report-day_frozen_day.txt
  - tests/fixtures/expected/en/report-day_frozen_period.json
  - tests/fixtures/expected/en/report-day_frozen_period.txt
  - tests/fixtures/expected/en/report-day_manual_entries.json
  - tests/fixtures/expected/en/report-day_manual_entries.txt
  - tests/fixtures/expected/en/report-day_measured_day.json
  - tests/fixtures/expected/en/report-day_measured_day.txt
  - tests/fixtures/expected/en/report-day_parallel_agents.json
  - tests/fixtures/expected/en/report-day_parallel_agents.txt
  - tests/fixtures/expected/it/report-day_annotations.json
  - tests/fixtures/expected/it/report-day_annotations.txt
  - tests/fixtures/expected/it/report-day_declared_day.json
  - tests/fixtures/expected/it/report-day_declared_day.txt
  - tests/fixtures/expected/it/report-day_frozen_day.json
  - tests/fixtures/expected/it/report-day_frozen_day.txt
  - tests/fixtures/expected/it/report-day_frozen_period.json
  - tests/fixtures/expected/it/report-day_frozen_period.txt
  - tests/fixtures/expected/it/report-day_manual_entries.json
  - tests/fixtures/expected/it/report-day_manual_entries.txt
  - tests/fixtures/expected/it/report-day_measured_day.json
  - tests/fixtures/expected/it/report-day_measured_day.txt
  - tests/fixtures/expected/it/report-day_parallel_agents.json
  - tests/fixtures/expected/it/report-day_parallel_agents.txt
ordinal: 9800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.22 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Reports (`report day`), › JSON documents (`report day`).

**Covers:** behaviours —; debt Q-03; criteria C10, P1-9 (kept); depends on T0.21; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.22 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-03; criteria C10, P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.22: ...' (squash of 1 commit(s)). Review: APPROVED round 1, no finding; the FLAG of the writer is CONFIRMED outside the steps (the differences of frozen show never compare declared of the person, a project or a work item of report day; no task of the plan does it): flagged to the owner in command-line.md, not resolved. After the merge: suite 1061 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

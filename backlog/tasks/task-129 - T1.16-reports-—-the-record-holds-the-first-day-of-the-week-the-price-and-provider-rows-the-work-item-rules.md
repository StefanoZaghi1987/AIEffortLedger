---
id: TASK-129
title: >-
  T1.16: reports — the record holds the first day of the week, the price and
  provider rows, the work-item rules
status: To Do
assignee: []
created_date: '2026-12-15 08:40'
labels: []
milestone: m-11
dependencies:
  - TASK-116
  - TASK-127
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - src/ai_effort_ledger/reports/record.py
  - src/ai_effort_ledger/reports/frozen.py
  - src/ai_effort_ledger/cli/report_actions.py
  - tests/test_reports.py
  - tests/test_frozen_files.py
ordinal: 12900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.16 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Reproducibility; `architecture.md` › Report record; `command-line.md` › Frozen reports (`changed`; "`changed` compares only the members that both report records hold"), › JSON documents (`changed`); ADR 0033 (Consequences: a frozen report shows a rule that changed).

**Covers:** behaviours A2a-15; debt —; criteria —; depends on T1.4b, T1.14, D18, D31; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.16 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-15
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

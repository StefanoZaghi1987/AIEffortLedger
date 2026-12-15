---
id: TASK-113
title: 'T1.3: days — a week from the first day of the week, a month, the ISO 8601 week'
status: To Do
assignee: []
created_date: '2026-12-15 08:35'
labels: []
milestone: m-11
dependencies:
  - TASK-112
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/days.py
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/cli/arguments.py
  - tests/test_days.py
  - tests/test_configuration.py
  - tests/test_cli.py
ordinal: 11300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.3 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Form (a day; a month), › Commands (`report period`); `metrics.md` › Days and weeks.

**Covers:** behaviours A2a-01, A2b-02; debt —; criteria C2; depends on T1.2; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.3 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-01, A2b-02; criteria C2
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

---
id: TASK-114
title: 'T1.4: configuration — the readers of [[price]] and [[model_provider]]'
status: Done
assignee: []
created_date: '2026-12-15 08:36'
updated_date: '2026-12-22 20:44'
labels: []
milestone: m-11
dependencies:
  - TASK-84
  - TASK-111
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - GLOSSARY.md
modified_files:
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/__init__.py
  - tests/test_configuration.py
  - tests/test_events.py
  - tests/support.py
ordinal: 11400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.4 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (the two rows; the paragraph on dated values; the paragraph on `dated_fact_conflict`); `command-line.md` › Form (a decimal; a currency), › Exit codes; `GLOSSARY.md` › Provider identifier, Price table, Provider table, Row of the person.

**Covers:** behaviours A2a-11, A2a-12, A2a-13; debt —; criteria C6, C9; depends on T0.8, T1.1, D14, D15, D16; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-11, A2a-12, A2a-13; criteria C6, C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

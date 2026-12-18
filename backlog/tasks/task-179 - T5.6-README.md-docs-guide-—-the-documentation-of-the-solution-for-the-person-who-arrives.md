---
id: TASK-179
title: >-
  T5.6: README.md, docs/guide/ — the documentation of the solution for the
  person who arrives
status: To Do
assignee: []
created_date: '2026-12-18 08:01'
updated_date: '2026-12-18 17:59'
labels: []
milestone: m-15
dependencies:
  - TASK-167
  - TASK-178
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - GLOSSARY.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - CLAUDE.md
modified_files:
  - docs/guide/how-it-works.md
  - docs/guide/workflows.md
  - README.md
  - tests/samples.py
  - tests/test_samples.py
  - docs/spec/architecture.md
ordinal: 17900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.6 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `product.md` › Objective, › Persons, › Non-goals, › Phases, › Phase 2 (the idea, what the ledger gives, and what stays out of its figures); `GLOSSARY.md` (each term in its exact words; the words under _Avoid_); `architecture.md` › Project structure (its row `docs`); `command-line.md` › Commands, › Setup, › Timesheet, › Reports, › Frozen reports, › Output; `CLAUDE.md` › Language and terms, › Documents, › Privacy.

**Covers:** behaviours —; debt —; criteria —; depends on T5.1a, T5.5; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.6 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

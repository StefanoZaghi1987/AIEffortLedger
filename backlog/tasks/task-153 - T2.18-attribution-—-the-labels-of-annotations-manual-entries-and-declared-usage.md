---
id: TASK-153
title: >-
  T2.18: attribution — the labels of annotations, manual entries, and declared
  usage
status: To Do
assignee: []
created_date: '2026-12-15 08:46'
labels: []
milestone: m-12
dependencies:
  - TASK-135
  - TASK-143
  - TASK-141
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - GLOSSARY.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - src/ai_effort_ledger/attribution/annotations.py
  - src/ai_effort_ledger/attribution/split.py
  - src/ai_effort_ledger/attribution/__init__.py
  - tests/test_attribution.py
ordinal: 15300
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.18 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Attribution (the two paragraphs on Labels: a manual entry without an interval gives its labels to its duration); `command-line.md` › Reports (the tables with `--by-label`); `GLOSSARY.md` › Label, Label key, Group of no text; ADR 0034.

**Covers:** behaviours A2a-25, A2c-18 (the half `attribution`); debt —; criteria C4, C5; depends on T2.3, T2.8, T2.7a; marks — (O-5: the labels of a manual entry without an interval go to its duration).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.18 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-25, A2c-18 (the half `attribution`); criteria C4, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

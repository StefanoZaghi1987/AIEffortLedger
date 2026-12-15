---
id: TASK-158
title: >-
  T4.1: configuration — the reader of [[work_item_type]]; the first version that
  accepts each entry
status: To Do
assignee: []
created_date: '2026-12-15 08:48'
labels: []
milestone: m-14
dependencies:
  - TASK-111
  - TASK-115
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - GLOSSARY.md
  - >-
    docs/adr/0026-parts-of-later-phases-that-need-no-evidence-run-beside-phase-2.md
  - >-
    docs/adr/0030-a-version-leaves-out-a-configuration-entry-that-it-does-not-know.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/__init__.py
  - tests/test_configuration.py
ordinal: 15800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T4.1 of `docs/plans/phase-2-implementation.md` (Milestone 4); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Layers, › Format (the row `[[work_item_type]]`; "Keys and entries of a later phase are valid in every version ... except `[[work_item_type]]` and `[[work_item_rule]]`, which are valid from 0.1.2"; the first version of each entry); `GLOSSARY.md` › Work-item type; ADR 0026, ADR 0030, ADR 0033.

**Covers:** behaviours A2a-18; debt —; criteria C9; depends on T1.1, T1.4a (the entry `[[work_item_rule]]`), D27, D31; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T4.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-18; criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

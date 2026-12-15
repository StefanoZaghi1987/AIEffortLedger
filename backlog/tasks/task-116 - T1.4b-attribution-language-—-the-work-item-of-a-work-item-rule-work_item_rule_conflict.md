---
id: TASK-116
title: >-
  T1.4b: attribution, language — the work item of a work-item rule;
  work_item_rule_conflict
status: To Do
assignee: []
created_date: '2026-12-15 08:36'
labels: []
milestone: m-11
dependencies:
  - TASK-115
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
  - GLOSSARY.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
  - docs/adr/0009-project-is-an-attribution-dimension.md
modified_files:
  - src/ai_effort_ledger/attribution/rules.py
  - src/ai_effort_ledger/attribution/annotations.py
  - src/ai_effort_ledger/language.py
  - tests/test_attribution.py
  - tests/test_language.py
  - tests/test_cli.py
ordinal: 11600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.4b of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Matching (the paragraph of the work-item rule; "Rule X is more specific than rule Y"); `metrics.md` › Attribution, › Calendar time; `command-line.md` › JSON documents (the row `work_item_rule_conflict`), › Timesheet; `architecture.md` › Modules (`attribution`); `GLOSSARY.md` › Work-item rule; ADR 0033, ADR 0009.

**Covers:** behaviours —; debt —; criteria C5, C6; depends on T1.4a, D31, D34; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.4b of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C5, C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

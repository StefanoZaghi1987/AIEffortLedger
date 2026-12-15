---
id: TASK-115
title: >-
  T1.4a: configuration, cli — the reader of [[work_item_rule]] and config add
  work-item-rule
status: To Do
assignee: []
created_date: '2026-12-15 08:36'
labels: []
milestone: m-11
dependencies:
  - TASK-83
  - TASK-84
  - TASK-103
  - TASK-111
  - TASK-114
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - GLOSSARY.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - tests/fixtures/expected/en/config-add_work_item_rule.txt
  - tests/fixtures/expected/en/config-add_work_item_rule.json
  - tests/fixtures/expected/it/config-add_work_item_rule.txt
  - tests/fixtures/expected/it/config-add_work_item_rule.json
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/writes.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/cli/store_actions.py
  - tests/test_configuration.py
  - tests/test_cli.py
  - tests/test_reports_output.py
ordinal: 11500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.4a of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Layers (the row of the person configuration), › Format (the row `[[work_item_rule]]`; the first version of each entry), › Matching (a folder, a range of dates), › Writes; `command-line.md` › Configuration entries (`work-item-rule`), › Commands (`config show`), › JSON documents (`config show`, `config add`); `GLOSSARY.md` › Work-item rule; ADR 0033.

**Covers:** behaviours —; debt —; criteria C9, C10; depends on T0.7, T0.8, T0.27, T1.1, T1.4, D31; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.4a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C9, C10
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

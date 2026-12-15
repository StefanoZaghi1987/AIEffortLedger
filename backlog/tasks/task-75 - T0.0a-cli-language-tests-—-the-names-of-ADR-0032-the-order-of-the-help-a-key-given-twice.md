---
id: TASK-75
title: >-
  T0.0a: cli, language, tests — the names of ADR 0032, the order of the help, a
  key given twice
status: Done
assignee: []
created_date: '2026-12-15 08:19'
updated_date: '2026-12-15 11:56'
labels: []
milestone: m-10
dependencies: []
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/adr/0032-the-commands-of-the-declared-events-are-one-group.md
modified_files:
  - tests/fixtures/expected/en/declared-add-annotation_measured_day.txt
  - tests/fixtures/expected/en/declared-add-annotation_measured_day.json
  - tests/fixtures/expected/en/declared-add-manual-entry_measured_day.txt
  - tests/fixtures/expected/en/declared-add-manual-entry_measured_day.json
  - tests/fixtures/expected/en/declared-list_annotations.txt
  - tests/fixtures/expected/en/declared-list_annotations.json
  - tests/fixtures/expected/en/declared-list_declared_day.txt
  - tests/fixtures/expected/en/declared-list_declared_day.json
  - tests/fixtures/expected/en/declared-retract_annotations.txt
  - tests/fixtures/expected/en/declared-retract_annotations.json
  - tests/fixtures/expected/en/timesheet-show_annotations.txt
  - tests/fixtures/expected/en/timesheet-show_annotations.json
  - tests/fixtures/expected/en/timesheet-show_declared_day.txt
  - tests/fixtures/expected/en/timesheet-show_declared_day.json
  - tests/fixtures/expected/en/timesheet-show_measured_day.txt
  - tests/fixtures/expected/en/timesheet-show_measured_day.json
  - tests/fixtures/expected/en/timesheet-show_parallel_agents.txt
  - tests/fixtures/expected/en/timesheet-show_parallel_agents.json
  - tests/fixtures/expected/en/help_declared-add-annotation.txt
  - tests/fixtures/expected/en/help_declared-add-manual-entry.txt
  - tests/fixtures/expected/en/help_declared-list.txt
  - tests/fixtures/expected/en/help_declared-retract.txt
  - tests/fixtures/expected/en/help_timesheet-show.txt
  - tests/fixtures/expected/it/declared-add-annotation_measured_day.txt
  - tests/fixtures/expected/it/declared-add-annotation_measured_day.json
  - tests/fixtures/expected/it/declared-add-manual-entry_measured_day.txt
  - tests/fixtures/expected/it/declared-add-manual-entry_measured_day.json
  - tests/fixtures/expected/it/declared-list_annotations.txt
  - tests/fixtures/expected/it/declared-list_annotations.json
  - tests/fixtures/expected/it/declared-list_declared_day.txt
  - tests/fixtures/expected/it/declared-list_declared_day.json
  - tests/fixtures/expected/it/declared-retract_annotations.txt
  - tests/fixtures/expected/it/declared-retract_annotations.json
  - tests/fixtures/expected/it/timesheet-show_annotations.txt
  - tests/fixtures/expected/it/timesheet-show_annotations.json
  - tests/fixtures/expected/it/timesheet-show_declared_day.txt
  - tests/fixtures/expected/it/timesheet-show_declared_day.json
  - tests/fixtures/expected/it/timesheet-show_measured_day.txt
  - tests/fixtures/expected/it/timesheet-show_measured_day.json
  - tests/fixtures/expected/it/timesheet-show_parallel_agents.txt
  - tests/fixtures/expected/it/timesheet-show_parallel_agents.json
  - tests/fixtures/expected/it/help_declared-add-annotation.txt
  - tests/fixtures/expected/it/help_declared-add-manual-entry.txt
  - tests/fixtures/expected/it/help_declared-list.txt
  - tests/fixtures/expected/it/help_declared-retract.txt
  - tests/fixtures/expected/it/help_timesheet-show.txt
  - tests/fixtures/expected/en/help_declared-add.txt
  - tests/fixtures/expected/it/help_declared-add.txt
  - tests/fixtures/expected/en/help_timesheet-confirm.txt
  - tests/fixtures/expected/it/help_timesheet-confirm.txt
  - tests/fixtures/expected/en/help_timesheet-retract.txt
  - tests/fixtures/expected/it/help_timesheet-retract.txt
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/cli/report_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_reports_output.py
  - tests/support.py
  - tests/test_store_machines.py
  - tests/benchmark.py
  - README.md
  - tests/fixtures/expected/en/help_main.txt
  - tests/fixtures/expected/it/help_main.txt
  - tests/fixtures/expected/en/annotate_measured_day.txt
  - tests/fixtures/expected/en/annotate_measured_day.json
  - tests/fixtures/expected/en/entry-add_measured_day.txt
  - tests/fixtures/expected/en/entry-add_measured_day.json
  - tests/fixtures/expected/en/entries_annotations.txt
  - tests/fixtures/expected/en/entries_annotations.json
  - tests/fixtures/expected/en/entries_declared_day.txt
  - tests/fixtures/expected/en/entries_declared_day.json
  - tests/fixtures/expected/en/retract_annotations.txt
  - tests/fixtures/expected/en/retract_annotations.json
  - tests/fixtures/expected/en/timesheet_annotations.txt
  - tests/fixtures/expected/en/timesheet_annotations.json
  - tests/fixtures/expected/en/timesheet_declared_day.txt
  - tests/fixtures/expected/en/timesheet_declared_day.json
  - tests/fixtures/expected/en/timesheet_measured_day.txt
  - tests/fixtures/expected/en/timesheet_measured_day.json
  - tests/fixtures/expected/en/timesheet_parallel_agents.txt
  - tests/fixtures/expected/en/timesheet_parallel_agents.json
  - tests/fixtures/expected/en/help_annotate.txt
  - tests/fixtures/expected/en/help_entry-add.txt
  - tests/fixtures/expected/en/help_entries.txt
  - tests/fixtures/expected/en/help_retract.txt
  - tests/fixtures/expected/en/help_timesheet.txt
  - tests/fixtures/expected/it/annotate_measured_day.txt
  - tests/fixtures/expected/it/annotate_measured_day.json
  - tests/fixtures/expected/it/entry-add_measured_day.txt
  - tests/fixtures/expected/it/entry-add_measured_day.json
  - tests/fixtures/expected/it/entries_annotations.txt
  - tests/fixtures/expected/it/entries_annotations.json
  - tests/fixtures/expected/it/entries_declared_day.txt
  - tests/fixtures/expected/it/entries_declared_day.json
  - tests/fixtures/expected/it/retract_annotations.txt
  - tests/fixtures/expected/it/retract_annotations.json
  - tests/fixtures/expected/it/timesheet_annotations.txt
  - tests/fixtures/expected/it/timesheet_annotations.json
  - tests/fixtures/expected/it/timesheet_declared_day.txt
  - tests/fixtures/expected/it/timesheet_declared_day.json
  - tests/fixtures/expected/it/timesheet_measured_day.txt
  - tests/fixtures/expected/it/timesheet_measured_day.json
  - tests/fixtures/expected/it/timesheet_parallel_agents.txt
  - tests/fixtures/expected/it/timesheet_parallel_agents.json
  - tests/fixtures/expected/it/help_annotate.txt
  - tests/fixtures/expected/it/help_entry-add.txt
  - tests/fixtures/expected/it/help_entries.txt
  - tests/fixtures/expected/it/help_retract.txt
  - tests/fixtures/expected/it/help_timesheet.txt
ordinal: 7500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.0a of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** ADR 0032; `command-line.md` › Commands (the rows and their order, the paragraph of the help), › Form (the bullet of a key given twice: its `--set` part; the other options come with their Phase 2 tasks), › JSON documents (`command`, the rows of the declared commands, `timesheet show`, `declared list`).

**Covers:** behaviours —; debt —; criteria C10, P1-9 (kept); depends on G0b, D28, D29, D30; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.0a of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: criteria C10, P1-9 (kept)
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Landed on feat-phase-2-implementation by the commit 'Task T0.0a: ...' (squash of 3 commit(s)). Review: APPROVED round 1; concern (stale 0.1.1 names in docstrings) and three notes fixed (positive --set test, 17 test names, a docstring); probes 3.11 and 3.14b3 clean. After the merge: suite 1024 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

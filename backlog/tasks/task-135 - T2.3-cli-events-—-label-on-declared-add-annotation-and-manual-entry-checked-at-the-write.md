---
id: TASK-135
title: >-
  T2.3: cli, events — --label on declared add annotation and manual-entry,
  checked at the write
status: To Do
assignee: []
created_date: '2026-12-15 08:42'
labels: []
milestone: m-12
dependencies:
  - TASK-134
  - TASK-75
  - TASK-78
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - docs/spec/metrics.md
modified_files:
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/entry_actions.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/fixtures/expected/en/help_declared-add-annotation.txt
  - tests/fixtures/expected/en/help_declared-add-manual-entry.txt
  - tests/fixtures/expected/it/help_declared-add-annotation.txt
  - tests/fixtures/expected/it/help_declared-add-manual-entry.txt
ordinal: 13500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.3 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Form (a label; the split of `<left>=<right>` at its first `=`; a key given twice), › Commands (`declared add annotation`, `declared add manual-entry`), › Exit codes; `event-schema.md` › Fields (`labels`), › Encoding (`labels` does not raise the version); `metrics.md` › Attribution (Labels: checked when a person writes the label).

**Covers:** behaviours A2a-24 (the half of the write), A2b-04, A2b-12, A2b-13, A2b-48; debt Q-45; criteria C4; depends on T2.2, T0.0a, T0.2; D30 (a key given twice; closes R3-F09); marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.3 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-24 (the half of the write), A2b-04, A2b-12, A2b-13, A2b-48; debt Q-45; criteria C4
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

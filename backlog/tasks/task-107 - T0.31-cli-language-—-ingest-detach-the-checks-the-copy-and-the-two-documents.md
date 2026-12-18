---
id: TASK-107
title: >-
  T0.31: cli, language — ingest --detach: the checks, the copy, and the two
  documents
status: Done
assignee: []
created_date: '2026-12-15 08:34'
updated_date: '2026-12-18 12:33'
labels: []
milestone: m-10
dependencies:
  - TASK-102
  - TASK-106
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/ingestion.md
  - docs/spec/architecture.md
modified_files:
  - tests/fixtures/expected/en/ingest-detach_started.txt
  - tests/fixtures/expected/en/ingest-detach_started.json
  - tests/fixtures/expected/it/ingest-detach_started.txt
  - tests/fixtures/expected/it/ingest-detach_started.json
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - src/ai_effort_ledger/cli/arguments.py
  - src/ai_effort_ledger/cli/store_actions.py
  - src/ai_effort_ledger/cli/__init__.py
  - src/ai_effort_ledger/configuration/values.py
  - src/ai_effort_ledger/language.py
  - tests/test_cli.py
  - tests/test_language.py
  - tests/test_reports_output.py
  - tests/fixtures/expected/en/help_ingest.txt
  - tests/fixtures/expected/it/help_ingest.txt
ordinal: 10700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T0.31 of `docs/plans/phase-2-implementation.md` (Milestone 0); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › Commands (`ingest` with `--detach`), › Exit codes (`detach_failed`, `installed_command_not_found`), › JSON documents (`ingest`); `ingestion.md` › Frequency; `architecture.md` › Runtime, › Files of a machine; behaviours A2b-10, A2b-11, A2c-32, A2c-35; D5, D33.

**Covers:** behaviours A2b-10, A2b-11, A2c-32, A2c-35; debt Q-55, Q-16; criteria C7; depends on T0.26, T0.30, D5, D33; marks — (P2-30: the text of `setup_required`).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T0.31 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-10, A2b-11, A2c-32, A2c-35; debt Q-55, Q-16; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
FLAG raised 2026-12-16 16:02 by the controller: the Detached copy has a console on Windows when it is started by the installed command (command-line.md > To be confirmed, the last item; escalations.md line 1323; the flag commit 2033fb1). The task is whole in its worktree (wt/T0.31 = 9856afb: suite 1115 OK, style exit 0, by its writer) and waits for the ruling of the owner, then its review.

Landed on feat-phase-2-implementation by the commit 'Task T0.31: ...' (squash of 6 commit(s)). Review: APPROVED round 2, 0 findings: the whole final diff; the suite in WSL too. After the merge: suite 1124 tests OK; style exit 0.

Landed on feat-phase-2-implementation by the commit 'Task T0.31: ...' (squash of 1 commit(s)). Review: fix round F1+F5+ResourceWarning APPROVED round 1, 0 findings; 1192 OK Windows and WSL, style 0. After the merge: suite 1193 tests OK; style exit 0.
<!-- SECTION:NOTES:END -->

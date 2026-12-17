---
id: TASK-165
title: >-
  T5.3: tests — report tests of every command and option of Phase 2; the privacy
  test over schema version 3
status: To Do
assignee: []
created_date: '2026-12-15 08:49'
updated_date: '2026-12-17 15:46'
labels: []
milestone: m-15
dependencies:
  - TASK-164
  - TASK-157
  - TASK-137
  - TASK-141
  - TASK-177
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - docs/spec/event-schema.md
  - docs/spec/product.md
  - GLOSSARY.md
  - docs/adr/0003-private-store-outside-project-repositories.md
  - docs/adr/0012-tool-calls-keep-name-category-and-size-counters.md
  - docs/adr/0023-event-keys-come-from-source-facts-and-the-schema-only-grows.md
  - docs/adr/0034-a-manual-entry-can-be-a-duration-of-a-day.md
modified_files:
  - tests/fixtures/expected/en/<command>_<store>.txt
  - tests/fixtures/expected/en/<command>_<store>.json
  - tests/fixtures/expected/it/<command>_<store>.txt
  - tests/fixtures/expected/it/<command>_<store>.json
  - tests/fixtures/expected/en/help_<command>.txt
  - tests/fixtures/expected/it/help_<command>.txt
  - tests/test_reports_output.py
  - tests/test_privacy.py
  - tests/support.py
ordinal: 16500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.3 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Tests (report tests: "the text and JSON output of the commands, in English and Italian, against expected files"; privacy test); `command-line.md` › Commands, › Configuration entries, › Form ("`report timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase 2)"), › Output ("In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts of the document"), › Reports, › Frozen reports, › JSON documents, › Exit codes; `event-schema.md` › Fields, › Encoding; `product.md` › Phase 1 (criterion 9), › Phase 2 (criteria 2, 4, 5); `GLOSSARY.md` › Output format, › Report test; ADR 0003, ADR 0012, ADR 0023, ADR 0034.

**Covers:** behaviours —; debt Q-56; criteria C2, C4, C5, C9, P1-9; depends on T5.2, T3.2, T2.4a, T2.7a, T1.15b, D28, D30, D31; marks —. O-5: the rows of `declared add manual-entry --day --duration`, its stops, and `report day` on a day that holds the entry.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.3 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: debt Q-56; criteria C2, C4, C5, C9, P1-9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

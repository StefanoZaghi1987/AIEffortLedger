---
id: TASK-164
title: >-
  T5.2: tests — a fixture store gives each code of Phase 2, in its list and with
  its exit code
status: To Do
assignee: []
created_date: '2026-12-15 08:49'
updated_date: '2026-12-17 15:44'
labels: []
milestone: m-15
dependencies:
  - TASK-163
  - TASK-111
  - TASK-116
  - TASK-121
  - TASK-123
  - TASK-127
  - TASK-147
  - TASK-151
  - TASK-152
  - TASK-159
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - docs/spec/product.md
  - docs/spec/architecture.md
  - docs/adr/0033-a-work-item-rule-gives-the-branch-as-the-work-item.md
modified_files:
  - tests/test_codes.py
  - tests/support.py
  - tests/test_reports_output.py
ordinal: 16400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.2 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `command-line.md` › JSON documents (the table of Phase 2 and the paragraph after it), › Exit codes; `configuration.md` › Matching (the work-item rule); `product.md` › Phase 2 (criterion 6); `architecture.md` › Tests (report tests, fixture stores); ADR 0033.

**Covers:** behaviours A2b-09; debt —; criteria C6; depends on T5.1, T1.1, T1.4b, T1.8, T1.10, T1.14, T2.12, T2.16, T2.17, T4.2, D31; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.2 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2b-09; criteria C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

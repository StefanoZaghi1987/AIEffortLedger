---
id: TASK-145
title: >-
  T2.10: configuration, reports — the reader of [[cost_source]]; the cost
  sources in the report record
status: To Do
assignee: []
created_date: '2026-12-15 08:44'
labels: []
milestone: m-12
dependencies:
  - TASK-111
  - TASK-129
  - TASK-134
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/configuration.md
  - docs/spec/command-line.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - >-
    docs/adr/0027-an-agent-output-is-paid-by-the-cost-source-that-the-person-dates-for-its-provider.md
  - >-
    docs/adr/0030-a-version-leaves-out-a-configuration-entry-that-it-does-not-know.md
modified_files:
  - src/ai_effort_ledger/configuration/person.py
  - src/ai_effort_ledger/configuration/forms.py
  - src/ai_effort_ledger/configuration/__init__.py
  - src/ai_effort_ledger/reports/record.py
  - src/ai_effort_ledger/reports/frozen.py
  - tests/test_configuration.py
  - tests/test_reports.py
ordinal: 14500
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.10 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `configuration.md` › Format (the row `[[cost_source]]`, the last paragraphs: the unique name, the values the reader cannot accept), › To be confirmed (the keys of type `imported`); `command-line.md` › JSON documents (`configuration_entry_unknown`); `architecture.md` › Report record; `metrics.md` › Reproducibility; ADR 0027, ADR 0030.

**Covers:** behaviours A2a-28, A2c-09; debt Q-51; criteria C9; depends on T1.1, T1.16, T2.2; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.10 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-28, A2c-09; debt Q-51; criteria C9
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

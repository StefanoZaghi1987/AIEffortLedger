---
id: TASK-147
title: >-
  T2.12: cost, language — the cost source that pays each output; the actual cost
  of metered and imported
status: To Do
assignee: []
created_date: '2026-12-15 08:45'
labels: []
milestone: m-12
dependencies:
  - TASK-144
  - TASK-145
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
  - docs/spec/configuration.md
  - >-
    docs/adr/0027-an-agent-output-is-paid-by-the-cost-source-that-the-person-dates-for-its-provider.md
  - docs/adr/0013-subscription-divides-over-known-usage.md
modified_files:
  - src/ai_effort_ledger/cost/sources.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/language.py
  - tests/test_cost.py
  - tests/test_language.py
ordinal: 14700
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.12 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the paragraph on the cost source that pays each agent output; the figure of a cost); `command-line.md` › JSON documents (`cost_source_conflict`, `output_without_cost_source`, `imported_cost_unknown`), › Exit codes; `configuration.md` › Format (`[[cost_source]]`); ADR 0027, ADR 0013.

**Covers:** behaviours A2a-30, A2a-31, A2b-36, A2b-39, A2b-42, A2c-16; debt —; criteria C5, C6; depends on T2.9, T2.10; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.12 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-30, A2a-31, A2b-36, A2b-39, A2b-42, A2c-16; criteria C5, C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

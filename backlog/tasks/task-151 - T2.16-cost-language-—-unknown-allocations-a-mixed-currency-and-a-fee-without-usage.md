---
id: TASK-151
title: >-
  T2.16: cost, language — unknown allocations, a mixed currency, and a fee
  without usage
status: To Do
assignee: []
created_date: '2026-12-15 08:46'
labels: []
milestone: m-12
dependencies:
  - TASK-150
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/command-line.md
modified_files:
  - src/ai_effort_ledger/cost/billing.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/language.py
  - tests/test_cost.py
  - tests/test_language.py
ordinal: 15100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T2.16 of `docs/plans/phase-2-implementation.md` (Milestone 2); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the paragraph "The allocated cost of usage without a price is unknown", from its sentence "A billing period with no usage ... gives its whole fee to the unattributed bucket" on); `metrics.md` › Declared values (the largest-remainder method, ties to the earlier day); `command-line.md` › JSON documents (`billing_period_mixed_currency`), › Exit codes (the warning keeps the exit code 0).

**Covers:** behaviours A2a-34, A2a-35, A2b-41; debt —; criteria C3, C5, C6; depends on T2.15; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T2.16 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-34, A2a-35, A2b-41; criteria C3, C5, C6
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

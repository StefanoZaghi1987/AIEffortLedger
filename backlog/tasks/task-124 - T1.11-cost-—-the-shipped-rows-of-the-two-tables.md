---
id: TASK-124
title: 'T1.11: cost — the shipped rows of the two tables'
status: To Do
assignee: []
created_date: '2026-12-15 08:38'
labels: []
milestone: m-11
dependencies:
  - TASK-122
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/architecture.md
  - GLOSSARY.md
  - docs/research/model-cost-2026-11.md
modified_files:
  - src/ai_effort_ledger/cost/shipped.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/cost/tables.py
  - src/ai_effort_ledger/cost/list_price.py
  - tests/test_cost.py
  - tests/test_privacy.py
ordinal: 12400
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.11 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (a shipped row); `architecture.md` › Tests (a test gives invented shipped rows), › Release (step 2); `GLOSSARY.md` › Shipped row, Provider identifier; `model-cost-2026-11.md` › 2, › 3.

**Covers:** behaviours A2a-10, A2c-10; debt —; criteria C5; depends on T1.9; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.11 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-10, A2c-10; criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

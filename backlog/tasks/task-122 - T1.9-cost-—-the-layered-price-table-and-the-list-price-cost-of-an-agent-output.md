---
id: TASK-122
title: >-
  T1.9: cost — the layered price table and the list-price cost of an agent
  output
status: Done
assignee: []
created_date: '2026-12-15 08:38'
updated_date: '2026-12-22 20:57'
labels: []
milestone: m-11
dependencies:
  - TASK-121
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/metrics.md
  - docs/spec/configuration.md
  - GLOSSARY.md
  - docs/research/cost-precision-2026-11.md
  - >-
    docs/adr/0028-a-value-of-a-price-factor-multiplies-the-token-prices-of-its-row.md
modified_files:
  - src/ai_effort_ledger/cost/list_price.py
  - src/ai_effort_ledger/cost/__init__.py
  - src/ai_effort_ledger/language.py
  - tests/test_cost.py
  - tests/test_language.py
ordinal: 12200
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T1.9 of `docs/plans/phase-2-implementation.md` (Milestone 1); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `metrics.md` › Cost (the price table; the list-price cost; the threshold of input length); `configuration.md` › Format (the row `[[price]]`; the layers of the price table); `GLOSSARY.md` › Price table, Price multiplier, Input length; ADR 0028; `cost-precision-2026-11.md` › The JSON document.

**Covers:** behaviours A2a-06, A2a-07, A2a-08, A2c-08; debt Q-50, Q-52; criteria C5; depends on T1.8; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T1.9 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2a-06, A2a-07, A2a-08, A2c-08; debt Q-50, Q-52; criteria C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

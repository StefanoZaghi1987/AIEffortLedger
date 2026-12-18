---
id: TASK-168
title: >-
  T6.1: Release steps 1–2 — the tests, the note of the benchmark, the shipped
  rows of the release
status: To Do
assignee: []
created_date: '2026-12-15 08:50'
updated_date: '2026-12-18 17:59'
labels: []
milestone: m-16
dependencies:
  - TASK-167
  - TASK-179
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/metrics.md
  - docs/spec/product.md
  - docs/adr/0007-list-price-cost-and-typed-cost-sources.md
  - >-
    docs/adr/0028-a-value-of-a-price-factor-multiplies-the-token-prices-of-its-row.md
modified_files:
  - docs/research/benchmark-v0.1.2-<YYYY-MM>.md
  - docs/research/shipped-rows-v0.1.2-<YYYY-MM>.md
  - src/ai_effort_ledger/cost/shipped.py
  - tests/test_cost.py
ordinal: 16800
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T6.1 of `docs/plans/phase-2-implementation.md` (Milestone 6); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Release (steps 1–2), › Tests (the benchmark); `metrics.md` › Cost (the shipped rows and their date); `product.md` › Phase 2 (criteria 1, 5); ADR 0007, ADR 0028.

**Covers:** behaviours A2c-12; debt —; criteria C1, C5; depends on T5.5, T5.6, D22; marks [gate] (G8 at Step 0, G6).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T6.1 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-12; criteria C1, C5
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #4 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

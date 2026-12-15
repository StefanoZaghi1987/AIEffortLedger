---
id: TASK-171
title: 'T6.4: Release step 6 — the pin of the plugin moves to the tag'
status: To Do
assignee: []
created_date: '2026-12-15 08:51'
labels: []
milestone: m-16
dependencies:
  - TASK-170
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
  - docs/spec/ingestion.md
modified_files:
  - .claude-plugin/marketplace.json
ordinal: 17100
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T6.4 of `docs/plans/phase-2-implementation.md` (Milestone 6); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Release (step 6), › Project structure; `ingestion.md` (its body: what T0.34 Step 6 wrote there after G2, as the owner ruled, in place of the open item of the plugin — the `git-subdir` source pinned with `ref` and `sha`).

**Covers:** behaviours A2c-37; debt —; criteria C7; depends on T6.3, D7; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T6.4 of the plan is done as written
- [ ] #2 The items of its Covers line hold, each proved by the tests or the checks that the task names: behaviours A2c-37; criteria C7
- [ ] #3 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
<!-- AC:END -->

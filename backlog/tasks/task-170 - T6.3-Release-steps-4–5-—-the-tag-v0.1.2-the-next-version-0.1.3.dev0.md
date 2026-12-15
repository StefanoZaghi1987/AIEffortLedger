---
id: TASK-170
title: 'T6.3: Release steps 4–5 — the tag v0.1.2, the next version 0.1.3.dev0'
status: To Do
assignee: []
created_date: '2026-12-15 08:51'
labels: []
milestone: m-16
dependencies:
  - TASK-169
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/architecture.md
modified_files:
  - pyproject.toml
  - plugin/.claude-plugin/plugin.json
ordinal: 17000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T6.3 of `docs/plans/phase-2-implementation.md` (Milestone 6); the title of this task is the heading of the task in the plan without its code marks. The plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

**Spec:** `architecture.md` › Release (steps 4–5), › Runtime (versions); `pyproject.toml`.

**Covers:** behaviours —; debt —; criteria —; depends on T6.2; marks [gate] (G8).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T6.3 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #3 The task stopped at each step marked `[gate]` until the owner answered its gate
<!-- AC:END -->

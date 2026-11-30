---
id: TASK-66
title: 'Task 66: First release 0.1.0 (gate G5)'
status: Done
assignee: []
created_date: '2026-11-22 11:40'
updated_date: '2026-11-30 09:32'
labels: []
milestone: m-9
dependencies: []
documentation:
  - docs/plans/phase-1-implementation.md
  - docs/spec/architecture.md
  - docs/spec/product.md
priority: high
ordinal: 6600
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task 66 of docs/plans/phase-1-implementation.md exactly as written: the first release 0.1.0, on master after the merge. Gate G5 needs the owner's laptop run.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Gate G5: the benchmark note on a laptop is written before the release steps
- [x] #2 The release steps of architecture.md run in order on master; the tag points at a commit of master
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Released 0.1.0 on 2026-11-30. The gate G5 benchmark note was already on master (docs/research/benchmark-g5-2026-11.md; every time within acceptance criterion 10). Step 1 found two release blockers. (1) The CI was red on macOS: two TestUtf8Outputs probes started a child process without HOME, so the child read the runner's real machine folder. Fixed in 6ec2b0c (test-only); all six CI cells green. (2) A test assumed the installed version carried a development mark, so it failed at every release commit. Fixed in 24c7322 with a new pin on the package-default version; the suite passed at 0.1.0.dev0, 0.1.0 and 0.1.1.dev0; all six CI cells green. Then: the release commit 231dcaf (version 0.1.0, plan status completed; 985 OK, style 0); the tag v0.1.0 on that master commit; master and the tag pushed. The next version 0.1.1.dev0 is a38f9aa, local. A fresh install from the README line at v0.1.0 in a temporary venv: `ai-effort-ledger version` printed Ledger 0.1.0, tzdata 2026.6.
<!-- SECTION:FINAL_SUMMARY:END -->

---
id: TASK-179
title: >-
  T5.6: README.md, docs/guide/ — the documentation of the solution for the
  person who arrives
status: To Do
assignee: []
created_date: '2026-12-18 08:01'
labels: []
milestone: m-15
dependencies:
  - TASK-167
  - TASK-178
documentation:
  - docs/plans/phase-2-implementation.md
  - docs/spec/product.md
  - GLOSSARY.md
  - docs/spec/architecture.md
  - docs/spec/command-line.md
  - CLAUDE.md
modified_files:
  - README.md
  - docs/guide/how-it-works.md
  - docs/guide/workflows.md
  - docs/spec/architecture.md
  - tests/samples.py
  - tests/test_samples.py
ordinal: 17900
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Execute Task T5.6 of `docs/plans/phase-2-implementation.md` (Milestone 5); the title of this task is the heading of the task in the plan without its code marks. Batch 2 of the plan writes the task; from then on the plan holds the steps, the tests, the interfaces and the files of the task, and wins over this text; `## Global Constraints` and `## Execution` of the plan hold.

Until the plan holds the task, this card carries the ruled scope of the task. (1) `README.md` is the page of arrival: what the solution is, the idea it was born from, what it gives, how it works in a few sentences and one diagram, the quick start, the workflows, what is not measured, the documents for going deeper, the status. (2) `docs/guide/how-it-works.md`: the idea; the words of `GLOSSARY.md`, each in one plain sentence; the path of a piece of work from the native log to the report. (3) `docs/guide/workflows.md`: one section by workflow, each with its diagram, its exact commands and a sample of its output. (4) Every output shown is a file of `docs/samples/` that a test keeps equal to the output of the command. (5) The diagrams are Mermaid inside the Markdown. (6) English at the level B2: short sentences, each technical term in the words of the glossary and explained once; three fresh readers answer questions on the texts before the landing. (7) The metadata of the repository (description, topics, badge, license, image of presentation) is prepared in a panel for the owner: nothing of the public page changes without his word. Privacy holds in every document: examples from invented fixtures only.

**Spec:** `product.md` (the idea, the purpose, what the solution gives); `GLOSSARY.md`; `architecture.md` › Project structure (the rows of `docs`); `command-line.md` (the commands of the workflows); `CLAUDE.md` › Privacy and › Language.

**Covers:** behaviours —; debt —; criteria —; depends on T5.1a, T5.5; marks —.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each step of Task T5.6 of the plan is done as written
- [ ] #2 The full suite and `python -I tests/style.py` pass, and the reviewer compared the task with the sections of its Spec line
- [ ] #3 Three fresh readers who have not read the glossary answered the questions on the texts before the landing
- [ ] #4 The metadata of the repository is shown to the owner in a panel; the public page changes only by his word
<!-- AC:END -->

# Run brief: cost-tables

Date: 2026-12-22 · Plan: [phase-2-implementation.md](../../plans/phase-2-implementation.md) (approved) ·
Branch: `feat-phase-2-cost` · Start commit: `5eb7e29` · Harness and version: Claude Code 2.1.356

## Choice

- **Run shape:** `single-session`
- **Chosen by:** user
- **Reason:** four small, exact units in strict sequence, each with a check. They should fit in one context.
- **Next unit started by:** the session itself
- **Hand-over:** manual, from the state file
- **Presence of the user:** attended, nearby; no stop between units
- **Integrator:** none, one writer
- **Execution skill:** none. This file decides the run shape, the state files, who starts the next unit, and the depth
  of review. The project keeps its rules of quality: the failing test first, the full suite, the static check, one
  commit for each unit with its form of message, privacy, and the status of a Backlog task only by the `backlog`
  command. The controller, the waves, and the landing scripts of the project are not used.
- **Models by role:** default for the writer and for the reviewers

## Alternatives considered

| Alternative | Time | Tokens | Main risk | Why not |
|---|---|---|---|---|
| `session-chain`, started by the user | A little longer; no data | No data | A decision is missing from the files | Reads the project four times for small units |
| `coordinated-workers`, one worker at a time | No data | More | Details lost in short reports | Few decisions between the units |

## Scope

- **May change:** the files that the four tasks name in the plan, their Backlog task files, and this folder.
- **Must not change:** any other file; the rows of the release (T1.11); existing tests, beyond what the tasks order.
- **Never without the user:** push, merge, release, a change of another branch.

## Units and checks

| Unit | Depends on | Check command | Review |
|---|---|---|---|
| T1.4 readers of price and provider rows | — | full check below | independent |
| T1.8 module `cost`, provider table | T1.4 | full check below | independent |
| T1.9 price table, cost of an output | T1.8 | full check below | independent |
| T1.10 unknown cost, figures by model and currency | T1.9 | full check below | with the final review |

Full check, after each unit and at the end: `python -I -m unittest discover -s tests` and `python -I tests/style.py`.
The suite can be split over processes when the number of tests is the same as the number that discovery finds.
At the end, the suite also runs once in WSL, and one final review reads the whole change.

## Limits

- Repair attempts for one problem: 2
- Units in this run: 4
- Growth limit: no unit added without asking
- Time, turns or budget: none set; the user is nearby
- Alarm for context size: none
- At a usage limit: stop

## Doubts settled before the start

| Question | Answer |
|---|---|
| Which branch, as the branch of the phase waits for gate G2? | A new one from `5eb7e29`. The user says when to merge |
| How does one commit for each unit agree with repairs after a review? | The commit of the unit is local: the repair amends it |
| Where is the state of a unit, as the project has a tracker? | The tracker holds its status, the state file the check result and the review |

## Boundary and permissions

- Runs in: this computer · System: Windows, with WSL for the check at the end
- A call that needs approval: the user answers

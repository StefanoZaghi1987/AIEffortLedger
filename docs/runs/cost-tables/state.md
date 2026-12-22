# State: cost-tables

Updated: 2026-12-22 21:56 · Plan: [phase-2-implementation.md](../../plans/phase-2-implementation.md) ·
Run brief: [run-brief.md](run-brief.md) · Branch: `feat-phase-2-cost`

**Run:** open

This file says where the run is **now**. Overwrite it. Git keeps the history. If it disagrees with the code or the
checks, trust them and correct this file.

**Last verified commit:** `21fe944` · **Next step:** build T1.9

## Units

States: not started, in progress, blocked, failed, done. "Done" needs a check result.

| Unit | State | Check result, commit, and review if asked | Worker |
|---|---|---|---|
| T1.4 | done | full suite: 1247 tests OK; static check 0; `bd0494f`; review: 1 finding, fixed | |
| T1.8 | done | full suite: 1254 tests OK; static check 0; review: no finding; `21fe944` | |
| T1.9 | in progress | from `21fe944` | |
| T1.10 | not started | | |

## Decisions to confirm

| Decision | Reason | If it is wrong |
|---|---|---|
| T1.4: a price row whose only table is empty, such as `tokens = {}`, is accepted | The specification asks for "at least one of" the tables and says nothing on an empty one | One condition in `_price`, and one test |
| T1.4: `config show` does not list the price and provider rows yet | The plan gives this to T3.1 and T3.2, although a global constraint asks it of the task that adds the entry | `_entries` of `cli/store_actions.py` |

## Open questions

None so far.

## Checks not run and refused actions

- None so far.

## New work found

- None so far.

## For the next session

- **Failed attempts:** none
- **Warnings:** none

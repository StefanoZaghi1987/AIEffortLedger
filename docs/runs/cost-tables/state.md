# State: cost-tables

Updated: 2026-12-22 22:21 · Plan: [phase-2-implementation.md](../../plans/phase-2-implementation.md) ·
Run brief: [run-brief.md](run-brief.md) · Branch: `feat-phase-2-cost`

**Run:** open

This file says where the run is **now**. Overwrite it. Git keeps the history. If it disagrees with the code or the
checks, trust them and correct this file.

**Last verified commit:** `54a1910` · **Next step:** the user reads [debrief.md](debrief.md), then decides on push and
merge

## Units

States: not started, in progress, blocked, failed, done. "Done" needs a check result.

| Unit | State | Check result, commit, and review if asked | Worker |
|---|---|---|---|
| T1.4 | done | full suite: 1247 tests OK; static check 0; `bd0494f`; review: 1 finding, fixed | |
| T1.8 | done | full suite: 1254 tests OK; static check 0; review: no finding; `21fe944` | |
| T1.9 | done | full suite: 1272 tests OK; static check 0; review: 1 finding, fixed; `eed7a5d` | |
| T1.10 | done | full suite: 1279 tests OK on Windows and in WSL; static check 0; final review of the whole change: no finding; `54a1910` | |

## Decisions to confirm

| Decision | Reason | If it is wrong |
|---|---|---|
| T1.4: a price row whose only table is empty, such as `tokens = {}`, is accepted | The specification asks for "at least one of" the tables and says nothing on an empty one | One condition in `_price`, and one test |
| T1.4: `config show` does not list the price and provider rows yet | The plan gives this to T3.1 and T3.2, although a global constraint asks it of the task that adds the entry | `_entries` of `cli/store_actions.py` |
| T1.9: a warning whose list has no item, such as `unpriced`, shows `-` in its text | Without it, the sentence ends with nothing after the colon | One line in `_Written` of `language.py`; the alternative is a second text for the code |

## Open questions

The two questions of [debrief.md](debrief.md): the push of the branch and its merge. They block no unit.

## Checks not run and refused actions

- None.

## New work found

- Noted, not built: `test_calls_at_the_output_instant_wait_for_their_own_results` of `tests/test_metrics.py` passes only
  in the order of its file, because the tests share one counter of identifiers (`uid-10` sorts before `uid-8`).

## For the next session

- **Failed attempts:** none
- **Warnings:** a runner that splits the suite must keep `test_metrics.py` whole and in its order; see New work found.

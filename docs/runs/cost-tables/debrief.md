# Debrief: cost-tables

Date: 2026-12-22 · Run brief: [run-brief.md](run-brief.md) · Last verified commit: `54a1910`

**In short:** The ledger reads price rows and provider rows, and the new module `cost` computes the list-price cost of
each agent output, with figures by model and currency. No command shows a cost yet: `report period` calls the module
from T1.14. The branch is local; nothing is pushed or merged.

**Why the run ended:** plan finished, the four units of this run

## Units

| Unit | State | Proof |
|---|---|---|
| T1.4 readers of price and provider rows | done | 1247 tests OK, static check 0, `bd0494f`; review: 1 finding, fixed |
| T1.8 module `cost`, provider table | done | 1254 tests OK, static check 0, `21fe944`; review: no finding |
| T1.9 price table, cost of an output | done | 1272 tests OK, static check 0, `eed7a5d`; review: 1 finding, fixed |
| T1.10 unknown cost, figures by model and currency | done | 1279 tests OK, static check 0, `54a1910`; final review: no finding |

At the end: 1279 tests OK and static check 0 on Windows (Python of the virtual environment) and in WSL (Python 3.14;
2 tests skipped there).

## Decisions to confirm or reverse

| Decision | Reason | If you reverse it |
|---|---|---|
| A price row whose only table is empty, such as `tokens = {}`, is accepted | The specification asks for "at least one of" the tables and says nothing on an empty one | One condition in `_price`, and one test |
| `config show` does not list the price and provider rows yet: a person who writes one sees no trace of it there | The plan gives this to T3.1 and T3.2, although a global constraint asks it of the task that adds the entry | `_entries` of `cli/store_actions.py`, in a unit of its own |
| A warning whose list has no item shows `-`: "without a price: -." | Without it, the sentence ends with nothing after the colon | One line in `_Written` of `language.py`; the alternative is a second text for the code |
| The arithmetic of costs has no limit of precision, and it raises if a result is ever rounded | The specification asks for an exact cost; the default of Python rounds at 28 digits | The context `EXACT` in `cost/list_price.py` |
| The commits of this run carry the GitHub noreply address, not the address of the other commits | The repository is public | Write the author of the commits again before a push |

## Questions for you

1. **Push the branch?** It exists on this computer only. A copy of the project that is made from GitHub does not hold
   it.
   - Push `feat-phase-2-cost`, recommended: the work is safe, and the workflow checks the six jobs.
   - Keep it local: nothing is public yet, but the work is lost with this computer.
2. **When to merge into `feat-phase-2-implementation`?** That branch waits for gate G2, when nothing may land.
   - After G2, recommended: the test of the gate keeps the commits that it expects.
   - Now: the next units start from it sooner, but the test of G2 is disturbed.

## Not done, not checked, or changed

- **Checks not run:** Python 3.11 and 3.13; macOS; the benchmark; a real report with a cost, which needs T1.14.
- **Refused actions:** none
- **Changes to existing tests:** the text `_LATER_PHASES` and the list of codes of `test_language.py`, both ordered by
  the plan. All other changes to tests are additions.
- **New work found:** `test_calls_at_the_output_instant_wait_for_their_own_results` of `tests/test_metrics.py` passes
  only in the order of its file, because the tests share one counter of identifiers. Noted, not repaired.

## Measures

Units planned and verified: 4 of 4 · Time to verified: about 55 minutes, from 21:30 to 22:25 · Your time: no record,
one panel with three questions · Tokens: at 22:16, before the end of the final review, output 88,652, cache write
570,077, cache read 8,608,377, input 114 (`measure_runs.py`); no cost · Repairs: 2

Model, effort, harness version: Claude Opus 5.6, effort no record, Claude Code 2.1.356 · Defects found later: to fill
in after about three weeks, with severity

## Next step

The user answers the two questions. The next unit of the plan that builds on this work is T1.11, the shipped rows.

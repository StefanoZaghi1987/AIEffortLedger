# How a report shows that an allocated cost is an upper bound (2026-11)

Question: in the JSON document of `report period`, does the statement "the allocated cost of each project is an upper
bound" (ADR 0013) need a key of its own on each entry of actual cost, or is a sentence of the specification and a fixed
note in the text enough? Facts gathered on 2026-11-30 from the specification at `5fe0b89` and from one public guideline
on the evolution of APIs. Later changes to the specification are not reflected here.

## Facts: the specification

1. The command line and its JSON output are a stable contract (command-line.md:4, ADR 0005).
2. ADR 0005: skills, hooks, and agent instructions "only call the command line and handle the conversation (asking for
   undeclared time, labelling work items, explaining a report)".
3. ADR 0013: the fee of each billing period divides over the usage that the ledger knows: "the imported total when an
   imported cost source gives one, otherwise the sum of measured and declared usage. When an imported total exists, the
   share that no measured or declared usage explains is reported as unattributed. When none exists, the report states
   that the unmeasured share is unknown and that the allocated cost of each project is an upper bound."
4. The `actual_cost` list of `report period` holds, for each cost source and currency, `cost_source` (its name, or
   `null` for the cost that declared usage declares), `currency`, `cost`, and `provisional`, "true when a billing period
   that has not ended holds a part of it" (command-line.md:441). It holds no type of the cost source.
5. One list mixes three kinds of value: the allocated cost of a `subscription` (a sum of shares), the actual cost of a
   `metered` cost source (the list-price cost of the outputs that it pays, ADR 0027), and a cost that declared usage
   declares (metrics.md › Cost).
6. `provisional` is the precedent of a key that marks the quality of a figure, beside the warning
   `billing_period_open` that marks the condition (command-line.md:91-92, :414).
7. Every warning has a code, and the codes are part of the contract (command-line.md:366-368).
8. Frozen reports: between two reports of one command, "a figure that only one of them holds is a difference too, except
   a figure that the version of the ledger of the frozen report does not compute" (command-line.md, Frozen reports).
9. In Phase 2 no imported total can reach a subscription: the sentences on it wait in the To be confirmed item of the
   type `imported` (ruling W3-Q3 (2) of the review of 2026-11-30).

## Facts: Google AIP-180, Backwards compatibility

Source: <https://google.aip.dev/180>, read 2026-11-30 (page created and updated 2019-07-23; latest changelog entry
2025-10-21). The page calls its guidance "indicative, rather than … a comprehensive list of every possible change".

- "new components (...) may be added to existing APIs in the same major version."
- "Any field previously populated by the server must continue to be populated, even if it introduces redundancy."
- "APIs must not change visible behavior or semantics in ways that are likely to break reasonable user code,"
- "APIs must not change the expected format or algorithm used to construct the value of an existing field"
- "Old clients must be able to work against newer servers (with the same major version number)."

## Analysis

The analysis is the controller's, not a fact of the sources.

- The statement is not constant across entries. A subscription entry is an upper bound; a metered entry and a declared
  cost are exact; the unattributed fee of a billing period without usage is the fee itself. Fact 4 leaves a reader of
  the JSON document no way to tell them apart without the person configuration.
- The readers that matter read only the JSON document (fact 2): a skill of Phase 3 that explains a report, and the
  dataset of Phase 4 that compares estimates with actuals.
- Without a key, the day an imported total can reach a subscription the value of `cost` of that entry changes its
  meaning from an upper bound to an exact figure, with no field that shows it: the change that AIP-180 calls a change
  of "the expected format or algorithm used to construct the value of an existing field". With a key from the start,
  the meaning of `cost` never changes; only the value of the key does.
- A key added later breaks no frozen comparison (fact 8) and is an addition that AIP-180 allows; so the timing alone
  does not decide, the meaning does.
- The key follows the precedent of `provisional` (fact 6): a property of a figure is a key; a condition of the report
  is a warning. The statement stays out of the warnings, so no report warns every time.

## Options compared

| Case | A: sentence + note | B: A + key `upper_bound` |
|---|---|---|
| A script tells an allocated entry from a metered or declared one | ✗ (needs the configuration) | ✓ |
| The meaning of `cost` stays the same when imported totals arrive | ✗ | ✓ |
| Same form as `provisional` | ✗ | ✓ |
| No warning on every report | ✓ | ✓ |
| Keys in the JSON document | none new | one boolean on each entry of actual cost |

Proposed value of the key on each entry of `actual_cost`: `true` when its cost holds an allocated cost (a share of the
fee of a subscription); `false` for the cost of a metered cost source, for a cost that declared usage declares, and for
the unattributed fee of a billing period without usage.

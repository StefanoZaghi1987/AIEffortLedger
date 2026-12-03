---
status: accepted
date: 2026-11-30
---

# An agent output is paid by the cost source that the person dates for its provider

Actual cost needs to know which cost source paid each agent output (ADR 0007, ADR 0013): a subscription, a metered
account, or an imported cost source. No documented field of the native log of Claude Code names the account or the kind
of credential; on some providers the kind of key, not the endpoint, decides which account pays. The provider of a model
is the company that serves it and bills its usage, and the ledger already derives it at report time from the provider
table. Therefore the person dates each cost source in the person configuration: its provider, the first local day in
which it pays and, optionally, the last, and optionally the agent tool whose usage it pays. An agent output is paid by
the cost source whose provider is the provider of its model, whose interval holds its local day, and whose agent tool,
when it names one, is the agent tool of the output. Two matching cost sources are a configuration error, and an output
that no cost source matches has an unknown actual cost that the report names. The actual cost of a metered cost source
is the list-price cost of the outputs that it pays.

## Considered Options

- **General rules like identity rules**, with conditions on folder, repository, branch, project, and model: more power
  than the cases need, and every condition is a new way to make a conflict; a condition on the folder can still be added
  later without breaking anything.
- **Read the cost source from the native log**: no fact of the native log is known to show it, so actual cost would wait
  for a sample that may never exist.
- **One cost source for all usage**: wrong for a change of account at an instant and for two providers in one period,
  and silent where no cost source pays.

## Consequences

- `[[cost_source]]` holds `provider`, `from`, an optional `to`, and an optional `tool`, beside `name` and `type`; a
  subscription also holds its fee, its currency, the length of its billing periods, and an optional renewal day.
- A change of account is a new cost source with its own interval; a conflict is shown and never resolved in silence
  (ADR 0009).
- A subscription and a metered account of the same provider, used at the same time by the same agent tool, cannot be
  told apart: the person gives each its interval.
- A negotiated discount of a metered account cannot be shown; a multiplier of the cost source could be added later
  without breaking anything.
- Computed costs are still never stored (ADR 0007), so a corrected cost source changes every report at once (ADR 0002).

---
status: accepted
date: 2026-12-17
---

# No estimate is recorded: a work item is read, not forecast

The roadmap ended with estimation. Before a work item starts, the person records an estimate of its human time, its
agent time, or its list-price cost, with an optional work-item type, size class, and AI mode (ADR 0029), and an
estimate for a new work item comes from the reference class of the completed work items, that is from their actuals.
An estimate is worth comparing with the actuals only when a stored instant shows that it precedes the work, so the
ledger asked for a command before each work item, at the moment when the work is least known, and for scales whose
classes the estimation method was still to define. That is data entry, which the owner of the ledger does not want.
From Phase 2, `report period` gives the figures of each work item: human time, agent time, calendar time, token usage,
and cost. A person who reads the figures of the work items that resemble a new one estimates the new one with nothing
to type.

Therefore no command records an estimate, and the event schema has no kind `estimate`: schema version 3 holds declared
usage and the manual entry without an interval, and nothing of an estimate. Phase 4 leaves the roadmap. In the plan of
Phase 2, milestone M4 keeps the first version that accepts each configuration entry and the warning
`machine_cannot_read_entry` of `config add`. `report period` shows the figures of each work item, and the person reads
them to estimate. This supersedes ADR 0029 and the part of ADR 0026 on the recording of an estimate; the part of ADR
0026 on the plugin stays.

## Considered Options

- **Keep Phase 4 as specified**: every work item asks for a command before it starts, and an estimate that was not
  recorded then cannot be recorded later; the dataset of the estimator grows only by what the person types.
- **Record estimates and build no estimator**: the same entry before each work item, for a dataset that no command
  reads.
- **A Phase 4 that reads estimates kept outside the ledger**: the instant of such an estimate is a text that the person
  typed, which proves nothing about the order of the estimate and of the work (ADR 0029).

## Consequences

- Schema version 3 holds declared usage and the manual entry without an interval, and no estimate. The kind can return
  in a later schema version, which only adds (ADR 0023); an estimate recorded from then on precedes only the work that
  starts after it.
- No estimate is ever compared with the figures of its work item, so the ledger never says how far the estimates of
  the person are from what the work took.
- With the kind go its fields, the entry `[[work_item_type]]` of the person configuration with its command
  `config add work-item-type`, and the warning `estimate_after_work_started`.
- In the plan of Phase 2, T4.3, T4.4, and T4.5 leave, T4.1 keeps the first version that accepts each entry, and the
  decisions D17, D19, and D27 are reversed.
- The two open points of the metrics specification on estimates close: there is no estimate to specify.
- The objective stays: the ledger keeps the data to estimate new work. The estimate is a reading by the person, outside
  the ledger, and the ledger stores none of it.

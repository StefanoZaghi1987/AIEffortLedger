---
status: superseded by 0035
date: 2026-11-30
---

# An estimate is an event, so its instant shows that it precedes the work

The estimator of Phase 4 compares estimates with actuals, and an estimate is worth comparing only when it was recorded
before the work started: an estimate written after the first event of work already knows part of the actuals. The
recording of estimates starts beside Phase 2 (ADR 0026), so that work items that start before Phase 4 carry one. Only a
fact that the person cannot type proves when an estimate was recorded. Therefore an estimate is an event of the kind
`estimate`, with actor `human` and source `ledger`, that the command `estimate add` writes: its `timestamp` is the
instant of its recording, and it names its project and work item and gives the forecast human time, agent time, or
list-price cost, with an optional work-item type, size class, AI mode, and note. A retraction cancels it. Every estimate
stays; the one that counts is the latest estimate recorded before the first event of work of the work item, and when
every estimate of a work item comes after that event the report warns, at report time (ADR 0002). The kind enters the
event schema in schema version 3, because version 2 holds the token parts of version 0.1.1.

## Considered Options

- **An entry of the person configuration with an instant that the person types**: the instant proves nothing, and two
  machines that add an entry before the file-sync service copies the file make a conflict copy (ADR 0017).
- **An annotation with labels that hold the forecast**: an annotation needs a session or an interval, and an estimate
  has neither.

## Consequences

- A stored event cannot change (ADR 0008), so the kind and its fields are hard to change later; a new fact of an
  estimate is a new field of a later schema version (ADR 0023).
- A machine with a ledger older than schema version 3 leaves the estimates out and warns that events of a newer version
  exist, with the exit code for incomplete figures.
- The check that an estimate comes before the work reads the first event of work of a work item over its whole history,
  as calendar time does.
- The size class and the AI mode of an estimate are forecast scales, which the actuals of Phase 4 share.

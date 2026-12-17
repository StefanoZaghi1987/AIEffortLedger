---
status: superseded in part by 0035
date: 2026-11-30
---

# Parts of later phases that need no evidence run beside Phase 2

ADR 0025 made the roadmap an order: each phase is specified and built after the one before it. Phase 2 was to start
its specification when the person has at least 20 declared days, because the open points of human time need them.
At the end of Phase 1 the store held no declared day, and the count can start only after the person runs setup from a
release. Of the open points of Phase 2, only the two of human time — the upper bound of human time, and human time
after the last agent output of a session — need declared days; others need a real sample of a native log or of a file
that a provider exports, and the rest need none. Two parts of later phases also need no evidence of Phase 2: the
plugin of Phase 3 with its hook that runs an ingestion at the end of a session, and the recording of an estimate of
Phase 4, which only an event recorded before the work can prove. Therefore Phase 2 starts its specification at the end
of Phase 1, each open point closes with its own evidence, and these two parts of later phases are specified and built
beside Phase 2; a sentence of a specification still names the phase that its part belongs to.

## Considered Options

- **Wait for the 20 declared days for all of Phase 2**: about four weeks of working days after setup with no work on
  points that the declared days cannot change, and estimates that start to be recorded even later.
- **Each phase after the one before it, with the gate narrowed**: Phase 2 starts at once, but an estimate recorded only
  after Phase 3 misses every work item that starts before then, and an estimate cannot be recorded later for work that
  has started.

## Consequences

- The open points of the metrics specification on human time wait for at least 20 declared days; an open point that
  needs a sample waits for that sample; the others close in the Phase 2 specification, and the open point of the plugin
  with its test install in Phase 2.
- The kinds `estimate` and `declared_usage` take schema version 3 during Phase 2 (ADR 0029).
- The plugin of Phase 3 is built beside Phase 2 with one hook; the rest of Phase 3 keeps its order.
- The command `config add work-item-type` is built beside Phase 2 with the recording of an estimate; it writes the
  allow-list of work-item types.
- This supersedes ADR 0025 where it says that each phase is specified and built after the one before it; the content of
  the roadmap stays.

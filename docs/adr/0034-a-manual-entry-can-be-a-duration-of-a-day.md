---
status: accepted
date: 2026-12-11
---

# A manual entry can be a duration of one local day, with no interval

A manual entry was an interval, with a start, an end, and a mode, `additional` or `overlapping`, that decides how it
combines with measured human time. A person who declares the time of a meeting, a call, or reading away from the tools
often knows how long it took, and not when: the interval made the person invent clock times, and its mode then removed
or changed measured time by those invented instants. Therefore, from Phase 2, `declared add manual-entry` also takes
`--day <day> --duration <duration>`, and writes a manual entry with `day` and `duration` and no `start`, `end`, or
`manual_mode`, at schema version 3. It counts in full beside measured human time and the other manual entries, in the
human time with manual entries of its project, work item, or unattributed time, and so in the total human time of its
day and in the timesheet proposal. It has no instants, so it gives no overlap warning and takes no part in the split
rule or in the activity classes, as a timesheet entry does.

## Considered Options

- **An interval from the start of the day**: a shorthand of the command line alone, with no new form of the event; the
  overlaps with the measured time of the morning would remove or change time for a reason that the person cannot see.
- **A fourth column of human time for the durations**: every table of a report becomes wider for an entry that is rare,
  while the column with manual entries already holds the time that a person adds.
- **A timesheet entry**: it declares the day as a whole (ADR 0014), so the measured time of the day becomes evidence
  only; a manual entry adds to it.
- **A new kind of event**: a second name for the same declaration, with its own retraction, listing, and labels.

## Consequences

- On a day that holds one, the classes person only and supervised of the person, a project, or a work item add up to
  less than its human time with manual entries, by the durations; the text of `report day` says so.
- The entry carries schema version 3, so a ledger of version 0.1.1 or older warns `newer_schema_version` for it: at
  version 2 such a ledger would count it for nothing and warn nothing.
- `declared list <day>` shows the entry under its `day`, as a timesheet confirmation, while an entry with an interval
  stays under the day of its writing.
- The kind keeps the meaning of its older form: a new form adds fields to the kind (ADR 0023).

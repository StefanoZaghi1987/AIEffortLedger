---
status: accepted
date: 2026-12-09
---

# The commands of the declared events are one group, and a group of actions is a noun and a verb

The command line is a stable contract (ADR 0005), and versions 0.1.0 and 0.1.1 shipped it with three exceptions to the
grammar of the other commands, where a command with one action is one word and a command that is one of several actions
on one object is the noun of the object, then the verb (`config add`, `frozen show`, `schedule create`). `annotate`,
`entries`, and `retract` were three top-level words for actions on one set, the declared events, and `entry add`, with
`usage add` (Phase 2) and `estimate add` (Phase 4) in the spec, gave each kind of that set a top-level noun of its own:
four top-level words to declare one thing. `timesheet <day>` used the noun as a verb, in the place where `confirm` and
`retract` also stand, so the word "timesheet" read as one thing in `timesheet <day>` and as another in
`report timesheet`. The help listed the commands of setup before the daily ones. Phase 2 adds two of those commands,
so the cost of a change grows with each release. Therefore, from version 0.1.2, the declared events have one group,
`declared`, with `declared add <kind>`, `declared list <day>`, and `declared retract <event_uid>`, where the kind is the
`kind` of the event with hyphens and without the word that the group gives (`annotation`, `manual-entry`, `usage`,
`estimate`); `timesheet <day>` becomes `timesheet show <day>`, beside `timesheet confirm` and `timesheet retract`; and
the help lists the commands in the order of use, the daily ones first. Every other command keeps its name.

## Considered Options

- **A noun and a verb for each kind** (`annotation add`, `manual-entry add`, `usage add`, `estimate add`): the grammar
  of the other commands, but four top-level words for one set, and a fifth for the list.
- **A verb first** (`add <kind>`, `list <day>`, `retract`): short, but the only commands of the ledger with the verb
  first, and `list` names no object.
- **`event add|list|retract`**: the kind would be the `kind` of the event as it is, but `event list` lists only the
  events that a person writes, never those of an ingestion.
- **`record add|list|retract`**: "record" is the report record of the glossary.
- **The old names as aliases**: two ways to one act, and help that lists both.
- **The timesheet confirmation under `declared add`**: the confirmation acts on the timesheet that `timesheet show`
  proposes, with the options of the proposal, so it stays beside it; `declared list` still lists it, and `declared
  retract` still retracts it.

## Consequences

- Scripts that call `annotate`, `entry add`, `entries`, `retract`, or `timesheet <day>` of 0.1.1 stop with exit code 2
  under 0.1.2; the README and the notes of release 0.1.2 list each rename. No file of the store names these commands:
  a frozen report names a report command, and a scheduler entry names `ingest`, which keep their names.
- The `command` of a JSON document names the new words, such as `declared add manual-entry`.
- `declared add --help` lists the kinds, and each kind has its own help with its own options.
- In the same release, an option that gives a map, such as `--label` or `--set`, stops with `wrong_value` when it gives
  one key twice; `--set` of 0.1.1 kept the last value.

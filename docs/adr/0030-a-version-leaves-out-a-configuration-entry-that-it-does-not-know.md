---
status: accepted
date: 2026-11-30
---

# A version leaves out, with a warning, each configuration key that it does not know

The person configuration is one file in the store folder that every machine of the person reads (ADR 0017), and the
machines of one store can run different versions of the ledger. Versions 0.1.0 and 0.1.1 accept only the entries that
they know — and, for the entries of Phase 1, only the keys that they know — and any other entry or key makes the file
unreadable, so an entry of a later phase that a newer version appends, such as `[[work_item_type]]`, stops every command
of a machine with an older version. Events follow the opposite rule: a reader leaves out a kind or a value that it does
not know, and warns (ADR 0023). Therefore, from version 0.1.2, a version leaves out, whole and with the warning
`configuration_entry_unknown`, each key that it does not know, at each place of the file — an entry, a single value, a
key of the `[report]` table, and a key inside an entry — and applies the other keys; a value of the wrong form in a key
that it knows still makes the file unreadable. The program holds the first version that accepts each entry, and `config
add` warns `machine_cannot_read_entry` for each machine of the store whose newest event has a `writer_version` below the
first version that accepts the entry that it appends.

## Considered Options

- **Every entry or key that the version does not know makes the file unreadable**, as in versions 0.1.0 and 0.1.1: a
  typo in the name of an entry stops the command at once, but an entry that a newer version appends stops every command
  of every machine with an older version until the person updates it.

## Consequences

- A typo in the name of an entry, of a single value, of a `[report]` key, or of a key inside an entry is a warning, not
  a stop: the key does not apply, and the warning names it with its line. The command keeps the exit code 0, unlike a
  report that finds events of a newer schema version. But an entry without a key that it needs makes the file unreadable
  (configuration.md › Format).
- Versions 0.1.0 and 0.1.1 still stop on an entry that they do not know: `machine_cannot_read_entry` warns when `config
  add` appends the entry, naming each older machine, and the person updates every machine that shares the store first.
- A value of the wrong form in a key that the version knows still stops the command, so an entry that the version knows
  never applies with a guessed value.
- The first version that accepts each entry is part of the program: 0.1.2 for `[[work_item_type]]`, and 0.1.0 for every
  other entry of the person configuration in 0.1.2.

---
status: accepted
date: 2026-12-09
---

# A work-item rule of the person gives events a work item, by default their branch

A work item came only from a declared event: an annotation, a manual entry, a timesheet entry, declared usage, or an
estimate. After weeks of use, the store of one person held none of them, so it held no work item, while every session
held a branch, and about seven sessions in ten a branch other than a default one: the work items were in the events,
under a name that the person already chose. Phase 4 builds estimates on the actuals of work items, and actuals need work
items. The project comes from the repository identity with no act of the person (ADR 0009); the work item can come from
the branch in the same way. Therefore, from version 0.1.2, a work-item rule of the person configuration,
`[[work_item_rule]]`, with the conditions of an identity rule — repository identity, folder, branch pattern, and first
and last local day — gives the events that it matches the work item that it names, or, when it names none, the branch of
the event as the work item identifier. The work item belongs to the project that attribution gives the event. The most
specific matching rule wins, and two rules of which neither is more specific are a configuration error, as for identity
rules. The rule is part of the derived attribution, so an annotation wins over it.

## Considered Options

- **A default with no configuration, the branch of every event**: `main` and `master` would become work items; the
  events do not hold which branch is the default one of a repository.
- **A key `work_item` of `[[identity_rule]]`**: an identity rule gives one project, and the work items of a project are
  many branches of one pattern.
- **A regular expression that cuts a key out of the branch**: the configuration has one kind of pattern, `*`; a
  `[[work_item]]` entry gives the branch a name.
- **A work item only from declared events, as before**: no work item, so no actuals, while the person does not write
  annotations.

## Consequences

- The rule recomputes at report time (ADR 0002), so it gives work items to the sessions before it too; a frozen report
  shows a rule that changed in its `changed`.
- The rule touches only events of sessions: declared events carry their own project and work item.
- An annotation that gives a work item replaces the work item of the rule, one that gives a project and no work item
  removes it, and one that gives only labels keeps it.
- An event with no project takes no work item from a rule, and an event with no branch takes none from a rule that
  names no work item.
- The entry is new in 0.1.2: a machine of 0.1.0 or 0.1.1 cannot read the file once it holds one, so `config add` warns
  `machine_cannot_read_entry` for such a machine (ADR 0030).
- The timesheet proposal and the calendar time of a work item follow, since both come from attributed events.

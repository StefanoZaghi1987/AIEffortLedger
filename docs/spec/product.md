# Product

What the ledger is for, for whom, what it does not do, and what each phase delivers. Terms follow
[GLOSSARY.md](../../GLOSSARY.md).

## Objective

The ledger measures the effort of software work that a person does fully or partly with agents, after the work is done,
and keeps the data to estimate new work. It separates human time from agent time and from calendar time (Phase 2; ADR
0001), attributes them to projects and work items, proposes, from the measured human time with manual entries, a daily
timesheet that the person confirms, and, from Phase 2, computes cost at report time.

Usage tools that exist count tokens and cost; none of them separates human time from agent time, divides time among
projects, or takes manual entries ([sources-2026-11.md](../research/sources-2026-11.md)). A timesheet written from
memory is not reliable: in a controlled trial, persons who wrote code believed that agents made them faster when the
measurement showed that they were slower (same note).

## Persons

A **person** who works with agent tools, on one or more machines, wants a timesheet and an estimate basis from what
the tools record. The person is the only reader of their store (ADR 0003).

## Non-goals

- No monitoring of a person by another person: no command sends data to another person, and data leaves the store
  only when the person gives it.
- No recording of the screen, the keyboard, or the applications of a person.
- No text of prompts, responses, tool input, or code in the store (ADR 0003).
- No network access, no server, no telemetry: the ledger itself opens no connection in any phase; data that lives on
  the network, such as the usage that a provider shows, arrives as a file that the person exported (ADR 0025).
- No conversion of agent time into human time, and no single "hours" figure (ADR 0001).
- No score or ranking of persons, and no invoicing.
- No change to what another program owns: the ledger shows and advises, the person changes settings of agent tools.

## Phases

| Phase | Content |
|---|---|
| 0 | Glossary, specifications, ADRs, measurement prototype, validation, review |
| 1 | Core: the daily timesheet of one person, from Claude Code and Claude Desktop (see Phase 1) |
| 2 | Reports of a period, in this order: weekly, monthly, and custom period reports with calendar time, token usage, and list-price cost by model, from the price table and the provider table with the dated rows of the person over the shipped rows, and with the work items that work-item rules give, with the command `config add work-item-rule`; then declared usage, the manual entry without an interval, actual cost and subscription division, and labels, with the commands `config add cost-source` and `config add label-key`, which write their entries; then the commands `config add price` and `config add model-provider`, which write the rows of the person |
| 3 | Integration with Claude Code: a plugin with hooks and skills, among them a skill that reads the price pages of a provider and proposes the rows for `config add price`, which the person confirms; the ledger never fetches and never parses a provider page |
| 4 | Estimation, in this order: the recording of an estimate before the work starts, with work-item types, size classes, and AI mode; then the estimate-versus-actuals dataset and the estimator, which gives an estimate from the reference class of a work item |

Each phase starts with the specification of its open points that need no evidence, and with an implementation plan; an
open point that waits for evidence, or for an event, closes when the evidence exists or the event comes (ADR 0026). Two
parts of later phases need no evidence of Phase 2, so they are specified and built beside it (ADR 0026): the plugin of
Phase 3 with its hook that runs `ingest --detach` at the end of a session, and the recording of an estimate of Phase 4,
with the command `config add work-item-type`, which writes the allow-list of work-item types. Both ship with the release
that ends Phase 2, which is 0.1.2. The three parts of Phase 2 ship in that release alone: they are an order of work, not
of releases. The recording of an estimate needs no part of Phase 2. Its warning `estimate_after_work_started` comes with
`report period` and with the first event of work, both of the first part of Phase 2. A sentence of a specification
without a phase applies from Phase 1; a sentence for a later phase names it, also when it is built beside Phase 2.

## Phase 1

**Scope.** All commands of Phase 1 of [command-line.md](command-line.md):

- setup, the scheduled ingestion, and the machine label;
- ingestion of the native logs of Claude Code and Claude Desktop ([claude-code-adapter.md](claude-code-adapter.md)),
  with complete events only, repository identity, and the warning about lost events;
- the store, the local index, purges with a corrected version, and retractions;
- the person configuration: time-zone history, day start hours, project names and work item names, identity rules,
  category rules, preferred remotes, settle time, and defaults of report parameters;
- human time, agent time, blocked time, activity classes, the split rule, annotations with projects and work items,
  manual entries, timesheet proposals, and timesheet confirmations;
- the daily timesheet and the report of a day, as text and JSON, in English and Italian, with frozen reports and
  their differences.

The adapter writes every field of [event-schema.md](event-schema.md) that the native log gives — also the fields that
only later phases use, such as token usage, request counts, price factors, model, and size counters — except the
provider hint, of which no sample of a native log shows the source fact yet (the open point of
[claude-code-adapter.md](claude-code-adapter.md)): native logs disappear after their retention period, and a field that
ingestion does not write is lost.

**Acceptance criteria.**

1. After `setup`, the store holds the complete events of every native log of the machine within its retention period; a
   second `ingest` without new records adds no copy of an event that the store holds, and the held-back events of a
   session enter the store at the first ingestion after its settle time.
2. The same native logs give the same store at any hour of ingestion after the settle time of each session, and in any
   order of files, except in the three cases of [ingestion.md](ingestion.md) › Adapters, and segments of two machines
   give the same reports in any order; two stores are the same when they hold the same event keys with the same fields
   except `ingested_at`.
3. The scenarios of the prototype give, in the core, the human time, agent time, blocked time, and activity classes
   computed by hand for the core.
4. In every daily timesheet, the measured human time of the projects, each with the work items it holds, and of the
   unattributed time adds up to
   the measured human time of the day; on a measured day their values with manual entries add up to the total human
   time of the day; and on a declared day their declared values add up to the total of its latest timesheet
   confirmation. The JSON document shows each sum exactly; a table, which leaves out the seconds, can fall short
   by less than one minute for each part ([command-line.md](command-line.md) › Output).
5. A day confirmed on two machines before the file-sync service copies the segments shows the latest confirmation and
   a warning.
6. A purge with a corrected version, followed by an ingestion with that version, gives the corrected events; a purge
   without one keeps its keys out for good.
7. A store built from the fixtures holds no text of the prompts, responses, tool input, or code of the fixtures.
8. The tests pass on Windows, Linux, and macOS with Python 3.11 and the newest Python release, in the workflow of
   [architecture.md](architecture.md) › Tests.
9. Every command of [command-line.md](command-line.md) has, from the phase that builds it, report tests
   ([architecture.md](architecture.md) › Tests) of its text and JSON output, in English and Italian; the fixture stores
   that the report tests read hold, among them, manual entries, annotations, retractions, and frozen periods.
10. On a laptop, with the invented native logs of the benchmark (30 days, 300,000 lines;
    [architecture.md](architecture.md) › Tests), the first ingestion takes less than 1 minute, a daily timesheet of
    one month less than 30 seconds, and the timesheet and the report of one day each less than 5 seconds.

**End of the phase.** Phase 1 ends when its acceptance criteria hold. At the end of Phase 1, Phase 2 starts its
specification, and each of its open points closes with its own evidence (ADR 0026): an open point that waits for
evidence — at least 20 declared days of the person, a real sample of a native log, or a file that a provider exports —
closes when the evidence exists; the open point of the plugin (Phase 3), built beside Phase 2, closes with its test
install; every other open point of Phase 2 closes at the start of Phase 2.

## Phase 2

**Problem.** After Phase 1, the person sees the effort of one day at a time and no cost: they cannot see the effort and
the cost of a project over a week, a month, or a period of their choice, nor the part of a subscription that each
project uses. Work in an agent tool that leaves no native log on the machine, such as a cloud session or a web chat,
stays out of each figure until the person declares it (ADR 0025). And the person cannot see the effort and the cost of
one client or of one kind of work, which are not projects or work items.

**Scope.** The content of Phase 2 in the table of Phases, and the two parts of later phases that are built beside it.
The first tasks of Phase 2 complete the contract of Phase 1 where the specifications state more than the code of Phase 1
holds, give the commands of Phase 1 the names of ADR 0032, and test the install of the plugin (Phase 3).

**Acceptance criteria.** The acceptance criteria of Phase 1 keep holding, and:

1. On a laptop, with the invented native logs of the benchmark ([architecture.md](architecture.md) › Tests), the report
   of one day on a store of one year takes at most twice as long as on the store of 30 days, and `report period --month`
   on the store of one year, with one subscription billed by the year, one work item annotated over the whole year, and
   a provider row and a price row for the model of the invented logs in its person configuration, as the benchmark gives
   that store ([architecture.md](architecture.md) › Tests), so that the division of the fee is computed, takes less than
   30 seconds.
2. In every report of a period, the projects, each with the work items it holds, and the unattributed bucket add up to
   the person for human time, agent time, token usage, list-price cost, and actual cost; the reports of any periods that
   together cover a longer period, without overlap, add up to the report of that period for every project and every
   figure that adds up over periods; calendar time, the parallel ratio, the shares, and the flags `provisional` and
   `upper_bound` do not add up. A part that is unknown takes no part in a sum. The JSON document shows each sum exactly;
   a table can differ by its rounding ([command-line.md](command-line.md) › Output).
3. Every value that the ledger divides adds up exactly, in JSON, to the value it divides, among them the fee of a
   billing period over its allocated costs when its usage of known list-price cost totals more than 0, the fee of a
   billing period without usage over its local days, and declared usage over its local days.
4. A report that groups by a label key adds up to the same report without the key, with the group of no text last.
5. Fixture scenarios give the calendar time, the active days, the list-price cost, the allocated cost, the declared
   agent time, and the actual cost computed by hand, among them price factors, a price row with a threshold, a row of
   the person that replaces a shipped row only between its dates, a billing period that starts before `from`, a billing
   period without usage, a change of time zone inside the period, declared usage with and without an interval, with and
   without a model, for a project, for a work item, and for the unattributed bucket, a manual entry without an interval
   on a day with measured human time, and a work item that a work-item rule gives from the branch, with an annotation
   that wins over it.
6. Each code of the second table of [command-line.md](command-line.md) › JSON documents comes from at least one fixture
   store, in the list of the JSON document that holds it — `warnings`, or `configuration_errors` for a code that the
   table marks "(configuration error)" — and with the exit code of [command-line.md](command-line.md) › Exit codes.
7. After a session ends in Claude Code with the plugin of the ledger installed, the store holds the complete events of
   the session without a scheduled ingestion, and the hook returns before the ingestion ends, which a test on a fixture
   store also checks; an event that is not complete yet, such as the last response, enters the store at the first
   ingestion after the settle time. A check by hand on a machine, before the release that ends Phase 2, holds the three
   clauses, and in a Linux environment whose host is that machine, such as WSL, holds that the copy of `ingest --detach`
   outlives the session that started it; its result goes in a dated note of `docs/research/`.
8. In a `report period`, an estimate that is not retracted and is recorded before the first event of work of its work
   item gives no warning; a work item with an active day in the period that holds at least one estimate that is not
   retracted, every one of them recorded after that event, gives `estimate_after_work_started`; a work item with no
   event of work gives no warning.
9. Each entry that a command `config add` writes reads back, as the reader of the person configuration gives it.

10. The code of Phase 1 holds what the specifications say of Phase 1: each sentence that the code held not at the start
    of Phase 2 has a test at the end of the phase.

**End of the phase.** Phase 2 ends when its acceptance criteria hold. A failure of the test install goes to the owner,
who decides what becomes of the plugin and of criterion 7 before any task that needs them starts. An open point that
waits for evidence — at least 20 declared days, or a real sample of a native log or of a file that a provider exports —
can stay open at the end of Phase 2 and closes when its evidence exists; every other open point of Phase 2 closes at the
start of Phase 2, with its specification. The open point of the plugin ([ingestion.md](ingestion.md) › To be confirmed)
closes with its test install, one of the first tasks of Phase 2.

## To be confirmed

- An MCP server over the command line, which opens no connection (Non-goals): whether Phase 3 takes it, and under
  which conditions. To specify at the start of Phase 3.

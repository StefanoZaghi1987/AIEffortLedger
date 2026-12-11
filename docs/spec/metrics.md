# Metrics

How the ledger turns events into effort. Terms follow [GLOSSARY.md](../../GLOSSARY.md); events follow
[event-schema.md](event-schema.md); the reasons behind the main choices are in [docs/adr](../adr).

## Quantities

| Quantity | Unit | Across parallel sessions of a person | Source |
|---|---|---|---|
| Human time | person-hours | union | human signals, agent outputs, manual entries, timesheet entries |
| Agent time | agent-hours | sum over agents | turns, declared usage (Phase 2) |
| Blocked time | hours | union | decision requests and their decisions |
| Calendar time (Phase 2) | local days, with active days | first to last local day of work | all events of work of a work item |
| Token usage | tokens per category and model | sum | agent outputs, declared usage (Phase 2) |
| List-price cost (Phase 2) | currency | sum | token usage, request counts, and price factors × price table |
| Actual cost (Phase 2) | currency | sum | cost sources, declared usage |

The quantities are never added together or converted into each other (ADR 0001). Agent-hours of parallel agents add up,
so agent time can be longer than the clock time in which it happens; activity classes are clock time of one person.

Every quantity adds up over the parts that a report shows, because each thing that a quantity counts takes one
attribution: each instant of measured human time goes to one human signal through the split rule, each instant of a
manual entry takes its attribution where it applies, the duration of a manual entry without an interval (Phase 2) takes
its own, each part of a turn takes the attribution of the event that ends it, and each agent output and each part of
declared usage (Phase 2) takes one. The blocked time does not always add up: a decision request keeps its whole
interval, and the decision requests of two parts can cover the same instant, so the blocked time of the parts can add up
to more than the blocked time of the person (see Blocked time). Calendar time (Phase 2), the parallel ratio, and the
shares do not add up; the activity classes of the projects do not always add up (see Activity classes).

## Human time

Human signals are prompts, queued messages, interruptions, and decisions whose decision source is the person, from any
agent of any session of the person. A decision made by a configured rule is not a human signal, and neither is a prompt
of a session that a script, a schedule, or an orchestrator started (see [event-schema.md](event-schema.md)). A headless
prompt is the exception: no source shows whether a person or a script typed it, so the report parameter *headless
prompts* decides whether it is a human signal; the default is no. Measured human time of a person is the union of three
kinds of interval (ADR 0021):

- **signal gap**: two consecutive human signals of the person, from any of the sessions of the person, not more than
  the idle gap apart;
- **response interval**: from the last agent output or decision request of the main agent, or of a foreground
  subagent, of a session to the human signal of the same session that follows it, when not longer than the idle gap;
  an output of a background subagent starts no response interval, because the person does not watch it while it
  runs, and a subagent whose `subagent_mode` is absent, because the settle time completed a session without the event
  that links it, counts as a foreground subagent;
- **minimum attention**: an interval of the minimum attention time that ends at a human signal that ends no signal gap
  and no response interval.

The default idle gap is 10 minutes, and the default minimum attention time is 1 minute. The human signals of all
sessions, agent tools, and machines of the person form one stream, so a person who moves between parallel sessions stays
present, and an instant counts once. Signal gaps between sessions of different projects, and overlaps of their
intervals, go to projects through the split rule. Reports show the share of human signals of unknown invocation.

### Declared values

A manual entry with an interval has a start, an end, a project, an optional work item, and a note; like every interval
of a declared event, the interval includes its start instant and excludes its end instant. A manual entry is not a human
signal. The mode of an entry with an interval decides how it combines with measured human time:

- `overlapping`: the entry merges with measured human time by union, and its attribution applies to the whole interval,
  less the part that another manual entry in mode `overlapping` takes (see Attribution); where it overlaps measured
  human time of another project or work item, the report warns about the change;
- `additional`: the entry counts only where it does not overlap measured human time or another manual entry, and the
  report warns about every overlap it removed, also when another manual entry takes the time.

A manual entry without an interval (Phase 2; ADR 0034) declares a duration of one local day, its `day`, with a project,
an optional work item, and a note, and no start, end, or mode. It counts in full, in addition to measured human time and
to the other manual entries: its duration enters the measured human time with manual entries of its project, of its work
item, or of the unattributed time, and so the total human time of its day and the timesheet proposal. It has no
instants, so the report warns about no overlap, and it takes no part in activity classes or in the split rule, as a
timesheet entry does.

A timesheet entry declares the human time of one day for one project, with an optional work item, or for the
unattributed time of the day, which has no work item, with a duration and a note, and no start or end (ADR 0011). The
entries that the person confirms together for a day form one event, a timesheet confirmation, with at most one entry for
each project and work item (ADR 0014); a confirmation without entries declares a day without human time. For each day,
the latest timesheet confirmation that is not retracted gives all the timesheet entries of the day, and the earlier
confirmations do not count. A change of a day is a new confirmation, which names the latest confirmation of the day that
its machine has; a retraction of the latest confirmation brings back the one before it. The latest confirmation is the
one with the latest `timestamp`, and equal instants resolve by event key. When an earlier confirmation of the day that
is not retracted is not named by the latest one, directly or through the confirmations between them, two machines
confirmed the day without seeing each other, and the report warns. A retracted confirmation still carries the chain of
`replaces`: the confirmations between two are every confirmation of the day that the chain names, retracted or not. The
declared value of a project is the sum of its entries; an entry without a work item stays in the part of the project
that has no work item, and the ledger does not divide it among work items. A timesheet entry takes no part in activity
classes, in the split rule, or in the union with manual entries.

The ledger computes the timesheet proposal of a day; the person confirms or changes it, and only a timesheet
confirmation enters the store. The proposal has one entry for each project and work item whose measured human time with
manual entries in the day is not zero, and one for the unattributed time when that value is not zero. Each proposed
value is the measured human time with manual entries, after the split rule, rounded up to the timesheet granularity
(default 15 minutes): measured human time is a lower bound, so a proposal without a given total is never lower than it.
When the person gives the total human time of the day, the proposal divides that total by the shares of measured human
time with manual entries, in units of the timesheet granularity, with the largest-remainder method, so that the entries
add up to the total; a part of the total smaller than one unit goes to the entry with the largest remainder. Between
equal remainders, the entry of the unattributed time comes last, whatever its measured time, and the other entries come
by the larger measured human time with manual entries first, then by their project and work item identifiers as text,
the part of a project with no work item after its work items. The total can be lower than the measured human time: then
an entry can be lower than the measured human time of its project, and the report warns, as on every declared day, by
the comparison below. When the person gives the value of some entries and a total, the rest of the total divides among
the other entries in the same way; when no other entry exists, the rest becomes the entry of the unattributed time.
Agent time and the presence span appear next to the proposal as context, never as proposed values.

When the milliseconds of the parts of a day do not divide into whole seconds, the report divides the whole seconds of
each total among the parts with the largest-remainder method, ties in the order above, so that the parts add up to the
total in the JSON document. The rule holds for each value that the report shows by part: the measured human time, the
measured human time with manual entries, and the agent time of the person among the projects, the work items, and the
unattributed bucket. The blocked time of the parts does not always add up to the blocked time of the person (see
Quantities), and the activity classes divide by their own rule ([command-line.md](command-line.md) › Reports).

A day with a timesheet confirmation that is not retracted is a declared day (ADR 0014): the sum of the timesheet
entries of its latest confirmation is all the human time of the person in that day, and its measured human time and
manual entries are evidence. A day whose confirmations are all retracted is a measured day again.

Declared usage (Phase 2) gives agent time, token usage, or actual cost of work that no source recorded, such as a cloud
session, with its project or the unattributed bucket, an optional work item, and its agent tool. Its values appear in
their own quantities as declared values and take no part in activity classes; declared token usage with a model gets a
list-price cost like measured usage. Declared agent time is not bounded by the interval of the declared usage, because
the agent time of parallel agents adds up. Declared usage without an interval belongs to the local day of its
`timestamp`. Declared usage with an interval divides each of its values over the local days that the interval meets,
in proportion to the part of the interval in each day: the whole seconds of agent time, the whole tokens of each token
category, and a cost in units of 0.000001 divide with the largest-remainder method above, between equal remainders to
the earlier day, so the parts add up to the declared value, and the reports of any periods that together cover a
longer period add up to its report.

Reports show the state of each day, measured or declared, and for each project, work item, and the unattributed time
three values in separate columns: the measured human time after the split rule, without manual entries; the measured
human time with manual entries, which is the basis of the timesheet proposal; and the timesheet entry of a declared day.
Total human time of a declared day is the sum of its timesheet entries; total human time of a measured day is the union
of measured human time and the intervals of manual entries, plus the durations of the manual entries without an
interval. The report warns when the declared value of a project in a declared day, the sum of its timesheet entries, is
lower than its measured human time, also when the project has no entry; the comparison is for each project, never for
each work item and never for the unattributed time. The comparison, and the division of the proposal, use the values in
whole seconds that the report shows ([command-line.md](command-line.md) › Output). Measured human time is a lower bound:
no source sees thinking, discussion, or reading away from the tools.

## Agent time

An input to an agent is a prompt, a queued message, a tool result, or a notification. A turn starts at an input that
reaches an agent with no turn in progress. Tool results, queued messages, and notifications that arrive while a turn is
in progress continue it, so the execution of a tool is part of the turn. A tool result whose `call_id` names no tool
call among the events of its session, such as the result of a call that the store does not hold because it holds the
session from its middle, is an input like any other: it continues a turn in progress, and it starts a turn when none is
in progress. A turn ends at the last agent output before the agent waits, with no tool call pending, for a prompt or a
notification, at an interruption, or at the end of the session. A turn with no event for longer than the stale limit
(default 4 hours) ends at its last event. A subagent has its own turns, from its own events.

The agent time of an agent is the duration of its turns without two kinds of wait:

- its blocked time;
- the time in which it waits for its own subagents, which the subagents count as their own agent time.

A wait for a subagent is the interval from a tool call of the category `delegate` to its tool result; a background
subagent returns its tool result at once, so its wait is near zero. A `delegate` call that gets no tool result,
because the settle time completed the session without it, waits until the next event of its agent, an interruption,
or the last event of the session, as a decision request without a decision does (see Blocked time).

The agent time of a set of agents is the sum over the agents. The ratio of this sum to the union of the same intervals
is the parallel ratio: 1 when no two agents work at the same instant, and above 1 when they do. Declared agent time
(Phase 2) takes no part in it, because no agent time interval stands behind it. Reports of Phase 2 show declared agent
time beside the agent time of the person, of each project, and of each work item ([command-line.md](command-line.md) ›
JSON documents).

## Blocked time

Blocked time runs from a decision request to its decision: a permission request, a question to the person, or a plan
approval. It is a state of the agent and counts whether or not the person is present. A decision request that gets no
decision ends at the next event of its agent, at an interruption, or at the last event of the session. A permission that
a configured rule answers gives no decision request and no decision, so no blocked time. A permission request ends at
the instant of its tool result, so its blocked time includes the run time of the tool after the approval.

## Activity classes

Each instant of a person's day falls in exactly one activity class. The classes come from three unions: measured human
time with the intervals of manual entries, agent time, and blocked time.

| Class | Human time | Agent time | Blocked time |
|---|---|---|---|
| Person only | yes | no | any |
| Supervised | yes | yes | any |
| Unattended | no | yes | any |
| Blocked | no | no | yes |
| Idle | no | no | no |

The Blocked class is therefore blocked time with no person present and no agent working. An instant in which the person
is present and an agent is blocked is person only: the person is the one who must act. A manual entry without an
interval (Phase 2) has no instants and takes no part in the classes: on a day that holds one, the classes person only
and supervised add up to less than the human time with manual entries, by the durations of those entries.

A project, a work item, or the unattributed time has its own activity classes: they use its measured human time with
manual entries and the agent time and blocked time attributed to it, and they have no Idle class; as for the person, its
classes person only and supervised add up to its human time with manual entries, less the durations of its manual
entries without an interval. While the person works on one project and an agent works on another, the first project is
person only and the second is unattended. The classes of the projects therefore do not always add up to those of the
person, and reports say so: the person counts each instant once, over every project, while a project or a work item
counts an instant by its own human time, its own agent time, and its own blocked time. The agent time of one instant can
belong to several projects, and an instant where the person is present on one project while an agent of another works is
supervised for the person, person only for the first project, and unattended for the second. An instant of blocked time
of one project where the person is present on another is blocked for the first project and person only for the second
and for the person.

## Calendar time

Calendar time (Phase 2) of a work item is the number of local days from the local day of its first event of work to the
local day of its last event of work, both included. Beside it, reports show the active days of the work item — the local
days that hold at least one of its events of work — and its first and its last day. All three cover the whole history of
the work item in the store, not only the period of the report, so a late event extends calendar time, and the active
days show that it does. An event of work of a work item is an event attributed to it, from any source: human signals,
agent events, tool events, decisions, manual entries by the local days of their interval or by their day, timesheet
entries by their day, and declared usage by the local days of its interval or by the local day of its timestamp.
Annotations, estimates, retractions, and purges record bookkeeping, not work, and do not count. A notification is not
work either: the work that it starts counts from the events of the agent. A headless prompt is the exception: it is an
event of work when the report counts it as a human signal (see Human time).

## Estimates

An estimate (Phase 4) is an event that the person records with `declared add estimate` (ADR 0029). Every estimate of a
work item stays; the one that counts is the latest estimate that is not retracted and whose `timestamp` comes before the
first event of work of the work item (see Calendar time). An event of work that has no instant of its own counts from
the start of its interval or of its local day: a manual entry and declared usage with an interval from their `start`, a
timesheet entry, a manual entry without an interval, and declared usage without an interval from the start of their day.
An estimate whose `timestamp` equals the instant of the first event of work does not count and counts as after it for
the warning. When a work item holds at least one estimate that is not retracted and every one of them comes after its
first event of work, `report period` (Phase 2) warns when the period holds an active day of the work item; a work item
with no estimate that is not retracted, or with no event of work, warns not. The size class and the AI mode of an
estimate are forecasts on the scales that the actuals of Phase 4 share.

## Attribution

Each event is attributed to independent dimensions: person, machine, tool, model, project, and work item, and, from
Phase 2, provider and labels. A report is a grouping over a period. Identity rules resolve the project of each event at
report time from its repository identity, folder, branch, and date; by default one repository is one project (ADR 0009).
A project is a project identifier with a name (ADR 0019): by default the identifier is the repository identity, and the
name is the last part of its path, or the first 12 characters of a root-commit hash; a project identifier that is not a
repository identity is its own name; an entry of the person configuration gives another name. When two project
identifiers have the same default name, reports show as many parts of the path as make the names different; a name that
the person configuration gives to two project identifiers is a configuration error, and the report shows both
identifiers. Reports group by project identifier and show the name, and they warn about declared events whose project
identifier no identity rule, no entry of the person configuration, and no repository identity gives (ADR 0019). A work
item has a work item identifier and a name in the same way; without an entry of the person configuration, its name is
its identifier. Work items come from annotations and the other declared events, and, from Phase 2, from work-item rules,
which give an event the work item that they name or its branch, in the project that attribution gives the event
([configuration.md](configuration.md) › Matching; ADR 0033); a work item always belongs to one project. An event without
its own folder, branch, or repository identity takes those of the previous event of its session; events with the same
`timestamp` take them in the order of their event keys. Annotations override the derived attribution of a session or an
interval, the work item of a work-item rule included. An annotation that gives a work item and no project keeps the
project that attribution gives to the event; an annotation that gives a project and no work item also removes the work
item of earlier annotations and of a work-item rule, which belongs to the earlier project. When the event has no
project, the work item of an annotation does not apply: the event stays unattributed, and the report warns and names the
annotation. An interval annotation applies to the events whose `timestamp` is inside its interval. Where annotations
overlap, they apply in the order of their `timestamp` with these rules, and equal instants resolve by event key. Where
two manual entries of the same mode — `overlapping` or `additional` — overlap each other, the one with the latest
`timestamp` applies, and equal instants resolve by event key; between the two modes, the one in mode `overlapping`
applies. Events whose project cannot be resolved, also because of a configuration error
([configuration.md](configuration.md) › Matching), go to the unattributed bucket; an event with a project and no work
item stays in the part of its project that has no work item. Blocked time takes the attribution of its decision request.
Reports show the share of the human time and of the agent time of each project and work item that rests on an inferred
repository identity (ADR 0018).

Labels (Phase 2) attribute in the same way, key by key. An annotation, a manual entry, or declared usage can give
labels, each a label key of the allow-list of the person configuration with a text. The ledger checks a label against
the allow-list when a person writes the label: a label that the allow-list of a later report no longer holds keeps its
text and its group; a report that groups by a label key takes only a key of the allow-list, so a key that was removed
groups again after `config add label-key` adds it back. The allow-list of label keys is no part of the report record: it
changes no figure of a report, and its only effect on a report is whether a report that groups by a label key runs. The
labels of annotations apply as their projects do, in the order of their `timestamp`: for each label key, the latest
annotation that gives that key sets its text, and an annotation that does not give a key leaves the text of that key as
it was. A manual entry gives its labels to the human time that it attributes: in mode `overlapping` the whole interval,
also the measured human time in it; in mode `additional` only the time that it adds; without an interval, its duration.
It gives no label to agent time. A timesheet entry carries no label: on a declared day, the human time of the timesheet
entries stays in the group of no text, and a group with a text shows only the measured human time that carries its text,
without and with manual entries; its total human time and its declared human time are 0. Declared usage gives its labels
to its own values. In mode `overlapping`, a manual entry replaces, key by key, the labels that annotations give to that
human time; a key that it does not give keeps its text. A report that groups by a label key divides human time by the
split rule, agent time by the division of turns, blocked time by the text of its decision request, and cost output by
output, as it does for projects; the events and values with no text for that key form a group of their own, so the
groups add up to the totals.

The split rule gives each instant of measured human time to one human signal (ADR 0021). Each interval of human time
belongs to the human signal that ends it: a signal gap to its later signal, a response interval and a minimum attention
interval to their own signal. An instant that more than one interval contains belongs to the interval that ends first,
and intervals that end at the same instant resolve by the event key of their signal. The instant takes the project and
the work item of that human signal, so projects and work items need no separate split.

The agent time of a turn whose events resolve to more than one project or work item divides at its events: each part
between two consecutive events, without blocked time and waits for subagents, takes the attribution of the event that
ends it. The whole seconds of the agent time of the person then divide among these parts as the parts of a day do (see
Declared values).

Attributed parts and the unattributed bucket always add up to the measured human time of every period; on a measured day
their values with manual entries, and on a declared day their declared values, add up to the total human time of the
day: the per-project totals of a timesheet equal the daily total.

## Days and weeks

Data stays in UTC; days and weeks exist only in reports (ADR 0022). The time zone of a person at an instant comes from
the time-zone history of the person: a dated list of IANA time zones, each valid from an instant, in the person
configuration (see [configuration.md](configuration.md)). At setup the history holds the time zone of the operating
system; the person adds an entry for a journey or a move, and every report recomputes. The time zone belongs to the
person, not to the machine that runs an agent, an ingestion, or a report.

The local time of an instant comes from the time zone that is valid at that instant, and the instant belongs to the
local day of the latest date whose day start hour, valid on that date, is not after that local time. The day start hour
comes from a dated list in the person configuration, each hour valid from a local date; the first run writes 00:00. A
later hour, such as 04:00, keeps work after midnight on the day before. The day start hour is a fact of the person, not
a report parameter, so timesheet entries and every report use the same local days; a change starts on a date and leaves
earlier days as they were. Because each instant has exactly one local time, a day at a change of daylight saving has 23
or 25 hours, the day before a change of the day start hour is longer or shorter by the difference, and a journey changes
the length of the day in which it starts; a journey to the west across the start of a day can give that day two parts.
None of these needs another rule, and an interval of human time, agent time, or blocked time that crosses the start of a
day divides there. A local time that a command reads, such as the instant of a manual entry, is its first occurrence
when a change of daylight saving repeats it, and the first instant after the change when the change skips it.

Weeks come with the weekly reports of Phase 2. A week starts on the first day of the week, a report parameter that is
Monday by default, as in ISO 8601. A week is identified by the date of its first day; when the first day is Monday, a
`report period` whose period is one whole week, from Monday to Sunday, as `--week` gives it, also shows the ISO 8601
week, such as `2026-W01`. The rule applies to the whole report.

## Cost

Cost is computed from Phase 2. List-price cost uses the token usage, the request counts, and the price factors of each
agent output with the price table valid on its date, keyed by provider and model identifier (ADR 0007, ADR 0024). The
price table is layered: the shipped rows are its first layer, and a price, or the multiplier of one value of a price
factor, of a row of the person wins over the one of the shipped row with the same provider, model, `input_length_above`,
and token category, request type, or value of a price factor, in the interval in which the row of the person is valid
and when it has the currency of the shipped row; a row of the person in another currency replaces the whole shipped row
while it is valid ([configuration.md](configuration.md) › Format). The provider of a model comes from the provider table
by its exact identifier; the table follows the same layers, because the native log of a session names the model, not the
provider (ADR 0007). A token category, a request type, or a value of a price factor without a price makes the cost
unknown, never zero and never a guess; a token category with a count of 0 needs no price; the report warns
`model_without_price` for every model in use with no valid price and `model_without_provider` for every model identifier
with no provider.

A row of the price table holds, for one provider and one model from a local date, the price of each token category per
million tokens, the price of each request type per request, and a price multiplier for each value of a price factor that
it prices (ADR 0028). The list-price cost of an agent output is the sum, over its token categories, of the count times
the price of the category, times the price multipliers of the values of all its price factors, which multiply each
other; plus the sum, over its request types, of the count times the price of the type. A price factor of empty text
counts as absent. A value of a price factor without a multiplier in the row is a value without a price, so the shipped
rows give the multiplier 1 to each value that does not change the price, such as `standard`. A row can also hold a
threshold of input length: an agent output whose input length is above the threshold of one or more rows of its provider
and model that are valid on its date takes the row with the highest of those thresholds, and any other output takes the
row without one. A row with a threshold prices alone: a token category, a request type, or a value of a price factor
that it does not price has no price, also when the row without a threshold prices it. Declared token usage with a model
is priced by the row without a threshold, without request counts and price factors, valid on the local day of the part:
the day of its `timestamp` when it has no interval, and the local day of each part of its interval when it has one.

A shipped row is valid from the date on which a primary source shows its price in force: the date on which the page of
the provider was read, or an earlier date that the page itself states. Usage before that date has no price in a shipped
row, so its cost is unknown and the report names it, until the person adds a row of their own. Each release refreshes
the shipped rows in a dated note of `docs/research/` ([architecture.md](architecture.md) › Release).

Each agent output is paid by one cost source of the person configuration: the one whose provider is the provider of its
model, whose interval of local days holds the local day of the output, and whose agent tool, when the cost source names
one, is the agent tool of the output (ADR 0027). Declared usage with a model and without a cost is paid in the same way,
part by part, by the local day of each part; a cost that declared usage declares is its actual cost. When two cost
sources match an output, that is a configuration error, and the actual cost of the output is unknown; when none matches,
its actual cost is unknown too, and the report names, for each model, the number of those outputs and parts of declared
usage, and their first and last local day. The actual cost of a `metered` cost source is the list-price cost of the
outputs that it pays. An `imported` cost source matches as the others do; the actual cost of the outputs that it pays
is unknown, and the report warns `imported_cost_unknown`, which names the cost source (ADR 0013; the open point of
[configuration.md](configuration.md) › To be confirmed).

Actual cost of a `subscription` cost source divides the fee of each billing period over the measured and declared usage
that it pays in that period and whose list-price cost is known (ADR 0013). The billing periods of a subscription follow
each other forward and back from the renewal day of its cost source, or from its `from` day when it has none: each
starts on the day of the month of that day, or on the last day of a month that has no such day, and returns to that day
in a month that has it; each lasts until the next one starts; when the length of its billing periods is `year`, each
starts on the day and the month of that day, or on the last day of that month when the year has no such day, and returns
to that day when the year has it, and lasts until the next one starts
([billing-cycle-2026-11.md](../research/billing-cycle-2026-11.md)). The renewal day can come before or after `from`. The
first billing period of the cost source is the one that holds `from`; when it starts before `from`, its whole fee
divides over the usage that the cost source pays from `from` on. The last billing period of the cost source is the one
that holds `to`; when it ends after `to`, its whole fee divides over the usage that the cost source pays up to `to`.

Each billing period divides alone, in proportion to list-price cost: each agent output that the cost source pays in the
billing period, and each part of declared usage in one local day that it pays there, gets as its allocated cost the fee
of the billing period times its list-price cost, divided by the list-price cost of all the usage of known list-price
cost that the cost source pays in the billing period, in units of 0.000001 with the largest-remainder method over the
billing period, so, when that list-price cost totals more than 0, the allocated costs of a billing period add up to its
fee; between equal remainders, the allocated cost with the earlier instant comes first — the `timestamp` of an agent
output, the start of a part of declared usage inside its local day, or its `timestamp` when it has no interval — and
equal instants resolve by event key ([cost-precision-2026-11.md](../research/cost-precision-2026-11.md) › Analysis).
Those allocated costs are upper bounds (ADR 0013). An allocated cost carries the currency of the fee, whatever the
currency of the usage.

The allocated cost of usage without a price is unknown, never zero, and the report warns `model_without_price`; when no
usage of the billing period has a known list-price cost, every allocated cost of it is unknown. When the usage of known
list-price cost of a billing period totals 0 and the billing period has usage without a price, the allocated cost of
each part of the usage of known list-price cost is 0, the allocated costs of the usage without a price are unknown, and
no fee goes to the unattributed bucket. When the usage of one billing period has list-price costs in more than one
currency, every allocated cost of that billing period is unknown, and the report warns `billing_period_mixed_currency`.
A billing period with no usage, or only usage of known list-price cost 0, gives its whole fee to the unattributed
bucket, divided over the local days of the billing period that are inside the interval of the cost source, in units of
0.000001 with the largest-remainder method, between equal remainders to the earlier day, as declared usage divides: a
fee of 20.000000 over a billing period of 31 days from 15 December gives 10.967746 to 15–31 December and 9.032254 to
1–14 January. The allocated cost of a project or a work item in a report, and every other figure of allocated cost, adds
the allocated costs of its usage inside the period of the report, so the reports of any periods that together cover a
longer period add up to its report for every project. A billing period that has not ended at the instant of the report
gives provisional figures, and the report warns `billing_period_open`. Under its table of actual cost, the report states
that the unmeasured part of the fee is unknown and that the allocated cost of each project is an upper bound: a fixed
note, not a warning.

A figure of cost — the cost of a model, of a project, of a work item, of the unattributed bucket, or of the person — is
the sum of the costs and the allocated costs that it holds and that are known. It is unknown when it holds a cost or an
allocated cost that is unknown and none that is known above 0. Costs in different currencies do not combine: every row
of the price table carries its currency, and the report shows a total for each currency.

## Reproducibility

Every report records the report parameters, the rules, and the dated facts it used (idle gap, stale limit, minimum
attention time, headless prompts, timesheet granularity, language, and, from Phase 2, the first day of the week;
identity rules, category rules, work-item rules (Phase 2); time-zone history, day start hours; and, from Phase 2, price
tables, provider tables, and cost sources), the version of the ledger and of the time-zone database, and the state of
the store it read ([architecture.md](architecture.md) › Report record). A person freezes a report when they give it to
someone: the report keeps exactly the document that the person gives, and later reports of that period show their
differences against it, instead of replacing it; the rule of the frozen reports is in [command-line.md](command-line.md)
› Frozen reports.

## Uncertainty
Every command that shows the human time of a day — `report timesheet`, `report day`, and `timesheet show <day>`
([command-line.md](command-line.md) › Reports) — also shows, for a measured day, the human time with manual entries at
idle gaps of 5, 10, and 15 minutes and at the idle gap in use. Each manual entry with an interval combines with the
measured human time by its mode at each idle gap, and one without an interval (Phase 2) adds its duration at each. So
the reader sees how much the figure depends on the parameter.

## To be confirmed

- Whether reports show an upper bound of human time next to the measured lower bound, and how it is defined (for example
  signal gaps up to a longer idle gap, or the presence span with long breaks removed): measured human time covers a
  median of about 20 % of the presence span. To specify when the person has at least 20 declared days, the evidence
  that it needs.
- Whether human time extends after the last agent output of a session when no human signal follows, to cover the reading
  of that output, and by how much. To specify when the person has at least 20 declared days, the evidence that it
  needs.
- Whether a timesheet entry can carry labels that the person declares with it, so that a report that groups by a label
  key shows the declared human time of a day by text. To specify when the person has at least 20 declared days, the
  evidence that it needs.
- Work items and estimates: the size class of the actuals from size counters (ADR 0012) and from repositories, the rule
  for the AI mode of the actuals, the reference class of the estimator, how the ratio of declared to measured human time
  of a person enters the estimates (ADR 0011), and completion. To specify at the start of Phase 4.
- The token categories of other providers: the usage keys of a response when Claude Code uses the endpoint of another
  provider. To specify with a real sample.
- What an estimate must hold to enter a reference class: its values, and whether its work-item type, its size class, and
  its AI mode are required. To specify with the estimation method of Phase 4.
- How the fee of a billing period with no usage, or only usage of known list-price cost 0, divides over the local days
  of the billing period: Cost divides it "as declared usage divides", by an equal share for each local day or in
  proportion to the length of each day. The two readings differ on a local day of 23 or 25 hours, and the worked
  example fits both. To rule with the plan of Phase 2.
- Whether a model in use with no provider in the provider table gives both warnings, `model_without_provider` and
  `model_without_price`, or the first only: Cost warns `model_without_price` "for every model in use with no valid
  price", and [command-line.md](command-line.md) › JSON documents defines the warning by a missing price of a row.
  To rule with the plan of Phase 2.

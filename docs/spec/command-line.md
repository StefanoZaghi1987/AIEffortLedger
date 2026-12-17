# Command line

The commands with which a person, a scheduler, or a hook uses the ledger. Terms follow
[GLOSSARY.md](../../GLOSSARY.md); the command line and its JSON output are a stable contract (ADR 0005). A command with
one action is one word, such as `ingest`; a command that is one of several actions on one object is the noun of the
object, then the verb, such as `frozen show`; and a verb that writes one of several kinds names the kind next, such as
`config add time-zone` and `declared add manual-entry` (ADR 0032).

## Form

```text
ai-effort-ledger <command> [<subcommand>] [options]
```

Options of every command:

| Option | Meaning |
|---|---|
| `--store <folder>` | use another store folder for this command only ([configuration.md](configuration.md) › Layers); `setup --store` also makes it the store of the machine |
| `--json` | write the result as one JSON document |
| `--language en\|it` | language of the output: the report parameter `language`, `en` by default |

The language of the output takes its value as every report parameter does ([configuration.md](configuration.md) ›
Order): `--language`, then `[report] language` of the person configuration, then `en`. The help and the faults of the
command line — those of the parse and those of a value, which are found after the parse — take the language of the
command line alone, because no store is read for them. When the ledger gives no person configuration to read, because
none exists or because its file cannot be read, the output keeps the language of the command line, and a command that
needs the person configuration stops with its own error in it; `setup` creates the person configuration when none exists
and completes, and stops with its own error when its file cannot be read. `version` reads no configuration and always
takes the language of the command line.

Report parameters are options of the commands that compute figures: `--idle-gap`, `--minimum-attention`,
`--stale-limit`, `--headless-prompts yes|no`, and `--timesheet-granularity`; `--first-day-of-week` joins them in
Phase 2; an option overrides the person configuration for one command ([configuration.md](configuration.md) › Order).

`report timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase 2), which
chooses the output format ([GLOSSARY.md](../../GLOSSARY.md) › Output format); `text` is the value in use when the option
is absent; and `--format` with `--json` stops the command with arguments that do not go together, the exit code for
wrong use (see Exit codes).

Values in options:

- a duration uses the format of [configuration.md](configuration.md) › Format (`"1h30min"`), or `H:MM`;
- a day is `YYYY-MM-DD`, `today`, or `yesterday`, a local day of the person;
- an instant is `YYYY-MM-DDTHH:MM`, a local time of the person, or an RFC 3339 instant with an offset or `Z`; the
  `--from` of a time-zone entry is always an RFC 3339 instant;
- a project is its project identifier, or, when no identifier matches, the name that an entry of the person
  configuration gives to one project, or, when no entry gives that name, the name that a report shows for a project:
  the last part, or the last parts, of the path of one repository identity of the store, or the first 12 characters of
  the hash of one root commit; a name that two projects give or show stops the command with `ambiguous_name`, which
  names the option; a value that nothing resolves is the project identifier of the event, as the person wrote it, and
  the report warns `declared_project_unknown`; `-` is the unattributed time, which has no work item;
- a work item is its work item identifier, or, when no identifier matches, its name, among the work items of the project
  of the command when it names one; a name that two projects or two work items give stops the command with
  `ambiguous_name`, which names the option;
- the value of a timesheet entry is `<project>=<duration>`, or `<project>#<work item>=<duration>`;
- a month (Phase 2) is `YYYY-MM`, the local days of that month of the calendar;
- a decimal (Phase 2) is digits with an optional `.` and more digits, such as `12.50`, with at most six decimals for a
  fee and for a cost that declared usage declares, because their parts are in units of 0.000001; a currency is three
  capital letters `A`–`Z`, the form of an ISO 4217 code, which the ledger checks by its form only;
- a label (Phase 2) is `<label key>=<text>`, with a label key of the allow-list of the person configuration
  ([configuration.md](configuration.md) › Format); another key, or an empty text, stops the command with a wrong value;
- the token usage of declared usage (Phase 2) is `<token category>=<whole number>`;
- the first day of the week (Phase 2) is the name of a day in English or in Italian, with or without its accent, without
  regard to case (`monday`, `lunedì`); in JSON it is the ISO 8601 number of the day, 1 (Monday) to 7 (Sunday);
- an output format (Phase 2) is `text`, `markdown`, or `html`;
- a period and every range of days in an option includes both end days;
- a value of the form `<left>=<right>` splits at its first `=` when its right part is free text, such as the folder of
  `--native-logs` and the text of a label (Phase 2). It splits at its last `=` when its left part is free text, such as
  the project of a timesheet entry;
- a repeatable option that gives one value for each key stops the command with a wrong value, which names the option and
  the second value, when it gives one key twice: `--set` (its project and work item, after names resolve to
  identifiers), and, from Phase 2, `--label` (its label key), `--tokens` and `--token-price` (the token category),
  `--request-price` (the request type), and `--multiplier` (the price factor and its value). `--native-logs` and the
  `--key` of `purge` give lists, not keys: one agent tool can have two folders of native logs.

The standard output and the standard error of every command are UTF-8, strict on the output and with `backslashreplace`
on the error, so a redirected run never dies of an output character.

## Output

- **Standard output** holds the result: tables for a person, or the JSON document with `--json`.
- **Standard error** holds warnings and errors, one on each line, and the questions that `setup` and `purge` ask in
  the language of the output, whose answers the command reads from standard input, where an end of the input is no
  answer: warnings start with `warning:`; configuration errors and stop errors start with `error:`. With `--json`,
  warnings and configuration errors are also in the `warnings` and `configuration_errors` lists of the document, and
  a command that stops writes one envelope with `command`, `warnings`, `configuration_errors`, and `error` (`code`,
  `values`, `message`) instead of the document of the command, with no partial line before it (see JSON documents).
- **Durations** are `H:MM` in tables and whole seconds in JSON; a table shows whole minutes and leaves the seconds out,
  so it never shows more than the value; hours longer than a day keep their full count, such as `25:30`. The parts of a
  total add up to the total in the JSON document when the report divides the whole seconds of the total among them
  ([metrics.md](metrics.md) › Declared values); in a table they can add up to less, by less than one minute for each
  part. The blocked time of the parts does not always add up, because the decision requests of two parts can cover the
  same instant ([metrics.md](metrics.md) › Quantities).
- **Costs** (Phase 2) are decimal text with no exponent in JSON: a list-price cost is exact, and an allocated cost is a
  sum of allocated costs in units of 0.000001 ([metrics.md](metrics.md) › Cost). A table shows a cost with two decimal
  places, rounded half up, with a decimal point in English and a decimal comma in Italian, for every currency; the parts
  of a total in a table therefore need not add up to the total, as with durations. An unknown cost is `null` in JSON and
  `unknown` in a table. A figure that holds an unknown part is the sum of its known parts, and is unknown when that sum
  is 0.
- **Shares and the parallel ratio** are numbers in JSON (see JSON documents); a table shows them with two decimals, with
  a decimal point in English and a decimal comma in Italian, as a cost.
- **A report for a person** (Phase 2), the output of `report timesheet`, `report day`, `report period`, `timesheet
  show`, and `frozen show`, has three parts, in this order. The summary ([GLOSSARY.md](../../GLOSSARY.md) › Summary)
  gives the answer first (Phase 2). The tables are the evidence, one table for each family of quantities, with the
  figures of the person and of each holder (Phase 2). The method ([GLOSSARY.md](../../GLOSSARY.md) › Method) comes last
  (Phase 2): it holds the definition of each quantity at its first use, among them each activity class under its name of
  today; the sentence that human time and agent time are different quantities; the sensitivity of the human time to the
  idle gap ([metrics.md](metrics.md) › Uncertainty); the coverage of the report, that is the machines whose segments the
  report read and the sentence that work without a native log is not in the report; and what the report does not claim.
  The figures of the summary and of the method are those of the JSON document of the command (Phase 2): a figure that
  they name and the document does not hold is added to the document.
- In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts
  of the document, and the command writes none of them on standard error; in `text` the warnings and the configuration
  errors go to standard error, as the first bullet says, and the notes stay in the text.

A command asks a question only in `setup` and `purge`, and only when standard input is a terminal. An option gives
every answer, so a scheduler, a hook, or a script never waits for a person.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | the command completed |
| 1 | the command stopped with an error and wrote no partial line; events that it appended before the error stay, complete. For example: a configuration file that the ledger cannot read, an instant without a local day, a lock not available within 10 minutes, or a development version that may not write to the store ([architecture.md](architecture.md) › Runtime) |
| 2 | wrong use: no command, an argument missing, an argument not known, arguments that do not go together, a value in a wrong format, or an event of a kind that the command cannot act on |
| 3 | the command completed, but some figures are not complete: a configuration error, a model in use without a valid price or a model identifier without a provider (`model_without_price`, `model_without_provider`, Phase 2), a broken line in a segment, events of a newer schema version that the ledger reads in part, leaves out, or does not use ([event-schema.md](event-schema.md) › Encoding), held-back events of a day that its figures cover, events lost because a native log was deleted before ingestion or between the selection and the read, or a session that two folders of native logs of one agent tool hold in copies that differ (`session_copies_differ`); the last two set exit code 3 for the command whose ingestion finds them, also the first ingestion of `setup` |

A warning that leaves no figure incomplete keeps the exit code 0, such as an unknown tool name, a declared value lower
than the measured value, two timesheet confirmations of a day from two machines, two identical copies of a session in
two launch folders or two folders of native logs of one agent tool (`ambiguous_session_folder`), a billing period that
has not ended (`billing_period_open`, Phase 2), whose provisional figures are complete and which the JSON document marks
`provisional`, a key of the person configuration that the version does not know (`configuration_entry_unknown`, Phase
2), an entry that a machine of the store cannot read (`machine_cannot_read_entry`, Phase 2). Three warnings of actual
cost leave a figure unknown and keep the exit code 0: an agent output that no cost source pays
(`output_without_cost_source`, Phase 2), a billing period whose usage has list-price costs in more than one currency
(`billing_period_mixed_currency`, Phase 2), and an agent output that an imported cost source pays
(`imported_cost_unknown`, Phase 2). The actual cost depends on the cost sources that the person configures: a person who
configures none does not read the exit code 3 on every report. `timesheet confirm` also keeps the exit code 0 when it
warns about held-back events of the day, because its entries are the declaration of the person. `config show`, which
computes no figures, completes with exit code 0 also when it shows configuration errors.

A stop error has a code, values, and one line of text in the output language; with `--json` the envelope carries
them in `error` (see Output). A value that holds a list, such as `arguments`, is a list in the JSON document and its
items joined by `, ` in the line. The stop errors of the ledger:

| Code | Values | Exit code |
|---|---|---|
| `lock_unavailable` | `path` | 1 |
| `scheduler_failed` | `program`, `exit_code` | 1 |
| `installed_command_not_found` | `program` | 1 |
| `detach_failed` (Phase 3) | `program`, `error` | 1 |
| `configuration_unreadable` | `path`, `line` | 1 |
| `setup_required` | — | 1 |
| `no_local_day` | `instant` | 1 |
| `dated_fact_conflict` | `first`, `second` | 1 |
| `time_zone_missing` | — | 1 |
| `development_version` | — | 1 |
| `index_busy` | — | 1 |
| `target_not_found` | `target` | 1 |
| `frozen_other_machine` | `id`, `machine`, `machine_label` (when the store holds one) | 1 |
| `frozen_report_unreadable` | `path` | 1 |
| `frozen_command_unknown` | `id`, `command` | 1 |
| `ambiguous_session` | `session_id`, `tools` | 1 |
| `ambiguous_name` | `option`, `name`, `identifiers` | 1 |
| `day_after_today` | `day` | 1 |
| `set_above_total` | — | 1 |
| `no_command` | — | 2 |
| `missing_argument` | `command`, `arguments` | 2 |
| `unknown_argument` | `command`, `arguments` | 2 |
| `conflicting_arguments` | `command`, `arguments` | 2 |
| `wrong_value` | `key`, `value` | 2 |
| `wrong_kind` | `command`, `event_uid`, `kind` | 2 |

`scheduler_failed` is the stop form in `schedule create` and `schedule remove`; in `setup` the same event is the
warning `scheduler_failed` (see JSON documents). `installed_command_not_found` is the stop form in `schedule create`
when the ledger finds no absolute path of the installed command, before it runs the scheduler, in `schedule show`
where only cron exists, because its only output there is the line to add, which needs that path, and in
`ingest --detach`; its `program` is the word of the command that the ledger has; in `setup` the same event is the
warning `installed_command_not_found`.

## Commands

| Command | Use |
|---|---|
| `sessions <day>` | list the sessions of a local day: identifier, agent tool, start and end (its first and last event in the day), folder, branch (of its last event in the day), and, on one line for each project and work item of the session, the human time that the split rule gives to its human signals and its agent time |
| `timesheet show <day>` | show the timesheet proposal of a measured day, or the timesheet entries of a declared day, with the measured values next to them |
| `timesheet confirm <day>` with `--total <duration>`, `--set <value of a timesheet entry>` (repeatable), `--note <text>`, and the report parameters (see Form) | write a timesheet confirmation (see Timesheet) |
| `timesheet retract <day>` | retract the latest timesheet confirmation of the day |
| `declared add annotation [--tool <agent tool>] --session <id> \| --from <instant> --to <instant>` with at least one of `--project`, `--work-item`, and `--label <label>` (repeatable; Phase 2), and an optional `--note` | write an annotation; `--session` takes the identifier that `sessions` shows, and `--tool` names the agent tool when two of them hold the same identifier; a work item without `--project` belongs to the project that attribution gives to the event ([metrics.md](metrics.md) › Attribution) |
| `declared add manual-entry --from <instant> --to <instant> [--project <project>] --mode overlapping\|additional`, or `declared add manual-entry --day <day> --duration <duration> [--project <project>]` (Phase 2), with `--work-item`, `--label <label>` (repeatable; Phase 2), `--note`; without `--project`, or with `--project -`, the entry declares the unattributed time; `--work-item` without `--project`, or with `--project -`, stops the command with a missing argument that names `--project` | write a manual entry: the first form an entry with an interval, the second an entry without an interval that declares that duration of that local day ([metrics.md](metrics.md) › Declared values); `--day` without `--duration`, or `--duration` without `--day`, stops the command with a missing argument, `--day` or `--duration` with `--from`, `--to`, or `--mode` stops it with arguments that do not go together, and neither form stops it with a missing argument that names the arguments of the first form; arguments that do not go together are checked before a missing argument; a `--duration` of zero, or longer than its local day, stops it with a wrong value that names `--duration`, and a `--day` after today with `day_after_today` |
| `declared add usage --project <project> --tool <agent tool>` with `--work-item`, `--from <instant> --to <instant>` or `--day <day>`, `--duration <duration>`, `--model <model identifier>`, `--tokens <token usage>` (repeatable; only with `--model`), `--cost <decimal> --currency <currency>`, `--label <label>` (repeatable), and `--note`, and at least one of `--duration`, `--tokens`, and `--cost` (Phase 2) | write declared usage; `--tokens` without `--model`, and `--cost` or `--currency` without the other, stop the command with a wrong value; `--day` gives the interval from the start of that local day to the start of the next one, and without an interval the usage belongs to the local day of its writing ([metrics.md](metrics.md) › Declared values); with `--project -`, the usage belongs to the unattributed bucket, and `--work-item` with `--project -` stops the command with a missing argument that names `--project` |
| `declared list <day>` | list the manual entries with an interval, annotations, declared usage (Phase 2), and retractions whose `timestamp` is in that local day, and the timesheet confirmations and the manual entries without an interval (Phase 2) whose `day` is that day, with their `event_uid`; declared usage stays under the day of its writing, also when `--day` gives its interval |
| `declared retract <event_uid>` | write a retraction of a manual entry, an annotation, a timesheet confirmation, declared usage (Phase 2), or a retraction, by the `event_uid` that `declared list` shows; a retraction of a retraction brings the event back; an `event_uid` of another kind, such as a purge, stops the command with the exit code for wrong use |
| `report timesheet --from <day> --to <day>` with `--freeze`, `--note`, and `--format` (Phase 2) | the daily timesheet of a period (see Reports); with `--freeze`, also keep it as a frozen report (see Frozen reports) |
| `report day <day>` with `--freeze`, `--note`, and `--format` (Phase 2) | human time, agent time and its parallel ratio, blocked time, and activity classes of a day, for the person, each project, and each work item; with `--freeze`, also keep it as a frozen report |
| `report period --from <day> --to <day> \| --week <day> \| --month <month>` with `--by-label <label key>`, `--freeze`, `--note`, and `--format` (Phase 2) | the totals of a period for the person, each project, and each work item (see Reports); `--by-label` takes a label key of the allow-list of the person configuration as it is now, and another key stops the command with a wrong value; `--week` gives the week that holds the day, from the first day of the week; with `--freeze`, also keep it as a frozen report |
| `frozen list`, `frozen show <id>` with `--format` (Phase 2), `frozen remove <id>` | list the frozen reports; show one with its differences against a report of now; remove one (see Frozen reports) |
| `config show` | show the value of each parameter and dated fact with the layer that gives it, and every configuration error that the person configuration gives alone; a rule conflict needs an event that the two rules match, so the reports show it |
| `config add <entry> <options>` | append an entry to the person configuration (see Configuration entries) |
| `ingest` with `--detach` | run an ingestion; show the number of new events of each folder of native logs; with `--detach` (Phase 3), start a copy of the command without `--detach` that is fully detached with the means of the standard library — a new process session on macOS and Linux, a detached process without a console on Windows, started through the GUI launcher when it is beside the command — with the machine-local data folder as its working folder, and return at once, showing that the ingestion runs in the background; with `--detach`, the JSON document of the command and that of its copy go to the file `last_detached.json` of the folder of the store in the machine-local data folder, each in place of the last; a copy that the operating system refuses to start stops the command with exit code 1 and names the error; the command checks, before it starts the copy, what every command that writes checks, so a machine without setup or a development version stops with `setup_required` or `development_version` and no copy starts; a machine where the ledger finds no absolute path of the installed command stops with `installed_command_not_found` and no copy starts; the copy takes the lock as every ingestion does, and the hook of the plugin runs it ([ingestion.md](ingestion.md) › Frequency) |
| `setup` | prepare the ledger on a machine (see Setup) |
| `schedule show\|create\|remove` | show, create (with `--time <HH:MM>` in the local time of the operating system, default 12:00), or remove the scheduled ingestion ([ingestion.md](ingestion.md) › Frequency); `schedule create` replaces an entry of the ledger that already exists, and `schedule remove` without an entry completes with the warning `no_schedule_entry`; where only cron exists, `schedule show` shows the line to add to the table of cron, and stops with the code of a wrong value for an install folder that cron cannot carry, `schedule create` shows the line as `schedule show` does and creates nothing, and `schedule remove` completes with the warning `no_schedule_entry` ([ingestion.md](ingestion.md) › Frequency); a store folder with a word that the scheduler of the operating system cannot carry makes `schedule create` stop with the code of a wrong value; when the ledger finds no absolute path of the installed command, `schedule create` stops with `installed_command_not_found`, and so does `schedule show` where only cron exists (see Exit codes); when the scheduler of the operating system ends with an error, `schedule create` and `schedule remove` stop with exit code 1 and name the scheduler program and its exit code |
| `machine label <text>` | change the label of the machine in its store metadata; a blank `<text>` stops the command with the exit code for wrong use |
| `purge` (see Purge) | remove events from the store |
| `index rebuild` | build the local index again from the segments |
| `version` | show the version of the ledger and of `tzdata` |
| `--help`, `<command> --help` | show the commands, or the options of one command |

`declared add usage` and `declared add manual-entry --day` (Phase 2) warn nothing for a machine of the store whose
ledger does not use their event: that machine does not stop, and its reports warn `newer_schema_version`
([event-schema.md](event-schema.md) › Encoding).

`schedule show` and step 6 of `setup` ask the Task Scheduler on Windows for the entry, and on macOS and Linux read the
files that `setup` or `schedule create` wrote: the plist of the launchd agent, and the timer and the service of the
systemd user timer. A file that is absent, that cannot be read, or that holds no complete entry of the ledger is no
entry; where only cron exists, the ledger holds no entry.

A command that names a target that the store does not hold — `declared add annotation --session`, `declared retract`,
`timesheet retract`, `frozen show`, and `frozen remove` — stops with exit code 1 and names the target; `declared add
annotation --session` without `--tool` does the same when two agent tools hold the identifier.

An interval whose start does not come before its end stops `declared add annotation`, `declared add manual-entry`, and
`declared add usage` with a wrong value that names `--to`; a period of `--from <day> --to <day>` whose first day comes
after its last day stops `report timesheet` and `report period` in the same way.

The help is 96 columns wide, whatever the terminal, and lists the commands in the order of the table above, the daily
ones first. The usage of a command starts with the name of the program and the words of the command; when it does not
fit on one line, the next lines start under the first part, and a line breaks between two parts, never inside one. A
part is an option, with its value when it takes one, a positional value, or one of the options that the usage joins with
`|`; the options come before the positional values. The usage of `--help` is the form above.

## Setup

`setup` runs these steps in this order. It can run again at any time: it changes only what its options or answers
change.

1. Machine configuration: create the machine identifier when there is none, or a new one when the installation
   identifier changed ([ingestion.md](ingestion.md) › Store); add the folders of native logs that each agent tool
   uses on the machine ([claude-code-adapter.md](claude-code-adapter.md) › Native logs), also the one that
   `CLAUDE_CONFIG_DIR` gives at setup, and the folders of `--native-logs <agent tool>=<folder>`; a folder already
   recorded stays, also one that the person added.
2. Store folder: the default folder, or the folder of `--store`, which `setup` writes in the machine configuration as an
   absolute path, resolved when the word of the command line is not one.
3. Person configuration: when the store folder has none, create it ([configuration.md](configuration.md) › Writes) and
   show its entries and the file in which the person changes them.
4. Machine label: the value of `--label`, or the answer of the person; written in the store metadata. When standard
   input is not a terminal and `--label` is absent or blank, setup writes no label; the command `machine label` sets it
   later.
5. Retention: show the retention period of each agent tool and the advice of [ingestion.md](ingestion.md) › Frequency.
6. Scheduled ingestion: show the scheduler entry, a daily ingestion at the time of `--time` (default 12:00), and
   create it only with `--schedule yes` or the consent of the person ([ingestion.md](ingestion.md) › Frequency). A
   store folder with a word that the scheduler of the operating system cannot carry stops setup with the code of a
   wrong value, which names the folder and the machine configuration file to fix, before the entry is created. A
   version with a development mark shows the entry and never creates it, because the scheduler does not pass the
   variable that lets such a version write; `schedule create` stops with exit code 1 for such a version. When the
   scheduler ends with an error, setup warns (`scheduler_failed`) and goes on with step 7; when the ledger finds no
   absolute path of the installed command, setup warns (`installed_command_not_found`), creates no entry, and goes on
   with step 7. Where only cron exists, setup shows the line to add to the table of cron and creates nothing, or, when
   the ledger finds no absolute path of the installed command, gives `cron_line` `null` with the warning; an install
   folder that cron cannot carry stops setup with the code of a wrong value that names the install folder
   ([ingestion.md](ingestion.md) › Frequency).
7. First ingestion: run `ingest`.

From the release that ends Phase 2, which ships the plugin (Phase 3), step 6 also shows the two commands of Claude Code
that add the marketplace of the repository, without a tag, because its default branch pins the latest release
([architecture.md](architecture.md) › Release), and install the plugin of the ledger, which `claude plugin update` then
moves from release to release; and it shows the absolute path of the installed command, which the person gives to the
plugin option `ledger_command` when the `PATH` of Claude Code does not hold the command ([ingestion.md](ingestion.md) ›
Frequency). The person runs them: the ledger never writes the settings of Claude Code, as it never writes the table of
cron.

Every other command except `version` and `--help` stops with exit code 1, and asks for `setup`, when the machine has no
machine configuration or the store folder has no person configuration.

## Configuration entries

`config add` appends one entry with the keys of [configuration.md](configuration.md) › Format as options. The name of an
entry on the command line is the name of its table with each underscore as a hyphen: `time-zone` is `[[time_zone]]`. It
warns `machine_cannot_read_entry` (Phase 2) for each machine of the store whose ledger cannot accept the entry
([configuration.md](configuration.md) › Format).

| Entry | Options |
|---|---|
| `time-zone` | `--zone <IANA time zone> --from <instant>` |
| `day-start` | `--hour <HH:MM> --from <day>` |
| `project` | `--id <project identifier> --name <name>` |
| `work-item` | `--project <project identifier> --id <work item identifier> --name <name>` |
| `identity-rule` | `--project <project identifier>` and at least one of `--repository`, `--folder`, `--branch`, `--from`, `--to` |
| `category-rule` | `--tool <pattern> --category <tool category>` |
| `work-item-rule` (Phase 2) | at least one of `--repository`, `--folder`, `--branch`, `--from`, `--to`, and an optional `--work-item <work item identifier>`; without `--work-item`, the rule gives the branch of the event ([configuration.md](configuration.md) › Matching) |
| `label-key` (Phase 2) | `--key <label key>`; a key that holds `=` stops the command with a wrong value |
| `cost-source` (Phase 2) | `--name <name> --type <subscription\|metered> --provider <provider> --from <day>`, an optional `--to <day>` and `--tool <agent tool>`, and, for `--type subscription`, also `--fee <decimal> --currency <currency> --billing-period <month\|year>` and an optional `--renewal-day <day>`; a `metered` cost source takes none of those four. The command does not take the type `imported` while its keys are open ([configuration.md](configuration.md) › To be confirmed) |
| `price` (Phase 2) | `--provider <provider> --model <model identifier> --currency <currency> --from <day>`, an optional `--input-length-above <whole number>`, and at least one of `--token-price <token category>=<decimal>`, `--request-price <request type>=<decimal>`, and `--multiplier <price factor>=<value>:<decimal>`, each repeatable: a `--token-price` gives the price of a token category per million tokens, in `tokens`; a `--request-price` the price of a request type per request, in `requests`; and a `--multiplier` the price multiplier of one value of a price factor, whose decimal follows the last `:`, in `price_factors` (ADR 0028) |
| `model-provider` (Phase 2) | `--model <model identifier> --provider <provider> --from <day>` |

## Timesheet

`timesheet confirm <day>` without options confirms the timesheet proposal of a measured day, or the timesheet entries of
a declared day, as `timesheet show <day>` shows them. `--set` gives the value of one entry; the other entries keep their
values, and an entry of zero is left out of the confirmation. `--total` gives the total human time of the day, which
divides among the entries that `--set` does not give ([metrics.md](metrics.md) › Declared values). The command writes
one timesheet confirmation with all the entries of the day, shows them, and warns about each project whose declared
value is lower than its measured human time ([metrics.md](metrics.md) › Declared values). A new confirmation of the same
day replaces the earlier one as a whole, and names, in `replaces`, the latest confirmation of the day that the machine
has. `--set` can name a project or a work item that the proposal does not hold. `--note` gives its text to every entry.
When the values of `--set` are more than `--total`, or the day is after today, the command stops with exit code 1. The
command warns when the machine holds back events of the day that are not complete yet. The command warns when
the confirmation that it replaces has a later `timestamp` than the instant of the machine, because the clocks of two
machines differ and the latest confirmation is the one with the latest `timestamp`.

## Purge

```text
ai-effort-ledger purge (--key <key>... | --writer-version-below <version> [--source <source>])
                       --reason content|correction|forget [--corrected-version <version>] [--yes]
```

A `--key` is the event key as its JSON object, such as `{"source":"ledger","event_uid":"…"}`, or, for a key of the
source `ledger`, its `event_uid` alone. The command shows the keys that it removes and warns about the keys whose source
no longer exists ([event-schema.md](event-schema.md) › Keys and invariants). It writes the purge only with `--yes` or
the consent of the person. `--corrected-version` is not accepted with `--reason forget` (ADR 0015). A `--key` whose
event is a purge stops the command with the exit code for wrong use: a purge cannot be undone, because the copies that
it removed do not come back. A selection by writer version holds no purge event. A selection by writer version that
holds no key writes nothing and asks nothing: the command completes with the warning `no_key_selected`.

After it writes the purge, the command removes the copies that the purge blocks from the segments of its own machine,
as step 10 of an ingestion does ([architecture.md](architecture.md) › Data flow); every other machine removes its own
copies at its next ingestion.

## Reports

`report timesheet` shows, for each local day of the period, the state of the day (measured or declared), the total human
time of the day, and, for each project and work item and for the unattributed time, three values: the measured human
time, the measured human time with manual entries, and the declared value of a declared day ([metrics.md](metrics.md) ›
Declared values). A day shows a row for each project, work item, and the unattributed time that holds a value in that
day: the unattributed time last, the other rows by the larger measured human time with manual entries first, then by the
identifiers of their project and of their work item as text, the part of a project with no work item after its work
items — the order in which the division of a total ranks them ([metrics.md](metrics.md) › Declared values); the JSON
document lists them in the same order. The totals row of a day shows the measured human time of the day, its measured
human time with manual entries, and its total human time, which is the declared total on a declared day; in `timesheet
show <day>` it also shows the sum of the proposed values, which is what `timesheet confirm` without options writes.
Every command that shows the human time of a day — `report timesheet`, `report day`, `timesheet show <day>` — also shows
the share of human signals of unknown invocation and, for a measured day, the human time at idle gaps of 5, 10, and 15
minutes and at the idle gap in use ([metrics.md](metrics.md) › Uncertainty); each project and work item shows the share
of its human time and of its agent time that rests on an inferred repository identity. The command writes its warnings
and configuration errors before it writes the table. The summary of `report timesheet` (Phase 2) gives the period, the
number of its measured days and of its declared days, and the human time of the period, which is that of its days added
up, as `report period` gives it.

`report day` shows, for the person, for each project, and for each work item, the measured human time with manual
entries, on a measured day and on a declared day alike: on a measured day it is the human time of the day, and on a
declared day the evidence behind its timesheet entries ([metrics.md](metrics.md) › Declared values). On a declared day
it also shows the declared value: the total of the day for the person, the sum of the entries of each project, and the
sum of the entries with each work item; its text then labels the column of the evidence "With manual entries", and on a
measured day "Human time". Each work item shows its project. The projects come in the order of their identifiers as
text, the unattributed time last, and the work items in the order of the rows of `report timesheet`; the JSON document
lists them in the same order. The activity classes of the person, of each project, and of each work item come from that
human time, so the classes of the projects do not always add up to those of the person, which the text of `report day`
says ([metrics.md](metrics.md) › Activity classes). In the JSON document, the classes person only and supervised of the
person, of each project, and of each work item add up to its `human_time`, less the durations of its manual entries
without an interval (Phase 2; [metrics.md](metrics.md) › Activity classes), which the text of `report day` says on a day
that holds one, and the five classes of the person add up to the length of its day. When the milliseconds do not divide
into whole seconds, the report divides the whole seconds of that human time, less those durations, between supervised
and person only, and for the person the whole seconds that remain of the day among unattended, blocked, and idle, with
the largest-remainder method ([metrics.md](metrics.md) › Declared values), between equal remainders to the class that
comes first in the table of the activity classes; the unattended and the blocked of a project or work item are rounded
each alone. The summary of `report day` (Phase 2) gives the day, its state, the total human time of the person, the
measured human time with manual entries, the agent time of the day with its parallel ratio, and the blocked time.

Beside the agent time of the person, of each project, and of each work item, `report day` shows its parallel ratio
([metrics.md](metrics.md) › Agent time), and `timesheet show <day>` shows the parallel ratio of the day beside its
agent time; the text shows it with two decimals, and no value where the holder has no agent time. The summary of
`timesheet show <day>` (Phase 2) gives the day, the state of the day, the total human time of the day, and the sum of
the proposed values.

`report period` (Phase 2) shows the totals of its period for the person, for each project, for each work item with its
project, and for the unattributed bucket: the human time of the days of the period added up, as `report timesheet` gives
it for each day — the measured human time, the measured human time with manual entries, the declared value of the
declared days, and the total human time; the agent time with its parallel ratio, and the declared agent time; the
blocked time; the activity classes; for each work item, its calendar time, its active days, and its first and its last
day ([metrics.md](metrics.md) › Calendar time); for each model, the token usage of each token category, measured and
declared; the list-price cost of each model and currency, with a total for each currency; the actual cost of each cost
source and currency, with a total for each currency, which for a project or a work item is its allocated cost of a
subscription or the cost of its outputs that a metered cost source pays ([metrics.md](metrics.md) › Cost); and the share
of the human time and of the agent time that rests on an inferred repository identity, and the share of human signals of
unknown invocation. When the first day of the week is Monday and the period is one whole week, from Monday to Sunday, as
`--week` gives it, it also shows the ISO 8601 week, such as `2026-W01`. The summary of `report period` (Phase 2) gives
the period and, for the person, each figure that the report computes for the person, as its tables show it.

The text of `report period` is built from tables, one for each family of quantities, and each table has a row for the
person, then a row for each project, then a row for each work item with its project, and the unattributed bucket last;
the rows of one kind come in the order of Unicode code points of the keys that name them — the project identifier, for a
work item the project identifier and then the work item identifier, the model and then the currency, the cost source and
then the currency, or the currency — with an absent key (`null` in JSON) last, and the lists of the JSON document hold
the same order: effort (human time, agent time, parallel ratio, blocked time), activity classes, calendar time (work
items only), token usage (a row for each model, a column for each token category), list-price cost (a row for each model
and currency, and, on the row of the person, a total for each currency, never one across currencies), actual cost (a row
for each cost source and currency, and, on the row of the person, a total for each currency, with a fixed note under it
that the unmeasured part of the fee is unknown and that the allocated cost of each project is an upper bound), and the
shares on an inferred repository identity, with the share of human signals of unknown invocation on the row of the
person. Human time shows its four columns: the measured human time, the measured human time with manual entries, the
declared value of the declared days, and the total human time (`measured`, `with_manual_entries`, `declared`, and
`total` in JSON). Agent time, token usage, and list-price cost — the other quantities with declared values — show three
columns: the measured value, the value with the declared values, and the declared value; the JSON document holds two of
the three, and the text derives the third — agent time as `agent_time`, the value with the declared values, and
`declared_agent_time`, so the measured value is their difference; token usage and list-price cost as `measured` and
`declared`, so the value with the declared values is their sum. The actual cost that declared usage declares is a row of
the table of actual cost with no cost source, not a column. A cost that a missing price or a missing cost source leaves
unknown shows `unknown`, never `0`. With `--by-label <label key>`, the report groups by the texts of that key
([metrics.md](metrics.md) › Attribution): the tables of effort, token usage, list-price cost, and actual cost gain a
first column with the text, a group for each text, in the order of the texts in Unicode code points, and the group of no
text last, and the groups add up to the totals of the report. The text column of the group of no text shows `No text` in
English and `Senza testo` in Italian.

A report of a period that a frozen report holds also shows the difference against the frozen figures — for each day,
project, and work item, and, in `report period`, for the totals of the period — and the report parameters, rules, and
dated facts that changed (see Frozen reports). Only `report timesheet`, `report day`, and `report period` show the
differences; `timesheet show <day>` shows the proposal and the entries of the day and no differences.

In Italian, the titles, the states, and the warnings use the Italian terms of [GLOSSARY.md](../../GLOSSARY.md);
project names, work items, and notes stay as the person wrote them.

## Frozen reports

A report command with `--freeze` writes its result and keeps its document as a frozen report: its JSON document, report
record included, also when the output is text, but without the differences against other frozen reports, which every
later report computes again. It writes the file `frozen/<machine>/<id>.json` of the store folder
([ingestion.md](ingestion.md) › Store), with a random UUID as `<id>`, and shows the identifier; the file is a JSON
object that holds that document unchanged as `document`, `--note` as `note`, and the instant of the freeze as
`frozen_at`. A later report of the same period computes with the current report parameters, rules, and dated facts, and
shows the differences against the frozen figures and the report parameters, rules, and dated facts that differ between
the two report records; where frozen reports overlap, it compares each day with the latest frozen report that holds that
day: the one with the latest `frozen_at`, then the identifier as text. When the latest frozen report is of another
command, the report compares only on the figures that both documents hold under the same name, and `changed` always;
between two reports of one command, a figure that only one of them holds is a difference too, except a figure that the
version of the ledger of the frozen report does not compute. A `report period` holds no figures by day, so it compares
only with the latest frozen `report period` of the same first and last day, and a report of another command does not
compare with a frozen `report period`. `frozen show` of a frozen `report period` computes the report of now on the
`from` and the `to` of its document, grouped by its `label_key` when the allow-list still holds that key; otherwise it
stops with a wrong value that names `label_key` and the key. The summary of `frozen show` (Phase 2) is that of the
frozen report, beside its differences against a report of now. The differences of a work item are keyed by its project
and its identifier; a work item of a frozen report that holds no `project` matches the work item of now with the same
identifier when only one project holds that identifier in that day. `changed` also shows the version of the ledger when
the two report records differ in it, and leaves out the language, which changes no figure. `changed` compares only the
members that both report records hold: a member that the report record of an earlier version does not hold, such as the
first day of the week in a frozen report of 0.1.1, is not a change. `frozen remove <id>` deletes the file of a frozen
report. The identifier of a frozen report is one file name below the frozen folder of a machine — text that holds no `/`
and no `\` and is neither empty nor `.` nor `..` — so a word of another shape stops `frozen remove` as a wrong value.
Only the machine that wrote the file removes it, because each file of the store has one writer; on another machine the
command stops with exit code 1 and names the machine that wrote it. A frozen report of a machine that no longer exists
stays: no command removes it, and the person deletes its file, `frozen/<machine>/<id>.json` of the store folder, by
hand. A file of a frozen report that the ledger cannot read as one stops every command that reads the frozen reports
with exit code 1 and names the file; `frozen remove` reads no file, so it removes such a file too. `frozen show` stops
with exit code 1 when the frozen report is of a command that the version of the ledger does not know. A version reads as
one the frozen report of a command that it does not know, such as `report period` for versions 0.1.0 and 0.1.1, while
each key of the document whose name it knows — `person`, `projects`, `work_items`, and `record` among them — has the
kind that it gives to that key, and while the document holds neither `differences` nor `changed`. A version that adds a
command keeps both conditions.

## JSON documents

With `--json`, every command writes one JSON object with `command` (the words of the command before its options and
values, such as `report timesheet` or `declared add manual-entry`), `warnings`, and `configuration_errors`. Each warning
and each configuration error is an object with `code`, a stable name such as `lost_events`; `values`, an object with the
values that it names, never translated; and `message`, its text in the language of the output. Every warning and every
configuration error has a code: a stable name in lower case with underscores, the same in every version and every
language; the codes are part of the contract, the program holds an English and an Italian text for each, and the codes
of Phase 1 are:

| Code | Condition |
|---|---|
| `lost_events` | the ingestion finds that native logs were deleted before it read them |
| `broken_line` | a line of a segment is not a valid event |
| `newer_schema_version` | events of a newer schema version exist among the events of the report; kinds and values that the ledger does not know are left out |
| `unknown_tool_name` | a tool name is in no table of its adapter and no category rule matches it |
| `unknown_entrypoint` | an entrypoint value maps to no invocation |
| `unknown_record_type` | a record type of a native log is not known, or a record of a known type has a structure that the adapter does not know; it gives no event |
| `invalid_record` | a line of a native log is not valid JSON or holds no JSON object, or a record of a type that gives events has no valid instant, or an `assistant` record holds no `message` object; it gives no event |
| `invalid_records_summary` | a file of a native log holds more than 10 records that give `invalid_record`: the first 10 are named, and one warning names the count of all of them |
| `unknown_origin_kind` | an `origin.kind` value is not known; its record gives no event from that key |
| `unknown_permission_source` | a `permissionDecision.source` value is not known; its record gives no decision |
| `multi_tool_result_permission` | a `permissionDecision` sits on a record with more than one `tool_result` |
| `record_copies_differ` | two copies of one record differ in a field other than identity |
| `fork_original_unknown` | both sessions of a fork, or neither, hold records of their own; the order of the identifiers decides |
| `shallow_clone` | a repository has no root commit that the ledger can reach |
| `held_back_events` | a report of a day shows a session of which this machine holds events back because they are not complete yet |
| `manual_entry_overlap` | an entry in mode `overlapping` overlaps measured human time of another project or work item, or an entry in mode `additional` overlaps measured human time or another manual entry takes part of its time |
| `identity_rule_conflict` | two identity rules match an event and neither is more specific (configuration error) |
| `category_rule_conflict` | two category rules match a tool name and neither is more specific (configuration error) |
| `project_name_conflict` | the person configuration gives one name to two project identifiers (configuration error) |
| `declared_value_below_measured` | the declared value of a project in a declared day is lower than its measured human time |
| `confirmation_not_seen` | an earlier confirmation of a day that is not retracted is not named by the latest one, directly or through the confirmations between them |
| `confirmation_before_replaced` | a confirmation has a `timestamp` earlier than the confirmation that it replaces |
| `work_item_without_project` | an annotation gives a work item to events that have no project |
| `declared_project_unknown` | no identity rule, no entry of the person configuration, and no repository identity gives the project identifier of a declared event |
| `purged_key_source_gone` | a key of a purge names a source that no longer exists: for a source of native logs, one of which no folder remains in the machine configuration; the source `ledger` always exists |
| `no_schedule_entry` | `schedule remove` finds no entry of the ledger |
| `no_key_selected` | a selection of `purge` by writer version holds no key |
| `scheduler_failed` | in `setup`, the scheduler of the operating system ends with an error and creates no scheduled ingestion: its program and exit code; `setup` goes on |
| `installed_command_not_found` | in `setup`, the ledger finds no absolute path of the installed command and creates no scheduled ingestion: the word of the command that it has; `setup` goes on |
| `machine_label_unreadable` | the store metadata of a machine that the command names cannot be read, or its `label` is not text: its path in the store folder; the output shows the machine identifier |
| `native_log_gone` | a file of a session that the agent tool deleted between the selection and the read; it gives no event |
| `ambiguous_folder` | the machine configuration records one folder of native logs for a second agent tool of one adapter, or a second time for the same tool; the ledger reads it once, for the first of the recordings |
| `ambiguous_session_folder` | two folders of native logs that the machine configuration records for one agent tool, or two launch folders of one folder of native logs, hold the same session identifier in identical copies; the ledger reads the session once, in the first of the two by the order of the list of the machine configuration or by the order of the launch folder names (see To be confirmed), and counts its new events for the folder of native logs |
| `session_copies_differ` | two folders of native logs that the machine configuration records for one agent tool hold the same session identifier in copies that differ in size or in content; the ledger reads the session once, in the first of the folders by the order of the list of the machine configuration; the figures are not complete (exit code 3) |

The codes of Phase 2 are:

| Code | Condition |
|---|---|
| `cost_source_conflict` | two cost sources match an agent output or declared usage (configuration error) |
| `work_item_rule_conflict` | two work-item rules match an event and neither is more specific; the event takes no work item from a rule (configuration error) |
| `model_without_price` | a model in use has no valid price for a token category, a request type, or a value of a price factor of an agent output; its cost is unknown; one warning for each model names the model and each token category, request type, or value of a price factor that has no price; a model with no provider has no valid price, so the report gives this warning with `model_without_provider` |
| `model_without_provider` | a model identifier has no provider in the provider table; the warning names it |
| `output_without_cost_source` | no cost source matches an agent output, or declared usage with a model that declares no cost, inside the period of the report; its actual cost is unknown; one warning for each model names the model, the number of those outputs and parts of declared usage, and the first and the last local day that holds one |
| `billing_period_open` | a billing period of a subscription that the report covers has not ended at the instant of the report; its figures are provisional |
| `billing_period_mixed_currency` | the usage of one billing period of a subscription has list-price costs in more than one currency; every allocated cost of that billing period is unknown; the warning names the cost source, the billing period, and the currencies |
| `configuration_entry_unknown` | the person configuration holds a key that the version does not know or that the type of its entry does not take: an entry, a single value, a key of the `[report]` table, or a key inside an entry; the key is left out whole and the other keys apply ([configuration.md](configuration.md) › Format); the warning names the key, the file, and the line |
| `machine_cannot_read_entry` | `config add` appends an entry that a machine of the store cannot read: the `writer_version` of its newest event is below the first version that accepts the entry; the warning names the machine, its label, the version of its newest event, and the entry |
| `imported_cost_unknown` | a cost source of type `imported` pays agent outputs or declared usage of the report; their actual cost is unknown; the warning names the cost source |

Only `report period` computes cost, so only it gives `cost_source_conflict`, `model_without_price`,
`model_without_provider`, `output_without_cost_source`, `billing_period_open`, `billing_period_mixed_currency`, and
`imported_cost_unknown`.

A code marked "(configuration error)" appears in `configuration_errors`; the others appear in `warnings`. The commands
whose document holds `record`, the report record ([architecture.md](architecture.md) › Report record), are
`report timesheet`, `report day`, `report period`, `timesheet show <day>`, and `sessions <day>`; `frozen show` shows the
record kept at freeze time. Durations are whole seconds, instants are RFC 3339 text in UTC as in
[event-schema.md](event-schema.md) › Encoding, days are `YYYY-MM-DD`, a key whose name ends in `_share` is a number from
0 to 1, the parallel ratio is a number from 1 up, a cost is decimal text as in [event-schema.md](event-schema.md) ›
Encoding, or `null` when it is unknown, and a project or a work item is an object with `id` and `name`, or `null` for
the unattributed time and for no work item.

| Command | Other keys |
|---|---|
| `setup` | `machine`, `machine_label` (when the store holds one), `store`, `configuration_created` (true or false), `schedule` and `cron_line` (as in `schedule show`; `cron_line` is `null` with the warning `installed_command_not_found` where the ledger finds no absolute path of the installed command), and `ingest` (as in `ingest`) |
| `schedule show\|create\|remove` | `schedule`: `name`, `command`, and `time`, or `null` when there is no entry; `schedule show` also `cron_line`, the line to add to the table of cron where only cron exists, otherwise `null`; where the ledger finds no absolute path of the installed command, `schedule show` stops with `installed_command_not_found` (see Exit codes) |
| `ingest` | `sources`: for each folder of native logs, `source`, `folder`, `new_events`, and `sessions_held_back`; with `--detach`, `detached`, true, and no `sources` |
| `machine label` | `machine` and `label` |
| `config show` | `parameters`, each with `name`, `value`, and `layer`; `entries`, each with `entry` (such as `time_zone`), its keys, and `layer` |
| `config add` | `entry` and its keys as appended |
| `sessions` | `day` and `sessions`, each with `session_id`, `tool`, `start`, `end`, `cwd` and `branch` (those of its last event in the day, when that event holds them), and `parts`, each with `project`, `work_item`, `human_time`, and `agent_time` |
| `declared add annotation`, `declared add manual-entry`, `declared add usage` (Phase 2), `declared retract`, `timesheet confirm`, `timesheet retract` | `event_uid` of the event that the command wrote; `timesheet confirm` also `entries` as in `timesheet show` |
| `timesheet show` | `day`, `state`, `total`, `measured_total`, `with_manual_entries_total` (as in `report timesheet`), `human_time_at_idle_gaps` (measured days only), `unknown_invocation_share`, `proposed_total`, the sum of the proposed values, `entries` as in `report timesheet`, each also with `proposed`, the proposed value in whole seconds, and `context` with `agent_time`, `parallel_ratio` (when the day has agent time), and `presence_span` |
| `declared list` | `day` and `entries`, each with `event_uid`, `kind`, `timestamp`, and the other fields of the event ([event-schema.md](event-schema.md) › Fields) |
| `purge` | `keys`, `keys_without_source`, and `written` (true when the command wrote the purge) |
| `report timesheet` | `days`, each with `day`, `state`, `total`, `measured_total` (the measured human time of the day in whole seconds; equals `total` on a day without manual entries), `with_manual_entries_total` (the measured human time with manual entries of a declared day; `null` on a measured day, where it equals `total`), `human_time_at_idle_gaps` (an object from the idle gap in seconds, as text, to the human time; measured days only), `unknown_invocation_share`, and `entries`, each with `project`, `work_item`, `measured`, `with_manual_entries`, `declared` (`null` on a measured day), `inferred_human_share`, and `inferred_agent_share` |
| `report day` | `day`, `state`, `human_time_at_idle_gaps` (measured days only), `unknown_invocation_share`, `person`, `projects`, and `work_items`; `person`, each project of `projects`, and each work item of `work_items` with `human_time`, `agent_time`, `parallel_ratio` (when it has agent time), `blocked_time`, and `activity_classes` (an object from the activity class to its duration); each project also with `project`, each work item also with `project` and `work_item`, and each project and work item also with `inferred_human_share` and `inferred_agent_share`; on a declared day, `person`, each project, and each work item also with `declared`, the total of the day, the sum of the entries of the project, or the sum of the entries with the work item, and `null` on a measured day |
| `report period` | `from`, `to`, `week` (the ISO 8601 week as text `YYYY-Www`, such as `2026-W01`, when the first day of the week is Monday and the period is one whole week, from Monday to Sunday, as `--week` gives it; otherwise `null`), `person`, `projects`, `work_items`, `list_price_totals` (an object from each currency to the list-price cost of the period), and `actual_cost_totals` (an object from each currency to the actual cost of the period); `person`, each project of `projects` with `project`, and each work item of `work_items` with `project` and `work_item`, each with `total`, `measured`, `with_manual_entries`, and `declared` (human time, as in `report timesheet`, added over the days), `agent_time` (the agent time with the declared values), `declared_agent_time` (its declared part), `parallel_ratio` (when it has measured agent time), `blocked_time`, `activity_classes` (as in `report day`), `tokens` (for each model, `model`, `measured`, and `declared`, each an object from the token category to its count), `list_price_cost` (for each model and currency, `model`, `currency`, `measured`, and `declared`; `currency` is `null` when no price applies), `actual_cost` (for each cost source and currency, `cost_source`, its name, or `null` for the cost that declared usage declares, `currency`, `cost`, `provisional`, true when a billing period that has not ended holds a part of it, and `upper_bound`, true when its cost holds an allocated cost (a part of the fee of a subscription), false for the cost of a metered cost source, a cost that declared usage declares, and the unattributed fee of a billing period without usage), `inferred_human_share`, and `inferred_agent_share`; `person` also with `unknown_invocation_share`, the share of human signals of unknown invocation of the period; each work item also with `calendar_days`, `active_days`, `first_day`, and `last_day`; with `--by-label`, also `label_key`, the label key, and `groups`, one for each text, in the order of the texts in Unicode code points, with `text` (`null` for the group of no text, which comes last) and `person`, `projects`, and `work_items` with the keys of human time, agent time, `parallel_ratio`, blocked time, tokens, and cost above |
| `report timesheet --freeze`, `report day --freeze`, `report period --freeze` | also `frozen_id`, the identifier of the frozen report |
| `frozen list` | `frozen`, each with `id`, `report`, `from` and `to` (the first and the last day of the frozen report, when its document holds days or a period), `note` (when the frozen report has one), `machine`, `machine_label` (when the store holds one), and `frozen_at` |
| `frozen show` | `frozen`, the frozen report; `differences`, for each day, project, and work item whose figures differ: the frozen value and the value of now; a row names its figure by its key, such as `human_time` or `activity_classes`, with its whole value, an element of a list such as `tokens` being one value, and locates it by the keys that locate it in the document: `day`, `project`, and `work_item`, and, in a `report period`, which holds no `day`, `text` for a group of `--by-label`, `model` for `tokens`, `model` and `currency` for `list_price_cost`, and `cost_source` and `currency` for `actual_cost`; a day-total figure or a figure of `person` holds no `project` and no `work_item`, and a figure that none of those keys locates — such as `week`, `list_price_totals`, `actual_cost_totals`, and a figure of `person` outside a group and outside those lists in a `report period` — holds its figure and its values alone; and `changed`, the report parameters, rules, and dated facts that differ between the two report records, and the version of the ledger when it differs, but never the language, each with its frozen value and its value of now |
| `frozen remove` | `id` of the removed frozen report |
| `index rebuild` | `segments` and `events`, the numbers that the local index holds |
| `version` | `ledger` and `tzdata` |

A report of a period that a frozen report holds also has `differences` and `changed`, as in `frozen show`.

Where the text of a command names a machine, it shows the machine label that the store holds for that machine, and the
machine identifier when the store holds none: the column Machine of `frozen list` and of `declared list`, and the
message of `frozen_other_machine`. `setup` and `machine label` show the machine identifier, and the label beside it when
the store holds one. A document keeps the identifier under `machine`. A label that is blank counts as no label. Store
metadata that the ledger cannot read counts as no label too, and the command warns `machine_label_unreadable` once for
each such file; in that case, the stop error `frozen_other_machine` names the identifier and carries no warning.

## To be confirmed

- A session identifier that two launch folders of one folder of native logs hold
  ([claude-code-adapter.md](claude-code-adapter.md) › Native logs): the name of a launch folder plays no part in the
  identity of a session, so the adapter finds the session twice. Of the sessions that an ingestion selects, the ledger
  reads the first, by the order of the launch folder names, and skips the later one with `ambiguous_session_folder`,
  whose text names the folder of native logs twice; when the files of one copy alone changed, that copy is read and no
  warning comes. To rule: the launch folder that wins, and how the warning names the two; the evidence is whether the
  native logs of an agent tool hold such a pair. A third case is in neither part of the row of
  `ambiguous_session_folder` (Warnings): two `.claude/projects/` folders below one recorded folder of Claude Desktop,
  each a folder of native logs ([claude-code-adapter.md](claude-code-adapter.md) › Native logs) that the machine
  configuration does not record by itself. To rule: whether such a pair is two folders of native logs, whose copies
  are compared, or one, whose copies give `ambiguous_session_folder`.

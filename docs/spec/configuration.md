# Configuration

How the ledger gets the values that no source gives. Terms follow [GLOSSARY.md](../../GLOSSARY.md); the reasons are in
ADR 0003, ADR 0004, ADR 0005, ADR 0009, ADR 0017, and ADR 0022.

## Layers

Each fact lives with its owner.

| Layer | Owner | Location | Content |
|---|---|---|---|
| Defaults of the ledger | the ledger | the program | price tables and the provider table (Phase 2), the table of tool categories of each adapter, the table that converts Windows time-zone names to IANA time zones, default values of parameters |
| Machine configuration | the machine | the machine-local data folder (see [ingestion.md](ingestion.md) › Store) | machine identifier, salted hash of the installation identifier, location of the store, folders of native logs for each agent tool |
| Person configuration | the person | `configuration.toml` in the store folder (ADR 0017) | time-zone history, day start hours, names of projects and of work items, identity rules, category rules, work-item rules (Phase 2), names of preferred remotes, settle time, allow-list of label keys (Phase 2), defaults of report parameters, cost sources (Phase 2), the price rows and the provider rows (Phase 2), allow-list of work-item types (Phase 4) |

The location of the store is the local user data folder of the operating system unless the machine configuration gives
another folder (ADR 0003); the default store folder of each operating system is in [architecture.md](architecture.md) ›
Files of a machine. A roaming profile does not copy this folder, so the data of the person leaves the machine only when
the person chooses a synchronized folder (ADR 0010); an option of a command can give another folder for that command
only. The store metadata is one file for each machine, which holds its label (see [ingestion.md](ingestion.md) › Store);
it is not part of any configuration.

## Order

A parameter takes its value from the first layer that gives one: an option of the command, then the person
configuration, then the defaults of the ledger. Every report records the values it used (see [metrics.md](metrics.md) ›
Reproducibility).

Rules of all layers apply together, and the most specific matching rule wins (ADR 0009; see Matching). Category rules
replace the category that the table of the adapter gave (see [event-schema.md](event-schema.md)).

## Format

Every configuration file is TOML, which the standard library reads (ADR 0005). Each dated fact and each rule is one
entry of an array of tables:

| Entry | Keys | Content |
|---|---|---|
| `[[time_zone]]` | `zone`, `from` | an IANA time zone and the UTC instant from which it is valid |
| `[[day_start]]` | `hour`, `from` | a day start hour and the local date from which it is valid |
| `[[project]]` | `id`, `name` | a project identifier and the name that reports show for it (ADR 0019) |
| `[[work_item]]` | `project`, `id`, `name` | a work item identifier of a project and the name that reports show for it (ADR 0019) |
| `[[identity_rule]]` | `repository`, `folder`, `branch`, `from`, `to`, `project` | the conditions it matches, at least one: a repository identity, an absolute folder, a pattern of branch names, and the first and last local day; and the project identifier it gives |
| `[[category_rule]]` | `tool`, `category` | the pattern of tool names it matches and the tool category it gives |
| `[[work_item_rule]]` | `repository`, `folder`, `branch`, `from`, `to`, `work_item` | the conditions it matches, at least one, as in an identity rule; and the work item identifier it gives, or, without `work_item`, the branch of the event as the work item identifier (Phase 2; ADR 0033) |
| `[[label_key]]` | `key` | one key that the `labels` field of an event can hold, with no `=` (Phase 2) |
| `[[work_item_type]]` | `name` | one work-item type that an estimate can name (Phase 4) |
| `[[cost_source]]` | `name`, `type`, `provider`, `from`, `to`, `tool`, `fee`, `currency`, `billing_period`, `renewal_day` | a cost source (ADR 0027): the name that reports show; its type, `subscription`, `metered`, or `imported`; the provider whose usage it pays; the first local day in which it pays and, optionally, the last; optionally the agent tool whose usage it pays; and, for a `subscription`, its fee for each billing period as decimal text, the currency of the fee, the length of its billing periods, `month` or `year`, and optionally its renewal day, the local day on which a billing period starts; without it, `from` is that day (Phase 2) |
| `[[price]]` | `provider`, `model`, `currency`, `from`, optionally `input_length_above`, and at least one of `tokens`, `requests`, and `price_factors` | the prices of one model of a provider from a local date (ADR 0028), in three inline tables named as the fields of an agent output: `tokens` from each token category to its price per million tokens, `requests` from each request type to its price per request, both as decimal text, and `price_factors` from each price factor to an inline table from each of its values to its price multiplier as decimal text; `input_length_above`, a whole number of tokens, makes the row apply only to an agent output whose input length is above it (Phase 2) |
| `[[model_provider]]` | `model`, `provider`, `from` | a model identifier and the provider that serves it (Phase 2) |

A price takes any number of decimals; a fee takes at most six, because its parts are in units of 0.000001
([command-line.md](command-line.md) › Form). The rows of the price table with the same provider, model, and
`input_length_above` form one dated list. A price, or the multiplier of one value of a price factor, of a row of the
person wins over the one of the shipped row for the same provider, model, `input_length_above`, and token category,
request type, or value of a price factor, while the row of the person is valid and has the currency of the shipped row;
a row of the person in another currency replaces the whole shipped row while it is valid; outside its interval the
shipped row applies again. The provider table gives the provider of a model from its exact identifier, and a row of the
person wins over a shipped row while it is valid; a model identifier served by two providers in different periods is
expressed by the intervals of its rows. The report names every model identifier in use with no provider, as it names
every model with no price. A provider is named by its provider identifier, the registered domain of the API endpoint of
the provider in lower case, such as `anthropic.com` or `z.ai`, so that an adapter that reads the host of the endpoint
as `provider_hint` maps it by its registered domain.

A dated value — an instant, a local date, or an hour — and a whole number of an entry (Phase 2), such as
`input_length_above`, are either a TOML value of their type, such as `2026-12-01T00:00:00Z`, `04:00:00`, or `200000`, or
a basic string in the form of [command-line.md](command-line.md) › Form, such as `"04:00"` or `"200000"`; `config add`
writes basic strings (see Writes).

Single values are keys outside these entries:

| Key | Default | Content |
|---|---|---|
| `preferred_remotes` | `["origin"]` | names of preferred remotes ([ingestion.md](ingestion.md) › Repository identity) |
| `settle_time` | `"4h"` | the settle time ([ingestion.md](ingestion.md) › Adapters) |
| `[report]` table | defaults of the ledger | defaults of report parameters, one key for each: `idle_gap`, `minimum_attention`, `stale_limit`, `headless_prompts`, `timesheet_granularity`, `language`; `first_day_of_week` (Phase 2) |

A duration is a text of whole numbers with the units `h`, `min`, and `s`, such as `"4h"`, `"10min"`, or `"1h30min"`.

The key `language` of the `[report]` table is `en` or `it`, as the option `--language`. The key `first_day_of_week`
(Phase 2) of the `[report]` table is a whole number from 1 (Monday) to 7 (Sunday), or a string in the form of the value
of the option `--first-day-of-week`. The reader accepts the entries and the single values that this section names, with
the keys of the `[report]` table. From version 0.1.2 (Phase 2), it leaves out, whole and with the warning
`configuration_entry_unknown`, each key that the version does not know or that the type of its entry does not take, at
each place of the file — an entry, a single value, a key of the `[report]` table, and a key inside an entry; the other
keys apply (ADR 0030). The warning names the key, the file, and the line. A value of the wrong form in a key that the
version knows still makes the file unreadable. The keys of the inline tables `tokens`, `requests`, and `price_factors`
of a `[[price]]` entry are the names of token categories, request types, and price factors, and the keys of the inline
table of a price factor are its values, so the reader accepts any such key whose value is decimal text, or, in
`price_factors`, an inline table of decimal texts. Keys and entries of a later phase are valid in every version of the
ledger and have no effect before their phase, except `[[work_item_type]]` and `[[work_item_rule]]`, which are valid from
0.1.2. The program holds the first version that accepts each entry: 0.1.2 for `[[work_item_type]]` and
`[[work_item_rule]]`, and 0.1.0 for every other entry. When `config add` appends an entry, it warns
`machine_cannot_read_entry` (Phase 2) for each machine of the store whose newest event has a `writer_version` below the
first version that accepts the entry; the warning names the machine, its label, the version of its newest event, and the
entry. A machine of the store that holds no event gives no warning: the store knows the version of a machine by its
events alone. The versions compare as the `writer_version` of an event does ([event-schema.md](event-schema.md) ›
Fields), so a development version comes before the release of the same number: a machine whose newest event has a
development version of the first version that accepts the entry, such as `0.1.2.dev0` for `[[work_item_type]]`, is
named. For example, a journey adds this entry to the time-zone history:

```toml
[[time_zone]]
zone = "Asia/Tokyo"
from = 2026-12-01T00:00:00Z
```

and a person who starts the day at four adds this entry:

```toml
[[day_start]]
hour = 04:00:00
from = 2026-12-01
```

A price row with two prices of token categories, the price of a request type, and the multipliers of the values of
one price factor, and a subscription that bills each month from the 15th, read:

```toml
[[price]]
provider = "provider-a.example"
model = "model-a"
currency = "USD"
from = 2026-12-01
tokens = { input = "4", output = "20" }
requests = { web_search = "0.01" }
price_factors = { speed = { fast = "2", standard = "1" } }

[[cost_source]]
name = "Subscription A"
type = "subscription"
provider = "provider-a.example"
from = 2026-11-15
fee = "100.00"
currency = "EUR"
billing_period = "month"
```

TOML writes a local time with its seconds, `04:00:00`; the command line reads and shows the hour as `HH:MM`, `04:00`.

A dated fact is not overwritten: a new value is a new entry with a later start, so the earlier value stays valid for the
earlier instants, and a report of any period recomputes with the values that applied then. Each entry is valid from its
start to the next start in the same list, never before its own start; two entries of one list with the same start leave
instants without a local day, so every command that needs local days stops with an error that names the two entries. An
instant before the earliest entry of the time-zone history or of the day start hours has no local day: a report that
needs it stops with an error that names the instant. A value that the reader cannot accept, such as a time zone that
`tzdata` does not hold or a currency that is not three capital letters `A`–`Z` (Phase 2), makes the file unreadable: the
command stops with the line of the entry. An entry without a key that it needs is such a value too, and so is an entry
whose `to` comes before its `from`.

These two errors stop the command; they are not configuration errors. A configuration error leaves figures that the
report can still compute, and without a local day no figure of that instant can be computed. Two entries of one dated
list with the same key and the same start stop, as two entries of a list that gives local days do, every command that
needs that list, with `dated_fact_conflict`. The key of a price row is its provider, model, and `input_length_above`;
the key of a provider row is its model. The name of a cost source is unique: two cost sources with the same name stop in
the same way. `config add` makes that check before it appends.

## Matching

A rule matches an event when all its conditions match. A repository in a rule is a repository identity and matches only
that repository identity; `config add` turns a remote URL into a repository identity with the steps of
[ingestion.md](ingestion.md) › Repository identity. A branch or a tool name in a rule is a pattern in which `*` stands
for any text, and it matches with regard to case. A folder in a rule is an absolute folder: it starts at `/` or `\`, at
a drive letter and a separator, or at the server of a UNC path; a relative folder, such as `Work`, is a value that the
reader cannot accept (see Format). It matches that folder and every folder inside it; `/` and `\` are the same
separator, and Windows paths match without regard to case. The folder of an event can be a path of another operating
system, such as a folder inside a virtual machine: the ledger compares the two paths as text, folder name by folder
name, and does not ask whether the path exists on the machine; the comparison has no regard to case when the path in the
rule is a Windows path (a drive letter or a UNC path), and regard to case otherwise. A range of dates is a range of
local days of the person, with both ends included (see [metrics.md](metrics.md) › Days and weeks).

Rule X is more specific than rule Y when X has every condition of Y with the same or a narrower value, and at least one
more condition or one narrower value. A value is narrower when it matches a part of what the other value matches: a
folder inside the other folder, a pattern whose every match the other pattern also matches (an exact name is a pattern
without `*`), a range of dates inside the other range. Pattern P matches a part of what pattern Q matches when Q matches
the text of P in which each `*` is a character that only a `*` of Q matches. When one of the matching rules is more
specific than every other matching rule, it wins. Otherwise the ledger applies none of them, never a silent choice
(ADR 0009): an event that two identity rules claim goes to the unattributed bucket, a tool that two category rules claim
keeps the category that the adapter stored, and the report shows the configuration error with the rules and one event
that they match. The default identity rule, one repository identity as one project, applies only to events that no
identity rule of a configuration matches, so it never makes a configuration error.

A work-item rule (Phase 2) matches an event as an identity rule does, and the most specific matching work-item rule
gives the work item of the event: its `work_item`, or, without one, the branch of the event. Two work-item rules that
match an event, neither more specific, are the configuration error `work_item_rule_conflict`, and the event takes no
work item from a rule. The work item belongs to the project that attribution gives the event, so an event with no
project takes no work item from a rule, and an event with no branch takes none from a rule without `work_item`; an
annotation wins over the rule ([metrics.md](metrics.md) › Attribution). With no work-item rule, a work item comes only
from declared events.

## Writes

The command line changes the person configuration only by appending entries at the end of the file. Each appended value
is written as a TOML basic string: the ledger writes the value between double quotes and escapes double quotes,
backslashes, and control characters, so a value can never add, change, or remove an entry. The names of the token
categories, request types, and price factors of `config add price`, and the values of a price factor, are written as
quoted keys with the same escapes, inside the inline tables `tokens`, `requests`, and `price_factors`, and the
multipliers of one price factor as one inline table of basic strings inside `price_factors`. Before it appends, it
checks each value: a time zone that `tzdata` holds, an hour as `HH:MM`, an absolute folder, a tool category of the event
schema, a label key with no `=` (Phase 2), a type and a billing period of a cost source that `config add cost-source`
takes (Phase 2), a currency as three capital letters `A`–`Z`, the form of an ISO 4217 code (Phase 2), a decimal (Phase
2), with at most six decimals for the fee of a cost source, a whole number for `--input-length-above` (Phase 2), and an
instant or a day in the format of [command-line.md](command-line.md) › Form, with a `--to` that does not come before
`--from`; a wrong value stops the command with the exit code for wrong use. After each append, it reads the whole file
again; when the read fails, it restores the earlier content and reports the error. It never writes the file again as a
whole, so the comments and the layout of the person stay. The person changes single values, and corrects or removes
entries, with a text editor; the next report reads the file as it is (ADR 0002). When two machines change the file
before a file-sync service copies it, the service keeps a conflict copy; the ledger reads only `configuration.toml`, and
the person merges the copy by hand (ADR 0017). On one store folder with no file-sync service, as a Linux environment and
its host use, no service keeps a conflict copy and the lock of one machine does not hold the other, so the person
changes the file from one machine at a time. The command line takes the lock of the machine and the store
([architecture.md](architecture.md) › Concurrency) while it appends.

When setup finds a store folder that has no person configuration, it creates the file with one `[[time_zone]]` entry
that holds the time zone of the operating system, when the system gives one, and one `[[day_start]]` entry with 00:00,
both valid from the start of 1970 (`1970-01-01T00:00:00Z` and `1970-01-01`), so that native logs older than the first
run have local days. It shows the entries and the file in which the person changes them.

Linux and macOS give an IANA time zone: the `TZ` variable of the environment with its leading colon removed, when
`tzdata` holds the zone that it names; a `TZ` that names no zone that `tzdata` holds, whatever its shape, gives none, as
an unknown Windows name gives none below, and the link is not consulted; without `TZ`, or with an empty one, the target
of the localtime link. Windows gives a Windows time-zone name, the value `TimeZoneKeyName` of the registry, which the
ledger reads with `winreg` and converts with a table cut from the territory `001` rows of the `windowsZones` file of
CLDR release 49 (tag `release-49`, 2026-10-22) and held in the program as data. When the table has no conversion for the
name, the ledger writes no `[[time_zone]]` entry, and every report stops with an error that asks for the time zone; the
ledger never guesses a time zone. A refresh of the table re-cuts the rows of a later CLDR data release by the procedure
that `docs/research/windows-zones-2026-11.md` records, and the test that opens every zone value of the table with
`zoneinfo` gates it; dot releases of CLDR have not touched the `windowsZones` file.

Setup writes the machine configuration as a whole, also when it creates a new machine identifier, sets another location
of the store, or records folders of native logs. Its keys and the types of their values are fixed
([architecture.md](architecture.md) › Files of a machine), so writing it needs no general TOML writer.

A configuration file that the ledger cannot read stops every command that needs it, with the line of the error; the
ledger never uses part of such a file. From version 0.1.2, a key that the version does not know, or that the type of its
entry does not take, does not make the file unreadable: the reader leaves that key out and applies the other keys (see
Format).

## To be confirmed

- The keys of a cost source of type `imported`, their options of `config add cost-source`
  ([command-line.md](command-line.md) › Configuration entries), the format of the file of a provider export that it
  reads, and how an imported total links to the subscription that it explains ([metrics.md](metrics.md) › Cost; ADR
  0007, ADR 0013). To specify with a real sample of a provider export. ADR 0013 rules that, when an imported cost source
  gives a total, the fee of a billing period divides over that total and the part that no measured or declared usage
  explains is unattributed. That rule waits for this sample: until then, the actual cost of the outputs that an
  `imported` cost source pays is unknown ([metrics.md](metrics.md) › Cost).

# Event schema

The normalized event is the contract between adapters and the metrics engine (ADR 0002). Adapters write events; the
metrics engine reads only events, never native source formats. Terms follow [GLOSSARY.md](../../GLOSSARY.md); the
reasons for event identity and for new schema versions are in ADR 0023.

## Kinds

| Kind | Actor | Meaning |
|---|---|---|
| `session_start`, `session_end` | system | Limits of a session; no source records them, so a turn that the native log leaves open ends by the stale limit ([metrics.md](metrics.md) › Agent time) |
| `prompt` | human | A prompt of the person to the main agent of a session, whose invocation is `interactive` or `unknown` |
| `queued_message` | human | A message typed while an agent works |
| `interruption` | human | The person stops an agent turn |
| `notification` | system | A non-human input to an agent: task notification, coordinator or peer message, the input that a subagent gets from the agent that started it, scheduled trigger, or a prompt whose invocation is headless, scheduled, or orchestrated |
| `agent_output` | agent | One response of a model; carries token usage, request counts, and price factors |
| `tool_call` | agent | An agent asks to run a tool; carries the tool name, the tool category, and size counters |
| `tool_result` | system | The result of a tool call, returned to the agent that asked for it |
| `decision_request` | agent | A permission request, a question to the person, or a plan approval |
| `decision` | human or system | The answer to a decision request; `human` when the person answered, `system` when a configured rule answered; a native log gives no instant for the answer of a rule, so the adapter writes no event for it |
| `manual_entry` | human | Human time that a person declares because no source recorded it: an interval, or a duration of one local day (Phase 2, schema version 3) |
| `timesheet_confirmation` | human | The timesheet entries of one day that the person confirms together, each with the declared human time of a project or of the unattributed time, and an optional work item (ADR 0011, ADR 0014) |
| `declared_usage` | human | Declared agent time, token usage, or cost of work that no source recorded (Phase 2, schema version 3) |
| `estimate` | human | A forecast of the human time, agent time, or list-price cost of a work item, with an optional work-item type, size class, and AI mode; adds no time, and its `timestamp` shows whether it precedes the work (Phase 4, schema version 3; ADR 0029) |
| `annotation` | human | Project, work item, or labels of a session or a time interval; adds no time |
| `retraction` | human | Cancels an earlier event by event key |
| `purge` | human | The keys that a purge removed, its reason, its time, and an optional corrected version (ADR 0008, ADR 0015) |

Turns, intervals, activity classes, attributions, projects, providers, and costs are not events: the metrics engine
derives them.

## Fields

| Field | Required | Meaning |
|---|---|---|
| `schema_version` | yes | Version of this schema used to write the event, a whole number: the lowest schema version that holds its kind and its fields and whose ledgers count it — `1` for an event that version 1 holds and counts, `2` for an agent output with token parts, and `3` for declared usage and for a manual entry without an interval (Phase 2) and for an estimate (Phase 4); version 0.1.1 of the ledger wrote `2` on every event (see Encoding) |
| `source` | yes | Stable identifier of the writer: the adapter, for example `claude-code-jsonl`, or `ledger` for events that a command writes; part of the key |
| `source_format` | for events from native sources | Native format version that the adapter recognized, for example the version of the agent tool; not part of the key |
| `native_id` | when the source gives one | Identifier of the event in the source, unique across sessions of that source; the copies of a record that a forked session makes are one event (see Keys and invariants) |
| `session_id` | for events of a session | Session identifier given by the source |
| `event_uid` | yes | Identifier of the event within its session, stable across re-ingestion; the native identifier when the source gives one |
| `timestamp` | yes | UTC instant of the event; for an `agent_output` written on several lines, the instant of the last line; for an event that a command writes, the instant at which the command writes it |
| `ingested_at` | yes | UTC instant at which the event first entered a segment |
| `writer_version` | yes | Version of the ledger program that wrote the event, compared number by number (`1.10.0` is newer than `1.9.0`), and a version with a development mark before the same version without it (`1.3.0.dev0` is older than `1.3.0`); not part of the key (ADR 0015) |
| `actor` | yes | `human`, `agent`, or `system` |
| `kind` | yes | One of the kinds above |
| `invocation` | for events of a session | `interactive`, `headless`, `scheduled`, `orchestrated`, or `unknown`, as the source shows it at the event; a resumed session can change it; an event whose record shows none takes that of the last earlier record of its file that shows one, `unknown` when there is none |
| `parent_session_id` | when known | Session that started this session, such as the session of a coordinator or an orchestrator |
| `agent_id` | for events of a session | Agent that the event belongs to: the agent that produced it, or, for an input, the agent that the input reaches; equals the session for the main agent |
| `parent_agent_id` | for subagents | Agent that started the subagent |
| `subagent_mode` | for subagents | `foreground` or `background` |
| `call_id` | for tool and decision events | Links `tool_call`, `decision_request`, `decision`, and `tool_result` of one tool use |
| `tool_name` | for `tool_call` | Native name of the tool, as given by the source |
| `tool_category` | for `tool_call` | `edit`, `execute`, `read`, `search`, `web`, `delegate`, `decide`, or `other`, from the table of the adapter; category rules can replace it at report time |
| `lines_added`, `lines_removed`, `file_ext` | for `tool_call` of category `edit` with a successful result, when the source gives them | Size counters (ADR 0012, ADR 0016); a value that the source does not give is absent, never zero |
| `size_basis` | with `lines_added` or `lines_removed` | `patch` when the counters come from a patch, `input` when they come from the tool input (ADR 0016) |
| `decision_type` | for decision events | `permission`, `question`, or `plan_approval` |
| `input_origin` | for notifications | `task_notification`, `coordinator`, `peer`, `parent` (the agent that started the subagent), `scheduled`, or `scripted` |
| `forked_from` | for forked sessions | Session the history was copied from, and the instant of the fork |
| `machine` | yes | Random identifier of the machine on which the work happened, or, for an event that a command writes, of the machine that wrote it ([ingestion.md](ingestion.md)) |
| `tool` | for events of a session and for declared usage | Agent tool, for example `claude-code`, `claude-desktop`, `codex` |
| `provider_hint` | for `agent_output` when the source shows it | What the source shows about the provider, such as the host of the endpoint; the provider is resolved at report time |
| `model` | for `agent_output`; optional for `declared_usage` | Model identifier as given by the source or by the person |
| `tokens` | for `agent_output`; optional for `declared_usage`, only with `model` | Token counts per category; the category set is open (see below) |
| `token_parts` | for `agent_output` when the source gives them | Token parts per token category, such as `thinking` of `output`; the set of part names is open, a count of zero is not written, and a part is never priced (schema version 2) |
| `requests` | for `agent_output` when the source gives them | Request counts per request type, such as `web_search`; the set of types is open, and a count of zero is not written (ADR 0024) |
| `price_factors` | for `agent_output` when the source gives them | Price factors by name, such as `speed`, `service_tier`, or `inference_geo`, each with the value that the source gives; the set of names is open (ADR 0024) |
| `cwd` | when known | Folder of the session when the event occurred |
| `repo_hint` | when known | Repository identity observed or inferred at ingestion (ADR 0004, ADR 0009, ADR 0018) |
| `repo_basis` | with `repo_hint` | `observed` when read from the folder of the event, `inferred` when read from its nearest existing parent folder because the folder no longer exists (ADR 0018) |
| `branch` | when known | Git branch at the event |
| `start`, `end` | for manual entries with an interval and for interval annotations; optional for `declared_usage` | UTC limits of the interval, which includes its start instant and excludes its end instant |
| `day` | for timesheet confirmations and for manual entries without an interval | Date of the local day of the person to which the confirmation or the manual entry applies ([metrics.md](metrics.md)) |
| `duration` | for manual entries without an interval; optional for `declared_usage` | Declared human time of a manual entry; declared agent time (Phase 2) |
| `human_time`, `agent_time` | for estimates, at least one of them or `list_price_cost` | The human time and the agent time that an estimate forecasts (Phase 4) |
| `cost`, `currency` | optional for `declared_usage`, only together | Actual cost that the person declares, and its currency (Phase 2); computed costs are never stored (ADR 0007) |
| `list_price_cost`, `currency` | optional for estimates, only together | The list-price cost that an estimate forecasts, and its currency (Phase 4) |
| `work_item_type` | optional for estimates | A work-item type of the allow-list of the person configuration (Phase 4) |
| `size_class` | optional for estimates | The size class that the estimate forecasts: `XS`, `S`, `M`, `L`, or `XL` (Phase 4) |
| `ai_mode` | optional for estimates | The AI mode that the estimate forecasts: `full`, `partial`, or `none` (Phase 4) |
| `manual_mode` | for manual entries with an interval | `additional` or `overlapping` |
| `project`, `work_item` | `project` for declared usage, absent when it declares the unattributed bucket; both for estimates (Phase 4); for manual entries optional, absent for the unattributed time; otherwise optional | Attribution declared by the person: a project identifier and a work item identifier (ADR 0019); an annotation has at least one of them or `labels` |
| `note` | optional for manual entries, annotations, declared usage (Phase 2), and estimates (Phase 4) | Short text written by the person for the person |
| `entries` | for timesheet confirmations | The timesheet entries of the day, at most one for each project and work item, possibly none: each with `project` (absent for the unattributed time), `work_item` (optional, only with `project`), `duration`, and `note` (optional) |
| `replaces` | optional for timesheet confirmations | Event key of the latest confirmation of the same day that the writing machine had when it wrote this one ([metrics.md](metrics.md) › Declared values) |
| `annotates` | for annotations of a session | The session that the annotation applies to: `tool` and `session_id` |
| `retracts` | for retractions | Event key of the cancelled event |
| `purged_keys`, `purge_reason` | for purges | Keys removed and the reason of the purge, one of `content`, `correction`, or `forget`, as `purge` takes it in `--reason` ([command-line.md](command-line.md) › Purge) |
| `purged_sessions` | for purges with a corrected version | The sessions that hold the purged keys, each as `tool` and `session_id`, so that every machine knows which sessions to read again (ADR 0015) |
| `corrected_version` | optional for purges, never with reason `forget` | Writer version from which new copies of the purged keys are accepted (ADR 0015) |
| `labels` | optional for annotations, manual entries, and declared usage | The labels that the person gives: label keys from the allow-list of the person configuration, each with a text (Phase 2; [metrics.md](metrics.md) › Attribution) |

No field holds the text of prompts, responses, tool input, or code, or the paths of files in tool input (ADR 0003,
ADR 0012). Adapters drop that text while they read.

Token categories start with `input`, `output`, `cache_write_5m`, `cache_write_1h`, and `cache_read`. An adapter adds a
category, such as reasoning output, when a provider reports it separately; a price table (Phase 2) that has no price for
a category with a count above 0 makes the report show that cost as unknown, never as zero. A count that the source
reports as a part of a category, such as the thinking tokens of the output, is a token part in `token_parts`, never a
category of its own, so it is never priced twice. Cumulative counters of a source become per-event counts in the
adapter.

## Encoding

A segment holds one event on each line: a JSON object in UTF-8, ended by a line break (`\n`). The object has no white
space outside its strings, its members are sorted by name in the order of Unicode code points, and a letter outside
ASCII is written as UTF-8, never as a `\u` escape, so that one event always gives the same bytes. A writer writes only
the fields of a schema version that the ledger writes. An absent field is not written, never written as `null`. A writer
gives each event the lowest schema version that holds its kind and its fields and whose ledgers count it: `1` for an
event that version 1 holds and counts, `2` for an agent output with token parts, and `3` for declared usage and for a
manual entry without an interval (Phase 2) and for an estimate (Phase 4). Versions 1 and 2 hold declared usage and a
manual entry without an interval, and their ledgers use them in no figure. So an older ledger warns
`newer_schema_version` once for a report when a line of a newer schema version has its `timestamp`, its interval, or its
`day` in the period of the report, or is among the events that the report reads, at any instant or in its sessions: the
ledger reads such an event in part, leaves it out, or does not use it. A field that changes no figure of an older
version does not raise the version: `labels` (Phase 2) on an annotation or on a manual entry with an interval stays at
version 1. Version 0.1.1 of the ledger wrote `2` on every event.

A new schema version only adds fields, kinds, or values of a field; it never changes the meaning of an existing field,
kind, or value (ADR 0023). A new form of a kind adds fields to that kind and keeps the meaning of its older form, as the
manual entry without an interval does (Phase 2; ADR 0034). A reader therefore reads an event of a newer schema version
with the fields that it knows and ignores the other fields. It leaves out an event of a kind that it does not know, or
with a value that it does not know in a field that it knows; such a line is not a broken line. In an event of a schema
version that the ledger knows, an unknown kind or an unknown value in a field that it knows makes a broken line. The
values that this rule checks are those of the fields with a fixed set of values — `kind`, `actor`, `invocation`,
`subagent_mode`, `tool_category`, `input_origin`, `decision_type`, `manual_mode`, `size_basis`, `repo_basis`,
`purge_reason`, `size_class`, and `ai_mode` (Phase 4); the keys of the open sets — token categories, token parts,
request types, and price factors — pass through as they are. The report warns that events of a newer version of the
ledger exist among the events that it reads, asks to update the ledger, and completes with the exit code for incomplete
figures ([command-line.md](command-line.md) › Exit codes).

| Value | Encoding |
|---|---|
| Instants: `timestamp`, `ingested_at`, `start`, `end` | RFC 3339 text in UTC with `Z` and milliseconds, such as `2026-11-19T08:30:00.125Z` |
| `day` | local date, `YYYY-MM-DD` |
| `duration`, also in `entries`; `human_time`, `agent_time` (Phase 4) | whole seconds |
| `tokens` | object: token category → whole number |
| `token_parts` | object: token category → object: part name → whole number above zero |
| `requests` | object: request type → whole number above zero |
| `price_factors` | object: name → text |
| `cost`, `list_price_cost`, `currency` | decimal text, such as `"12.50"`; three capital letters `A`–`Z`, the form of an ISO 4217 currency code |
| `forked_from` | object with `session_id` and `instant` |
| An event key, in `retracts`, `replaces`, and each item of `purged_keys` | object with `source` and `native_id`; with `source`, `session_id`, and `event_uid`; or, for an event that a command writes, with `source` and `event_uid` |
| `entries`, `purged_sessions`, `annotates` | array of objects; array of objects; object |
| `machine`, `event_uid` of an event that a command writes | random UUID (version 4) text |
| `repo_hint` | `host/path` for an identity from a remote; `root-commit:` and the hash for an identity from a root commit |
| `writer_version`, `corrected_version` | whole numbers separated by dots, optionally followed by a development mark, `.dev` and a whole number ([architecture.md](architecture.md) › Runtime) |
| `labels` | object: label key → text |

The reader checks each value of the table in its encoding, and a line with a value of another shape is a broken line,
with these limits: it checks `machine` and `repo_hint` as text only, and `event_uid` as text; an instant must also be a
date and a time that the calendar holds; and each item of `entries` and of `purged_sessions` must hold what the Fields
table requires of it — `duration` in an entry, and `tool` and `session_id` in a session.

## Keys and invariants

- The key of an event is (`source`, `native_id`) when the source gives a native identifier, otherwise (`source`,
  `session_id`, `event_uid`). Events that a command writes have the source `ledger` and no session: their key is
  (`ledger`, `event_uid`), with a random `event_uid` made at creation. Ingesting an event twice leaves one event, also
  after an adapter starts to recognize a new `source_format`. Event keys have an order, which tie-breaks use: by
  `source`, then `session_id`, then `event_uid`, each compared as text, and an absent part comes before every text.
- The identity of an event comes only from facts that the source gives about identity, never from facts that can
  change while the record stays the same: not from the number of the line of the record in its file, and not from a
  hash of its text (ADR 0023). An event takes the identifier of the record it comes from; when one
  record gives more than one event, the kind of the event goes before the identifier, for example `decision:` and the
  identifier of the tool use. An event from a record without an identifier gets as `event_uid` its kind, its timestamp,
  and its position among the records of its session with the same kind and timestamp, in the order of the files of the
  session (the file of the main agent, then the files of its subagents by name) and of the lines in each file. The
  identifier is the text `<kind>:<timestamp>:<position>`, with the timestamp as the event stores it and the position
  counted from 0, for example `queued_message:2026-11-19T08:30:00.125Z:0`.
- When a source writes one record more than once, for example in the file of a session and in the file of one of its
  subagents, the adapter writes one event, from the copy in the file of the agent that the record names, and warns
  when the copies differ in another field. The adapter therefore reads all the files of a session together.
- When two copies of an event with the same key differ in a field other than the key, the copy with the earliest
  `ingested_at` wins, and equal instants resolve by the order of the names of the segments that hold the copies.
  Segments of several machines therefore merge to the same result in any order.
- A folder of native logs is read by the machine on which it exists. When two machines read the same folder anyway, for
  example through a copied profile, the merge rule keeps the copy with the earliest `ingested_at` and its `machine`
  field, so the machine that such an event names depends on which machine ingested it first. When both machines resolve
  the same repository identity, the reports are the same in any order, because no figure reads `machine`; the case needs
  two machines on one folder, outside the three cases of [ingestion.md](ingestion.md) › Adapters.
- A stored event does not change, so ingestion writes only complete events ([ingestion.md](ingestion.md)). A correction
  of an adapter reaches events already stored only through a purge that names the corrected version and a new ingestion
  (ADR 0015).
- Two sources record the same session when they give the same `tool` and the same `session_id`. Such sources, such as a
  native log and a hook (Phase 3), never add up: for each session and each kind, reports read one source.
- An adapter writes a prompt as `prompt` with actor `human` only when the invocation of the event is `interactive` or
  `unknown` and the source shows a human origin; a prompt whose source shows a human origin and whose invocation is
  neither gives a `notification` with `input_origin` `scheduled` in an event of scheduled invocation, and `scripted` in
  any other event. An input that the source shows with another origin, or that a subagent gets from the agent that
  started it, is a `notification` with its own `input_origin`. A headless prompt is such a notification with
  `input_origin` `scripted` in an event of headless invocation.
- A forked session starts with copies of records of its original, with the same native identifiers, so a copy and
  its original are one event. A session cannot have records of its own from before it existed: the original is the
  session that holds records of its own, without a copy in the other session, inside the time range of the shared
  records, and the shared events belong to it: a reading of both sessions writes each shared event once, with the
  `session_id` of the original — its own copy when it holds one, otherwise the copy of the fork with its `session_id`
  rewritten. The fork instant is the timestamp of the last shared record, and the events of the fork whose timestamp is
  at or after it carry `forked_from`; an event of an earlier timestamp carries none. When both sessions or neither hold
  records of their own in that range, the session whose identifier sorts first is the original, and the adapter warns.
  An event already in the store keeps its session (ADR 0023).
- One response that the source writes on several lines becomes one `agent_output` with the largest token counts, token
  parts, and request counts, and, for each price factor, the value of the last line of the response that gives it.
- A declared usage (Phase 2) holds at least one of `duration`, `tokens`, and `cost`; `tokens` goes only with `model`,
  and `cost` only with `currency`.
- A manual entry without an interval (Phase 2) holds `day` and `duration`, and no `start`, `end`, or `manual_mode`; a
  manual entry with an interval holds those three, and no `day` or `duration`. A reader takes the form of a manual entry
  from its fields, at any schema version; a manual entry that holds fields of both forms, or neither form whole, is a
  broken line.
- A reader ignores a field that an event holds without its companion field: in declared usage, `tokens` without
  `model`, `cost` without `currency` or `currency` without `cost`, and `start` without `end` or `end` without `start`;
  in an estimate, `list_price_cost` without `currency` or `currency` without `list_price_cost`. The rule holds only
  for these two kinds.
- Size counters are computed before the text is dropped (ADR 0016). When the source gives a patch of the change, in the
  tool result or in the tool input, they are the added and removed lines of the patch, with `size_basis` `patch`.
  Otherwise they are the lines of the new text and of the replaced text in the tool input, with `size_basis` `input`; a
  whole-file write that the source reports as a new file has zero lines removed, and one that the source does not report
  as new has lines removed absent. A `tool_call` of category `edit` whose input carries no text for the text keys of
  its tool and whose result carries no patch gets no `size_basis`; when the input names a path, the event holds
  `file_ext`
  alone. A tool call without a result, or whose result the source marks as an error, gets no size counters. An empty
  text has no lines; the lines of another text are its line breaks, plus one when the text does not end with a line
  break. The file extension is the part of the file name after its last dot, in lower case; a name without a dot, or
  whose only dot is its first character, has no file extension.
- The tool category comes from a table of the adapter; an unknown tool name gets `other`, and ingestion warns about it
  (ADR 0012, [ingestion.md](ingestion.md)). Category rules ([configuration.md](configuration.md)), matched on the tool
  name, replace the stored category at report time, so a tool that the adapter cannot know, such as a tool of an MCP
  server, can count as `edit` or `search`.
- Events are append-only. A wrong event is cancelled by a retraction; attribution changes by annotation; only a purge
  removes events (ADR 0008). Ingestion and merge never add a copy of a key that a purge lists, unless the purge names a
  corrected version and the writer version of the copy is that version or a newer one (ADR 0015). Before a purge, the
  ledger warns about the purged keys whose source no longer exists: for a source of native logs, a source of which no
  folder of native logs remains in the machine configuration; the source `ledger` always exists. No new ingestion can
  bring such keys back.

## To be confirmed

- That a real sample of a fork confirms what Keys and invariants says of the shared events and of the field
  `forked_from`. To confirm with a real sample.
- Whether a fork made with `/branch` has the structure of a fork made with `--fork-session`
  ([fork-2026-11.md](../research/fork-2026-11.md)); the changelog says that `/branch` writes a pointer, and no `/branch`
  session is tested yet. To specify with a real sample.
- Which source has precedence for each kind when two sources record the same session (for example hooks for human
  signals, native logs for token usage). To specify with the first source other than native logs (Phase 3).

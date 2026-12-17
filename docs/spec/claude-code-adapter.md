# Claude Code adapter

How the adapter `claude-code-jsonl` turns the native logs of Claude Code and Claude Desktop into events. Terms follow
[GLOSSARY.md](../../GLOSSARY.md); the rules that apply to every adapter are in [ingestion.md](ingestion.md) ›
Adapters, and the events in [event-schema.md](event-schema.md). The record types and keys below are the ones observed
in Claude Code 2.1 ([sources-2026-11.md](../research/sources-2026-11.md),
[prototype-findings-2026-11.md](../research/prototype-findings-2026-11.md)); the fixtures of the adapter test each of
them.

## Native logs

| Agent tool (`tool`) | Folder of native logs |
|---|---|
| `claude-code` | `projects/` in the configuration folder of Claude Code: the folder that the environment variable `CLAUDE_CONFIG_DIR` gives, otherwise `.claude` in the home folder of the person |
| `claude-desktop` | every `.claude/projects/` folder under `Claude/local-agent-mode-sessions/` in the application data folder of the operating system (`%APPDATA%` on Windows, `~/Library/Application Support` on macOS) |

Setup records in the machine configuration the `projects/` folder of Claude Code and the folder
`Claude/local-agent-mode-sessions/` of Claude Desktop when they exist on the machine, and the person can add more
([command-line.md](command-line.md) › Setup); a scheduled ingestion therefore does not depend on the environment
variables of the scheduler. For `claude-desktop`, every ingestion reads each `.claude/projects/` folder below the
recorded folder, so a session that starts after setup needs no new setup. Inside a folder of native logs, `<launch
folder>/<session>.jsonl` holds the records of the main agent of a session, and `<launch
folder>/<session>/subagents/agent-<agent>.jsonl` the records of one subagent; a `.jsonl` file directly in the folder of
native logs is in no launch folder and is no session. The name of the launch folder plays no part in the identity of a
session; the `cwd` of the records gives the repository identity of its events. The adapter reads all the files of a
session together ([event-schema.md](event-schema.md) › Keys and invariants).

Each line of a file is one JSON record with a `type`. A record that is not valid JSON, or that is valid JSON but no
object, produces a warning with the file and the line number, and no event. A line whose bytes are not valid UTF-8 is
such a record: the same warning and no event. The reading names the first 10 such records of a file, from this paragraph
or from Records and events, and, when the file holds more than 10, one further warning names the count of all of them. A
last line without a line break is not read, and gives no warning, while the files of the session changed within the
settle time, because Claude Code is still writing it; after the settle time it is read like any other line. A file of a
session that is gone at the reading — the agent tool deleted it after the selection found it — produces one warning that
names the file, and no event from it; the ingestion completes with the exit code for incomplete figures.

## Retention

The adapter declares the retention setting of each of its agent tools, which setup shows with its advice
([ingestion.md](ingestion.md) › Frequency):

| Agent tool | Setting | Default |
|---|---|---|
| `claude-code` | `cleanupPeriodDays` | 30 days |
| `claude-desktop` | `desktopSessionCleanupPeriodDays` (Claude Code 2.1.248 and later) | no age limit |

Both settings live in the settings files of Claude Code: `cleanupPeriodDays` in the user, project, local, and managed
settings file, `desktopSessionCleanupPeriodDays` in the user and managed settings file. `cleanupPeriodDays` has a
minimum of 1 day and cannot be off: the value `0` fails validation; `desktopSessionCleanupPeriodDays` has `0` as its
default, which sets no age limit. A native log of Claude Desktop or Cowork is not deleted by the `cleanupPeriodDays`
of the user, project, or local settings file alone: Claude Code deletes it only when it is older than both
`desktopSessionCleanupPeriodDays` and the `cleanupPeriodDays` in effect from the project files of the folder of that
session and the user settings file, with the default when none of them sets it, so the longer of the two limits
wins. When managed settings
set `cleanupPeriodDays`, or the HIPAA configuration applies, Claude Code deletes these native logs after
`cleanupPeriodDays` alone and ignores `desktopSessionCleanupPeriodDays`.

The ledger reads `cleanupPeriodDays` from the managed and user settings files and from the shared and local project
settings files of each folder that a session of the machine names as `cwd`, also one the ledger holds back; for each
folder the value in effect follows the precedence of Claude Code — managed, local project, shared project, user, then
the default — and the retention period of `claude-code` is the shortest of these values, because Claude Code deletes
native logs after a session starts in any folder, stored or not. A value given on the command line of Claude Code is
not visible to the ledger. The user settings file is
`settings.json` in the folder that holds the recorded `projects/` folder of Claude Code, because a scheduled ingestion
does not get the environment variables of the person (see Native logs). When the machine configuration records
more than one such folder, each has its user settings file, and the shortest value applies as above; for
`desktopSessionCleanupPeriodDays` the shortest value above `0` applies, and no age limit holds only when every file
gives `0` or nothing; when it records none, no user settings file gives a value. The managed settings file gives
`desktopSessionCleanupPeriodDays` when it sets it, also `0`; then the user settings files give none.

The HIPAA configuration is a setting of the organization, which Claude Code learns by fetching the policy of the
organization from the server; it leaves no file that the ledger reads, so the ledger cannot tell that it applies and
takes a managed `cleanupPeriodDays` as its only sign of it
([claude-code-hipaa-2026-11.md](../research/claude-code-hipaa-2026-11.md)). An organization that has the configuration
sets `cleanupPeriodDays` in its managed settings, as the sample of the setup guide of Claude Code does.

## Session fields

| Record key | Event field |
|---|---|
| `sessionId` | `session_id` |
| `version` | `source_format` |
| `cwd` | `cwd`, and `repo_hint` with `repo_basis` at ingestion ([ingestion.md](ingestion.md) › Repository identity) |
| `gitBranch` | `branch` |
| `entrypoint` | `invocation`: `cli` and `local-agent` are `interactive`, `sdk-cli`, `sdk-ts`, and `sdk-py` are `headless`; any other value is `unknown`, with a warning that names it when a record that carries the value reaches the mapping — a record without a valid instant, or a meta record, skips first; a record with no `entrypoint` takes the invocation of the last earlier record of its file that shows one, `unknown` when there is none, without a warning |
| `agentId` | `agent_id`: present in the records of a subagent; a record without it belongs to the main agent |

The main agent has the session identifier as `agent_id`. A subagent has the `<agent>` part of the name of its file as
`agent_id`, the same value as the `agentId` of its records, and its records belong to its session. When the same record
is in the file of the main agent and in the file of a subagent, the copy in the file of the agent that its `agentId`
names, or of the main agent when it has none, gives the event.

The tool result of an `Agent` or `Task` call links the subagent to the call: its `toolUseResult.agentId` is the
`agent_id` of the subagent, whose `parent_agent_id` is the agent of the tool call. A result that is a text, or an
object without `agentId`, names no subagent: the events of a subagent file keep the `agent_id` of its file name and
no `parent_agent_id`, and a subagent of a subagent links the same way. `subagent_mode` is `background` when
`toolUseResult.isAsync` is true or the tool input has `run_in_background` true, and `foreground` otherwise.

## Records and events

| Record | Event | Event key and fields |
|---|---|---|
| `assistant` whose `message.model` is a non-empty text that does not start with `<` | `agent_output` | native identifier `message.id`; `model`; `tokens` and `token_parts` (see Tokens); `requests` and `price_factors` (see Requests and price factors); the `timestamp` of the last line of the response |
| each item of type `advisor_message` of the `message.usage.iterations` of such a record: the usage of another model that the response called | also `agent_output` | event identifier: that of the response, then `:advisor:`, then the position of the item among the `advisor_message` items of the response, counted from 0, which is its native identifier when the response has one; `model` of the item; `tokens` from the keys of the item (see Tokens); the `timestamp` of the response |
| each `tool_use` block of an `assistant` record | `tool_call` | native identifier `tool_call:` and the `id` of the block; `call_id` is that `id`; `tool_name`; `tool_category` (see Tool categories); size counters (see Size counters) |
| a `tool_use` block of `AskUserQuestion` or `ExitPlanMode` | also `decision_request` | native identifier `decision_request:question:` or `decision_request:plan_approval:` and the `id`; `decision_type` `question` or `plan_approval`; `call_id`; at the instant of the tool call |
| each `tool_result` block of a `user` record | `tool_result` | native identifier `tool_result:` and the `tool_use_id`; `call_id` is the `tool_use_id` |
| a `tool_result` of `AskUserQuestion` or `ExitPlanMode` | also `decision`, actor `human` | native identifier `decision:question:` or `decision:plan_approval:` and the `tool_use_id`; `call_id` |
| a `tool_result` in a `user` record whose `permissionDecision.source` starts with `user` (`user_temporary`, `user_permanent`, `user_reject`) | also `decision_request` at the instant of the tool call, and `decision`, actor `human`, at the instant of the result | native identifiers `decision_request:permission:` and `decision:permission:` with the `tool_use_id`; `decision_type` `permission`; `call_id` |
| in the file of the main agent, a `user` record without `tool_result` whose `origin.kind` is `human` and whose text, after leading spaces, does not start with `[Request interrupted by user` | `prompt`, or `notification` with `input_origin` `scripted` when the invocation of the event is neither `interactive` nor `unknown` | native identifier `uuid` |
| a `user` record whose `origin.kind` is `task-notification`, `coordinator`, or `peer` | `notification` with `input_origin` `task_notification`, `coordinator`, or `peer` | native identifier `uuid` |
| `queue-operation` with `operation` `enqueue` whose `content` is a text that, after leading spaces, does not start with `<` | `queued_message` | no native identifier: the event identifier of [event-schema.md](event-schema.md) › Keys and invariants |
| in the file of a subagent, a `user` record without `tool_result` and without `origin.kind` `task-notification`, `coordinator`, or `peer` | `notification` with `input_origin` `parent`: the input that the starting agent gives to the subagent | native identifier `uuid` |
| a `user` record without `tool_result` whose text, after leading spaces, starts with `[Request interrupted by user` | also `interruption`, actor `human`; the record gives no `prompt` | native identifier `uuid` |
| each `server_tool_use` or `mcp_tool_use` block of an `assistant` record: a tool that the provider runs inside the response | `tool_call` without a tool result, complete with its response | native identifier `tool_call:` and the `id` of the block; `tool_name` is its `name` |

One decision over each record, by the rows of this table, gives both the events of the record and their event
identifiers, so the check of complete events and the writing of the events use the same identifiers.

When more than one of these rules matches a `user` record, the first gives its input event: the row of a machine origin
(`origin.kind` `task-notification`, `coordinator`, or `peer`), whether or not the record holds tool results; the rule of
the text tags of a record that has no `origin` (see below), in the file of the main agent and in the file of a subagent
alike; the parent row, in the file of a subagent; the row of the interruption; the row of the prompt. The last four need
a record without tool results; because the parent row precedes the interruption row in the file of a subagent, an
interrupted record gives an interruption only in the file of the main agent, and there the interruption replaces the
prompt and the `scripted` notification of the prompt row.

A decision that `permissionDecision.source` `config` gives is a configured rule with no time and no human signal; it
produces no event. A `permissionDecision` on a `user` record with more than one `tool_result` block produces a warning
and no decision request or decision, because it does not name its tool use. An `origin.kind` or a
`permissionDecision.source` that this specification does not name produces a warning that names the value, and no
event from that key. An `assistant` record whose model starts with `<` is a message that Claude Code writes itself, not
a response of a model, and produces no event; a record whose `message` holds no model, or an empty one, produces no
event and no warning. A record of a type that gives events whose `timestamp` is absent or is not an instant, and an
`assistant` record whose `message` is no object, produce no event and the same warning as a record that is not valid
JSON (see Native logs). Records with `isMeta` produce no event.

A `user` record that has no `origin` is a prompt, or the `scripted` notification of the prompt row, when its text, after
leading spaces, does not start with one of the tags `<task-notification`, `<local-command-stdout`,
`<local-command-caveat`, or `<system-reminder`, or with `[Request interrupted by user`; a `<task-notification` text is a
notification with `input_origin` `task_notification`, and the other tags produce no event. The adapter reads the text
only for these tests and drops it.

The record types `system`, `attachment`, `api-request`, `api-request-shape`, `api-request-blob`, `permission-mode`,
`mode`, `atis-latch`, `file-history-snapshot`, `file-history-delta`, `tools-used`, `cost-state`, `agent-name`,
`session-owner`, `bridge-session`, `pr-link`, `ai-title`, `custom-title`, and `last-prompt` produce no event. A record
type that the table and this list do not name produces one warning for each type and format version.

The native log has no record for the start or the end of a session, so the adapter writes no `session_start` or
`session_end`; a turn that the native log leaves open ends by the stale limit ([metrics.md](metrics.md) › Agent time).

## Forks

An event whose native identifier is in the files of two sessions of the reading, or that the local index holds for
another session, is a copy that a fork made; an event without a native identifier pairs with nothing. A fork of a
session that no longer changes is therefore found when only the fork is read. The adapter applies the rule of forked
sessions of [event-schema.md](event-schema.md) › Keys and invariants, and writes `forked_from` on the events of the fork
whose timestamp is at or after the fork instant.

## Complete events

The rule of [ingestion.md](ingestion.md) › Adapters applies with these conditions:

- an `agent_output` is complete when the file of its agent holds a later record that is not a line of the same
  response;
- a `tool_call`, and the `decision_request` of a permission, are complete when the tool result exists; a `tool_call`
  of a `server_tool_use` or `mcp_tool_use` block is complete when its `agent_output` is complete, because the tool runs
  inside the response;
- the events of a subagent are complete when the tool result of the `Agent` or `Task` call that started it exists,
  because that result gives their link (see Session fields);
- every other event is complete when its record exists.

## Tokens

The `message.usage` of a response gives the token counts; each category takes the largest value among the lines of
the response, and a category whose key the response does not give is absent, never zero:

| Token category | Usage key |
|---|---|
| `input` | `input_tokens` |
| `output` | `output_tokens` |
| `cache_read` | `cache_read_input_tokens` |
| `cache_write_1h` | `cache_creation.ephemeral_1h_input_tokens` |
| `cache_write_5m` | `cache_creation.ephemeral_5m_input_tokens`, or, without `cache_creation`, `cache_creation_input_tokens` minus `cache_write_1h`, with an absent `cache_write_1h` as 0 |

The top-level counts of the usage are those of the items of type `message` of `message.usage.iterations`; the usage of
an item of type `advisor_message` is in no top-level count, so the item gives its own `agent_output` (see Records and
events), with the categories that the table gives from the keys of the item. A response on several lines takes, for
each position of an item, the largest value of each category. An `advisor_message` item without `model` gives no event
and one warning of an unknown structure; so does an item of a type other than `message` and `advisor_message`.

The same usage gives the token parts of the response; each part takes the largest value among the lines of the
response, and a count of zero is not written:

| Token category | Token part | Usage key |
|---|---|---|
| `output` | `thinking` | `output_tokens_details.thinking_tokens` |

## Requests and price factors

The same `message.usage` gives the request counts and the price factors of the response (ADR 0024). Each request count
takes the largest value among the lines of the response, and a count of zero is not written; each price factor takes the
value of the last line of the response that gives it as text. A price factor of empty text is no value: the adapter
does not write it.

| Field | Name | Usage key |
|---|---|---|
| `requests` | `web_search` | `server_tool_use.web_search_requests` |
| `requests` | `web_fetch` | `server_tool_use.web_fetch_requests` |
| `price_factors` | `speed` | `speed` |
| `price_factors` | `service_tier` | `service_tier` |
| `price_factors` | `inference_geo` | `inference_geo` |

## Tool categories

Every tool name that the table does not list, such as the name of a tool of an MCP server, is `other`.

| Tool category | Native tool names |
|---|---|
| `edit` | `Edit`, `Write`, `MultiEdit`, `NotebookEdit` |
| `execute` | `Bash`, `PowerShell` |
| `read` | `Read` |
| `search` | `Grep`, `Glob` |
| `web` | `WebFetch`, `WebSearch` |
| `delegate` | `Agent`, `Task`, `SendMessage`, `SubagentHandback`, `ListAgents` |
| `decide` | `AskUserQuestion`, `ExitPlanMode` |
| `other` | `ToolSearch`, `Skill`, `TodoWrite`, `TaskCreate`, `TaskUpdate`, `TaskStop`, `Monitor`, `ListMcpResourcesTool`, `advisor` |

A tool call of the category `delegate` is a wait of the calling agent, from the tool call to its tool result: a
background subagent returns its tool result at once, so its wait is near zero ([metrics.md](metrics.md) › Agent time).
The call of `advisor` is a `server_tool_use` block with no tool result event, so it is not `delegate`.

## Size counters

The size counters of a tool call of category `edit` come from the `structuredPatch` in the `toolUseResult` of the
`user` record that holds its tool result, with `size_basis` `patch`; the `type` in that `toolUseResult` of a `Write`
(`create` or `update`) tells whether the file was new. A `structuredPatch` without hunks, and a `toolUseResult` that is
a text or null, give no patch. Without a patch the counters come from the input, with `size_basis` `input`:

| Tool | Lines added | Lines removed | File |
|---|---|---|---|
| `Edit` | `new_string` | `old_string` | `file_path` |
| `MultiEdit` | `new_string` of each item of `edits` | `old_string` of each item of `edits` | `file_path` |
| `Write` | `content` | absent, or 0 when the result says `create` | `file_path` |
| `NotebookEdit` | `new_source` | absent | `notebook_path` |

An edit call whose input carries none of the text keys of its tool (or a `MultiEdit` with an empty `edits` array)
and whose result carries no patch: the extension of the path is known but no line count is, so the event carries
`file_ext` without `size_basis`.

A result with `is_error` gets no size counters, because the edit changed no file. The file extension follows
[event-schema.md](event-schema.md) › Keys and invariants.

## To be confirmed

- The instant of a permission decision, when a hook gives it: to specify in Phase 3.
- What the native log shows about the provider (`provider_hint`) when Claude Code uses the endpoint of another
  provider. To specify with a real sample.
- Three record types of the native logs that neither the table of Records and events nor the list of the types that
  produce no event names, so that each gives one warning for each format version: `continued-in`, which names the
  session in which a session continues; `fork-context-ref`, which names an agent, the session of its parent, and the
  last record of the context of that session; and `progress`, the event of a hook with the tool call it belongs to.
  To rule: whether each produces no event, as the other types of that list do, or gives one — a session that
  continues in another session is one session or a forked session (Forks), and the event of a hook belongs to
  Phase 3. To specify with a survey of the fields of the three records, by field names only.
- The record type `api-request-route`: neither the table of Records and events nor the list of the types that produce
  no event names it, so that it gives one warning for each format version. To rule: whether it produces no event, as
  the other types of that list do, or gives one. To specify with a survey of its fields, by field names only.
- The keys `promptSource` and `turnOrigin` of a `user` record, which the table of Records and events does not read. A
  `user` record that has no `origin` and whose text is plain is a prompt by the rule of the text tags, also when its
  `turnOrigin` says `peer` or `task_notification`. To rule: the event of a `user` record that has no `origin` and whose
  `turnOrigin` is not `human`: a prompt, or a notification with `input_origin` `peer` or `task_notification`. To
  specify with a survey of the values of the two keys, by value names only.
- The answer of a question, counted twice. Two rows of the table of Records and events match the record of the
  `tool_result` of an `AskUserQuestion` call, which carries a `permissionDecision.source` that starts with `user`:
  the row of a `tool_result` of `AskUserQuestion` or `ExitPlanMode`, and the row of a `tool_result` in a `user`
  record whose `permissionDecision.source` starts with `user`. The core follows the two: one call gives two
  `decision` events and two `decision_request` events, where the prototype counts one decision. To rule: which row
  gives the event of the answer of a question, so that one call gives one decision and one decision request. To
  specify with a validation of the core against the prototype on a real sample.

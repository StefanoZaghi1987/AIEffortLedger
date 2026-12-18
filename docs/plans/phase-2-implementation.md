# Phase 2 Implementation Plan — reports of a period, token usage, and cost

Status: approved by the owner on 2026-12-14; changed on 2026-12-17 (issue #4: A1–A4 of the owner, R2 and R3 delegated)

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development (recommended) or executing-plans to
> implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Each task other than T0.0 has a
> Backlog.md task with the same id, which is created from this plan after the approval of the owner and before T0.0a,
> outside the plan; change its status only with the `backlog` command. T0.0, which each review of the plan before G0b
> runs, has none.

**Goal:** Build Phase 2 of the ledger, so that one person sees the effort and the cost of a project over a week, a
month, or a period of their choice, as `product.md` › Phase 2 scopes it, with its nine acceptance criteria met and the
ten criteria of Phase 1 still holding. In the order of that phase: reports of a period with calendar time, token usage,
and list-price cost by model, and the work items that work-item rules give; declared usage, actual cost and the division
of a subscription, and labels, with the commands that write their entries; the commands that write the rows of the
person. With them, the manual entry without an interval (ADR 0034), the commands of Phase 1 under the names of ADR 0032,
and the check that a Linux environment and its host share one store folder (O-2). Every report for a person has three
parts — the summary, the tables, and the method — in the output formats `text`, `markdown`, and `html` that `--format`
chooses (D39, D40). Beside it, the one part of a later phase that needs no evidence of Phase 2 (ADR 0026): the plugin of
Phase 3 with its hook that runs `ingest --detach`. It ships with the release that ends this phase, 0.1.2.

**Architecture:** The package of Phase 1 with one module more, `cost`, in the build order of `architecture.md` ›
Modules: `selection` → `metrics` → `attribution` → `declared`, then `cost` for `report period` only, then `reports`,
whose `text.py`, `markdown.py`, and `html.py` render the sections of one document in the three output formats that
`--format` chooses (D40), with `cli` as the only module that writes to the terminal and the only one that runs `cost`.
The plugin of Phase 3, the one part of a later phase built beside Phase 2 (ADR 0026), and the marketplace of the
repository are files of the repository beside the package: one command hook in exec form, which runs the installed
command, and that command starts a detached copy of itself. The first tasks complete the contract of Phase 1 where the
specifications state more than the code of Phase 1 holds, give the commands of Phase 1 the names of ADR 0032, take the
evidence of the native logs of December 2026 (T0.35 to T0.37), and test the install of the plugin, whose dated note
proposes how the open point of `ingestion.md` › To be confirmed closes (R1-F10).

**Tech Stack:** Python 3.11+ (standard library: `tomllib`, `zoneinfo`, `sqlite3`, `zlib`, `json`, `argparse`,
`unittest`, `subprocess`), `tzdata` at run time, `flit_core` to build, `uv` for the local virtual environment, GitHub
Actions. The plugin files are JSON and hold no code: the hook is one command in exec form.

**Spec:** `docs/spec/` (all eight files), `GLOSSARY.md`, `docs/adr/0001`–`0034`, as they are on the commit that the
owner approved with the plan, `99748c5`, which holds the rulings D2, D3, D15, D17, D18, D22, and D28–D31, those of gate
G0, the decisions O-2 and O-5, and the four rulings of gate G0b as sentences; and ADR 0035 with the sentences of the
rulings of 2026-12-17 on issue #4 (D38 to D42), which are on the branch of the execution after the approval. The plan
argues from them; when the plan and a spec disagree, the spec wins and the divergence is flagged (CLAUDE.md ›
Documents). The panel files, the review files, and the skeleton that the plan cites (among them
`owner-word-2026-12-09.md` and `cli-review-2026-12.md`), and the ids `A2x-nn` and `Q-nn` of their behaviours and
debts, are records of the workspace, outside the repository. O-2 and O-5 are two decisions of the owner of 2026-12-10,
now sentences of the specification (`ingestion.md` › Store; ADR 0034); P2-30 is a finding of 2026-11-30 whose code
fixes land in T0.31 and T2.7b.

## Global Constraints

- Python `>=3.11`. Run time: the standard library and `tzdata` only. Build: `requires = ["flit_core >=4.2,<5"]`,
  `build-backend = "flit_core.buildapi"`. Any other dependency, also for development: ask the owner first.
- Package `ai-effort-ledger`, import name `ai_effort_ledger`, one command `ai-effort-ledger` and its GUI launcher
  `ai-effort-ledgerw`, which the table `[project.gui-scripts]` of `pyproject.toml` writes beside the command (D3;
  `architecture.md` › Runtime). Static version in `[project]`; `0.1.2.dev0` until the release (T6.2).
- A version with a development mark writes to a store only when `AI_EFFORT_LEDGER_DEVELOPMENT` is `1`; otherwise every
  command that writes stops with exit code 1. `tests/support.py` sets the variable.
- Time zones only from `tzdata`: `zoneinfo.reset_tzpath(to=[])`; every report records the `tzdata` version.
- No network. No program runs inside a folder taken from a source (ADR 0004). The only programs the ledger runs: the
  schedulers in `setup` and `schedule`, `ioreg` on macOS, and, for `ingest --detach`, a copy of the installed command
  itself, with the machine-local data folder as its working folder, never the folder of the hook (`architecture.md` ›
  Runtime). The plugin changes nothing that another program owns: the ledger never writes the settings of Claude Code
  (`command-line.md` › Setup).
- No field holds text of prompts, responses, tool input, or code, or paths of files in tool input (ADR 0003, ADR 0012).
  Fixtures are written by hand with invented text; never copy text out of a native log or out of what an agent tool
  shows a person, also not into a test or a plugin file.
- Instants: RFC 3339 text in UTC with `Z` and milliseconds. Durations: whole seconds. An absent field is not written,
  never written as `null`. A cost is decimal text as in `event-schema.md` › Encoding, or `null` when it is unknown;
  the parts of a fee and of a cost that declared usage declares are in units of 0.000001; a currency is three capital
  letters `A`–`Z`, checked by its form only (D15); a provider identifier is the registered domain of the API endpoint
  of the provider, in lower case (D22).
- Module dependencies as `architecture.md` › Modules, with the row `cost` (Phase 2): `cost` depends on `events`,
  `configuration`, `days`, and `declared`; `reports` imports neither `metrics`, `attribution`, nor `cost`; `cli` runs
  `cost` for `report period` only and passes its result to `reports`. Every module other than `cli` returns warnings
  and configuration errors as values: `{"code": str, "values": dict}`. A configuration error leaves the figures of a
  report computable; a stop error stops the command (`configuration.md` › Format).
- Exit codes: 0 completed, 1 stopped with an error, 2 wrong use, 3 completed with incomplete figures
  (`command-line.md` › Exit codes). An event of a newer schema version that the report reads in part, leaves out, or
  does not use gives `newer_schema_version` and exit code 3 (ADR 0023 › Consequences; `event-schema.md` › Encoding);
  so do `model_without_price` and `model_without_provider`.
  Three warnings of actual cost leave a figure unknown and keep the exit code 0.
- Every warning and stop code of `command-line.md` › JSON documents and › Exit codes has an English and an Italian text
  in `language`, and `tests/test_language.py::test_codes_are_the_table_of_the_spec` lists it by hand: a task that adds
  a code edits that test.
- Every entry kind that a task adds to the person configuration is listed by `config show` (`_entries` of
  `cli/store_actions.py`), in the order of `configuration.md` › Format, and the task asserts it through `config show`,
  as T1.4a does for `work_item_rule` (criterion 8).
- Lock: 10 minutes. Local index: SQLite in WAL mode; the `busy_timeout` of SQLite: 30 seconds.
- PEP 8, lines at most 99 columns, type hints on public functions, English docstrings, names from `GLOSSARY.md`;
  `tests/style.py` names the words of `architecture.md` › Tests. No identifier, also a parameter or a test name, holds a
  word that `GLOSSARY.md` lists under _Avoid_, such as `command`: `words` for an argument list, `action` for what the
  command line runs, `program` for the name of an executable and `executable` for its path. A new concept gets an entry
  in `GLOSSARY.md` before it appears in code (CLAUDE.md › Language and terms).
- Tests: `unittest`, temporary folders only, never the native logs, the store, or the configuration of the machine.
  Full run: `python -I -m unittest discover -s tests`, in `.venv` with `uv pip install -e .`. The failing test is
  written before the code of every task.
- Every `cwd` that a test or the benchmark ingests, or reads the settings of the agent tool for, is a folder below its
  temporary folder: `support.write_session` takes it, and `support.copy_fixture` sets it in the copy of a fixture.
- The report tests compare an output with its expected file through `support.normalize`: it masks the absolute paths
  inside the temporary folders, the number of bytes read, the chained hash of each segment, and every `tzdata`
  version. A test gives invented shipped rows, or invented models with rows of the person, so that no expected file
  holds a price of a release (`architecture.md` › Tests).
- A task that adds a figure to a report adds it to the summary of the report, and to its method when the quantity is
  new (`command-line.md` › Output).
- Every test method, `setUp`, and `tearDown` is written with `-> None`; the test stubs of this plan leave it out to
  stay short.
- A function that builds a path for a `system` builds it as `PureWindowsPath` for `"Windows"` and `PurePosixPath`
  otherwise; only the running system turns it into `Path`, resolves it, or checks that it exists.
- Markdown prose at most 120 columns. One local commit per task, except T0.33 and T0.34, whose marks say why; a push
  only at gate G4, on the word of the owner; the squash into `master`, the tag, and its push are the owner's.
- Privacy of the repository (CLAUDE.md › Privacy): no tracked file holds a personal absolute value, a real folder
  name, or an internal project name; examples use neutral names such as `D:\Work\Product`, `project-a`, and
  `provider-a.example`, under the domain that RFC 2606 reserves for examples. The dated notes of `docs/research/` hold
  ratios only, except the run times and the processor of the benchmark; the address of the repository is not repeated
  in this plan.
- A divergence between a spec and the code, or between two spec files, is flagged, not resolved: one dated line in
  `~/.claude/escalations.md` and an item in the `To be confirmed` section of the spec; the task is written to the
  present spec text, marked `[flag]`, and stops at that point until the owner rules.

## Decisions this plan takes

Each one is a choice that the specifications leave open. A decision of class `OWNER` is a real trade-off, a contract,
or a ruling reopened: the owner ruled each of the eleven in a panel of 2026-12-04, and the section "Answers" of its
panel file is final. A decision of class `OWNER (delegated)` is a ruling of 2026-12-09 that the owner gave to the
controller, to take autonomously as the best, cleanest, and most general (`owner-word-2026-12-09.md`, items 2, 3,
and 5); the rulings file `cli-review-2026-12.md` is final, and each of these rulings is a sentence of the specification
on `HEAD`. A decision of class `DEFAULT` is a conventional choice: it stands as the skeleton or the review of the plan
recommends, and the owner confirms the set with the plan. A decision of class `PANEL` waited for the panel of gate
G0: D34 was ruled there on 2026-12-09. The rows D38 to D42 are the rulings of 2026-12-17 on issue #4: four of the
owner (A1 to A4) and one by delegation (R2, R3), each a sentence of the specification on the branch of the execution.
The rulings D2, D3, D10, D15, D17, D18, D22, D28, D29, D30, and D31 are already sentences of the specification on
`HEAD`; a `DEFAULT` decision that fixes a name, a module, or a rule of a page (D4, D5, D14, D21, D33, D36, D37)
becomes one sentence of the section that its row names, in the task that first applies it. An ADR is written only
for a decision that is hard to reverse, surprising, and a real trade-off (CLAUDE.md › Documents): of the decisions of
this plan, only D28, D31, and D38 are such, and they opened ADR 0032, ADR 0033, and ADR 0035; a later one can be
opened on the word of the owner.

| Id | Question | Ruling | Source |
|---|---|---|---|
| D1 | Escalation 1,095 (Q-07): a permission that a configured rule answers. Does the task T0.17 of the skeleton stay? | T0.17 and the group Q-07 leave the plan: `metrics.md` › Blocked time already rules that such a permission gives no decision request and no decision, so there is no input to test; the escalation closes by the text. The id T0.17 stays unused: no task is renumbered | Panel A (`OWNER`) |
| D2 | Q-19: which stop when the ledger finds no absolute path of the installed command? | The stop error `installed_command_not_found` (`program`), exit code 1, in `schedule create`, before the scheduler runs; in `setup` the warning of the same code: no entry is created, and setup goes on with step 7 — the two forms of `scheduler_failed` (`command-line.md` › Exit codes, `ingestion.md` › Frequency) | Panel A (`OWNER`); sentence on `HEAD` |
| D3 | Q-18: which mechanism keeps the Windows entry of the scheduled ingestion without a visible window? | The GUI launcher `ai-effort-ledgerw`, from `[project.gui-scripts]`; the Windows entry runs it when it is beside the command, and the command otherwise; the logon type `InteractiveToken` stays; a test runs `main` with no output streams; the hand check of the release covers it (T6.2) | Panel A (`OWNER`); `hidden-window-2026-12.md` › 9; sentence on `HEAD` |
| D4 | Which module starts the detached copy, and which writes `last_detached.json`? | `platform` starts the detached process (the Modules row of `platform` gains "the detached start of a command"); `cli` writes `last_detached.json` inside `stores/<store>/` of the machine-local data folder (`architecture.md` › Files of a machine) | Skeleton (`DEFAULT`) |
| D5 | How does the copy of `ingest --detach` know that it is the copy? | An environment variable that the command sets for its copy; its name is a sentence of `architecture.md` › Runtime | Skeleton (`DEFAULT`) |
| D6 | Which Windows start flags, and what of a job object that holds the copy? | `DETACHED_PROCESS \| CREATE_NEW_PROCESS_GROUP \| CREATE_BREAKAWAY_FROM_JOB`, and a second start without the last flag when the job object refuses a breakaway | Skeleton (`DEFAULT`) |
| D7 | `ref` and `sha` of the marketplace entry before the release 0.1.2 | T0.33 pins `ref` to `feat-phase-2-implementation`, the branch of the execution (G0, P3), and `sha` to the commit of the plugin files; gate G2: the owner pushes the branch; T0.34 installs from GitHub; T6.4 (release step 6) moves both to the tag. The pin names the branch of the execution, and changes with it when the owner names another branch | Panel A (`OWNER`); the branch by G0, P3 (ruled 2026-12-09) |
| D8 | The test install with a development version, which writes no store | Claude Code is started for the test with `AI_EFFORT_LEDGER_DEVELOPMENT=1`, in a temporary home of the host (`USERPROFILE`, `LOCALAPPDATA`, `APPDATA`, as T0.0b Step 3 sets them; the sessions keep the real `USERPROFILE` when Claude Code does not start under the temporary one: T0.34 Step 3), on a temporary store set by `setup --store --schedule no --native-logs claude-code=<temp>/projects`. No file of the person changes: the `setup` writes its machine configuration in the temporary home, and the scheduled ingestion of the person reads its own. The implementer prepares the world and puts it back; nothing is restored by copy and no `setup` of the person runs after (Steps 2 to 4 of T0.34, which Steps 2 and 3 of T6.2 repeat) | Skeleton (`DEFAULT`); revised by review 3 (W-F23), which the owner confirms with the plan |
| D9 | The whole history of a work item: new queries, or an index format 2? | One query by kind (annotation, manual entry, declared usage, confirmation) at any instant, filtered by work item in Python, and `session_events` for the annotated sessions; `intervals_between` takes its kinds; no new index format | Panel C (`OWNER`) |
| D10 | Q-08: new SQL indexes without a new index format; and an index that another version of the ledger wrote, which keeps the reading of the reader that wrote it | `CREATE INDEX IF NOT EXISTS` at open; `INDEX_FORMAT` stays 1. The table `meta` gains `writer_version`, the writer version of the ledger that wrote the index, written at each build; `_ensure_schema` gives True, and `update` wipes the index and builds it again, when the column is missing or when its value differs from the writer version of the running ledger. The sentence is in `architecture.md` › Local index | Skeleton (`DEFAULT`); the trigger ruled by the owner at gate G0b (2026-12-14); sentence on `HEAD` |
| D11 | The pipeline of `report period`, for criterion 1 | `report period` computes the day figures of the period without the idle-gap figures, then one light read of the outputs of each billing period (the fields of cost only), then `cost`; one SPEED TASK, T1.7a, in M1 before the cost tasks (the stream is sorted once; the budget is measured by the benchmark script); the benchmark runs by hand after the cost tasks, at T5.4 (G5); an index format with cost columns only if that run fails. A month of 30 seconds or more in Step 5 of T1.14 or of T2.17 goes into the report and to the owner at the next G4, who chooses to go on to G5 (T5.4) or to take the fallback of D11 now | Panel C (`OWNER`) |
| D12 | The warning channel of the person configuration (ADR 0030) | A field `warnings` at the end of `PersonConfiguration`, empty by default | Skeleton (`DEFAULT`) |
| D13 | Growth of the NamedTuples that the code builds by position | New fields at the end, with defaults (`Selection`, `Metrics`, `BucketFigures`, `PersonConfiguration`, and the dataclass `ReportParameters`) | Skeleton (`DEFAULT`) |
| D14 | "Valid on its date" of a price row (`metrics.md` › Cost): the local day or the UTC date | The local day of the output, as the `from` of a row is a local date and cost sources use the local day; one sentence in `metrics.md` › Cost | Skeleton (`DEFAULT`) |
| D15 | "A currency as an ISO 4217 code" (`configuration.md` › Writes): the form or membership | Three capital letters `A`–`Z`; one check for events, `config add`, and the reader | Panel B (`OWNER`); sentence on `HEAD` |
| D16 | The decimals of `--list-price-cost` and of a multiplier | Closed by the text, no edit: both take any number of decimals; at most six only for a fee and for a cost that declared usage declares, whose parts are divided (`command-line.md` › Form) | Panel B (`OWNER`) |
| D17 | An estimate with `list_price_cost` and no `currency` | Reversed on 2026-12-17 by ADR 0035: no estimate is recorded, so no event holds `list_price_cost`; the rule of the companion fields stays for declared usage alone, as one sentence in `event-schema.md` › Keys and invariants: a reader ignores a field held without its companion — `tokens`/`model`, `cost`/`currency`, `start`/`end` (T2.1) | Panel B (`OWNER`); sentence on `HEAD` |
| D18 | The reach of `--first-day-of-week` and the record of an older frozen report | Every command that computes figures takes it and records it (`metrics.md` › Reproducibility); `changed` compares only the members that both report records hold; tests with a record of 0.1.1 | Panel B (`OWNER`); sentence on `HEAD` |
| D19 | Does schema version 3 carry the kind `estimate` in T2.1? | Reversed on 2026-12-17 by ADR 0035: schema version 3 holds the kind `declared_usage` alone, which T2.1 adds with its fields; no kind `estimate` exists and no command writes one | Skeleton (`DEFAULT`) |
| D20 | The part of `configuration_entry_unknown` and of `machine_cannot_read_entry` | The reader rule in P2.1 (T1.1); `machine_cannot_read_entry` in M4 (T4.2) | Skeleton (`DEFAULT`) |
| D21 | The "newest event" of a machine for `machine_cannot_read_entry` | The last complete line of the newest segment of the machine, read from the store without the index; "newest" is latest in the order of appends | Skeleton (`DEFAULT`) |
| D22 | The shipped rows of 0.1.2: which models, which provider identifier, which date | Release step 2 reads the price pages of Anthropic and of Z.ai (G6); shipped rows for both; models `glm-*` belong to the provider `z.ai`; the Anthropic row gives a multiplier to `inference_geo` `not_available` too; a provider identifier is the registered domain of the API endpoint of the provider, in lower case | Panel C (`OWNER`); identifier on `HEAD` |
| D23 | The store of one year of the benchmark | The existing option `--days 365`, the same sessions a day; the configuration of Phase 2 is written by the script | Skeleton (`DEFAULT`) |
| D24 | The survey of three record types (`claude-code-adapter.md` › To be confirmed) | The copy of the native logs of December 2026 is the real sample: T0.35 surveys the fields of the three records by field names only and proposes a ruling for each; T0.38 lands the rulings, with `[flag]` | Skeleton (`DEFAULT`); the evidence by R1 and R5 of 2026-12-17 (issue #4) |
| D25 | How `cost` reaches `Attribution` and `Bucket` | Through the names that `declared` re-exports; the Modules row of `cost` stays as it is | Skeleton (`DEFAULT`) |
| D26 | The key that `render` reads to know the period document | A key that only the period document holds (`list_price_totals`), tested before `person` | Skeleton (`DEFAULT`) |
| D27 | The place of the recording of an estimate (4a) | Reversed on 2026-12-17 by ADR 0035: no estimate is recorded and Phase 4 leaves the roadmap; M4 stays after M3 in the order of the ids, with the first version of each entry and the warning for a machine that cannot read it (T4.1, T4.2) | Skeleton (`DEFAULT`) |
| D28 | The grammar of the command line: `timesheet <day>` uses a noun as a verb, and the declared events have three top-level words (`annotate`, `entries`, `retract`) and one top-level noun for each kind (`entry add`, `usage add`) | One group for the declared events: `declared add <kind>` (`annotation`, `manual-entry`, `usage`), `declared list <day>`, `declared retract <event_uid>`; `timesheet <day>` becomes `timesheet show <day>`; `timesheet confirm`, `timesheet retract`, `report timesheet`, and every other command keep their names; no alias: an old name stops with exit code 2, as any unknown command does; the README and the notes of release 0.1.2 list the renames. T0.0a renames the commands of Phase 1 and creates the group; T2.4 adds the kind `usage` under `declared add` | Controller, 2026-12-09, R1 (`OWNER (delegated)`); ADR 0032; sentence on `HEAD` |
| D29 | In which order does `--help` list the commands? | In the order of the table of `command-line.md` › Commands, the daily commands first: `sessions`, `timesheet`, `declared`, `report`, `frozen`; then `config`, `ingest`; then `setup`, `schedule`, `machine`, `purge`, `index`, `version`; `arguments.py` declares them in that order, and a test of the help pins it (T0.0a) | Controller, 2026-12-09, R2 (`OWNER (delegated)`); sentence on `HEAD` |
| D30 | R3-F09: a repeatable option that gives one value for each key, with one key given twice | The command stops with `wrong_value`, whose `key` is the option and whose `value` is the second value: `--set` (after names resolve to identifiers; a change from 0.1.1, where the last value won), `--label`, `--tokens`, `--token-price`, `--request-price`, `--multiplier`; `--native-logs` and the `--key` of `purge` give lists and do not change. The point leaves the panel of G0 (T0.0a, T2.3, T2.4, T3.1) | Controller, 2026-12-09, R3 (`OWNER (delegated)`); sentence on `HEAD` |
| D31 | Where does a work item come from when the person declares none? The branch is in the events of a session, and a work item comes today only from a declared event | The work-item rule `[[work_item_rule]]` of the person configuration: the conditions of an identity rule (`repository`, `folder`, `branch`, `from`, `to`, at least one) and an optional `work_item`; it gives a matching event of a session the work item `work_item`, or the branch of the event, in the project that attribution gives the event; the most specific matching rule wins, and a tie is the configuration error `work_item_rule_conflict`; an annotation wins over the rule; the first version that accepts the entry is 0.1.2; `config add work-item-rule` appends it; the rules are part of the report record (T1.4a, T1.4b, T4.1, T4.2, T5.2) | Controller, 2026-12-09, R4 (`OWNER (delegated)`); ADR 0033; sentence on `HEAD` |
| D32 | R2-F14: the form of a value of a price factor in the tests, and the order of the names in `unpriced` of `model_without_price` | `speed=turbo` is an invented value of an open set of values of a price factor; the names in `unpriced` come in the order of their texts in Unicode code points, as the groups of a label key do: the same on every machine and after a merge (T1.9, Step 3) | Review R2-F14 (`DEFAULT`) |
| D33 | R1-F07: `ingest --detach` when the ledger finds no absolute path of the installed command | The stop error `installed_command_not_found` (`program`), exit code 1, as `schedule create` stops for the same condition (D2); no copy starts. T0.31 writes the sentence in `command-line.md` (the row of `ingest`, and the paragraph after the table of stop errors that names where the code is the stop form) and its test | Review R1-F07 (`DEFAULT`) |
| D34 | R3-F12: the values of the codes of Phase 2, which the specification does not name; they are part of the contract of the JSON documents | The values that the plan gives each code: `configuration_entry_unknown` (`key`, `file`, `line`; T1.1); `model_without_provider` (`model`; T1.8); `model_without_price` (`model`, `unpriced`; T1.9); `work_item_rule_conflict` (`first`, `second`, `event`, as `identity_rule_conflict` has them; a rule reads `line <n> (<work_item>)`, or `line <n>` for a rule without `work_item`; T1.4b); `cost_source_conflict` (`first`, `second`, `model`), `output_without_cost_source` (`model`, `count`, `first`, `last`; G0, P4), and `imported_cost_unknown` (`cost_source`; T2.12); `billing_period_open` (`cost_source`, `first`, `last`; T2.13, T2.17); `billing_period_mixed_currency` (`cost_source`, `first`, `last`, `currencies`; T2.16); `machine_cannot_read_entry` (`machine`, `machine_label`, `version`, `entry`; T4.2). The tasks build to these values | Review R3-F12 (`PANEL` at G0, batch P6; ruled 2026-12-09) |
| D35 | How does `report period` select, at any instant, the events of the sessions whose events a work-item rule gives a work item that has an active day in the period (`architecture.md` › Data flow, on `HEAD`)? | `report period` finds the sessions of a work-item rule through a SQL index on `json_extract(event, '$.branch')`, partial on `state = 'event'`, created at the update as the indexes of T0.13 are, with `INDEX_FORMAT` 1 (D10): one `GLOB` statement for each branch pattern; a rule without `work_item` selects its branch alone, and a rule that no branch narrows names every session. The events of those sessions are read at any instant, and attribution gives each event its work item. The benchmark guards it (D37). Stated in T1.6 Step 4 | Controller, 2026-12-09 (`DEFAULT`); sentence on `HEAD` |
| D36 | Where do the notes of a release live? No page of the specification names them (`architecture.md` › Release names the tag alone), and ADR 0032 says that the notes of release 0.1.2 list each rename | The notes of a release are the body of its annotated tag, whose subject names the version, as `v0.1.0` and `v0.1.1` hold the subject alone: the plan of a phase prepares the notes, and the person publishes them with the tag. T6.2 Step 5a writes the sentence in `architecture.md` › Release (step 4) | Controller, 2026-12-09 (`DEFAULT`; the flag of writer A3) |
| D37 | What does the store of the benchmark hold for the whole history of a work item (D35)? `product.md` › Phase 2 (criterion 1) and `architecture.md` › Tests list what that store holds and name no work-item rule | The store of the benchmark holds also one work-item rule that every session matches (`branch = "main"`, the branch of every invented session); on a store of more than 30 days (the store of one year) the rule takes also `work_item = <the annotated work item>`, because the annotation gives every event that work item and wins over a rule without `work_item`. So the whole history of that work item holds every session, and the branch path runs on the store of one year: the widest selection, under the 30 seconds of criterion 1. T1.7a Step 5a writes the sentence in both pages | Controller, 2026-12-09 (`DEFAULT`; the flag of writer A2) |
| D38 | Does the plan still record an estimate? | No estimate is recorded and Phase 4 leaves the roadmap (ADR 0035): M4 keeps T4.1, the first version that accepts each entry, and T4.2; T4.3 to T4.5 leave; T2.1 adds `declared_usage` alone; D17, D19 and D27 are reversed | The owner, 2026-12-17 (issue #4, A1) |
| D39 | What does a report for a person hold, and who reads it first? | Three parts: the summary, the tables, the method (`command-line.md` › Output); before G3 three fresh readers answer the six questions on the first text of `report period` | The controller by delegation, 2026-12-17 (issue #4, R2, R3) |
| D40 | In which forms does a command write a report for a person? | `text`, `markdown` and `html` by `--format`; the sections of the document are the one source of the three renderings (`reports/markdown.py`, `reports/html.py`); PDF by the print of the HTML; no package | The owner, 2026-12-17 (issue #4, A2) |
| D41 | Which sessions count, and what does a report say of what it does not read? | Every session that runs on a machine of the person counts; the method of each report says its coverage; a cloud thread stays out until the person declares it. The note of T0.36 and the check of the owner prepare the rule of the adapter | The owner, 2026-12-17 (issue #4, A3) |
| D42 | Which code checks enter the project? | None by this plan: T0.37 runs four tools one time through `uvx`, outside the repository, and its dated note decides adopt, reject or defer for each | The owner, 2026-12-17 (issue #4, A4, R6) |

## Gates

A gate needs the owner. The task that holds it stops at the gate until the owner answers. The eleven `OWNER` decisions
and the four `OWNER (delegated)` decisions are ruled (table above); no gate reopens one. Its panel ruled the five
points of gate G0 on 2026-12-09:

1. P1, `N-62`: a command that takes `<project>` takes also the name that a report shows (`command-line.md` › Form).
   It reaches every command that takes `<project>`: `declared add annotation`, `declared add manual-entry`, the `--set`
   of `timesheet confirm`, and `declared add usage`. T0.13a changes their shared reader.
2. P2, `N-53`: `newer_schema_version` warns for a line of a newer schema version that has its instant in the period of
   the report, or that is among the events that the report reads (`event-schema.md` › Encoding). T0.16 builds the
   rule; T1.6 and T2.14 ask it for the rows of their reads at any instant.
3. P3, the branch of the execution (R1-F01, R4-F01): answer (B). A fresh review reads this plan first, and its
   findings are fixed; the owner approves the plan; then, on the word of the owner (gate G0b), this plan goes into
   `master` as one commit, the branch `feat-phase-2-plan` is deleted, and `feat-phase-2-implementation` starts from
   `master` and holds the code (D7).
4. P4, `output_without_cost_source` (R4-F03): one warning for each model, inside the period of the report, names the
   model, the count, and the first and the last local day (`command-line.md` › JSON documents; `metrics.md` › Cost).
   T2.12 builds it.
5. P6, one batch of wording: the values of the codes of Phase 2 are those of D34 (R3-F12), with the values of P4; the
   examples of `configuration.md` › Format name `provider-a.example`, and so do the examples of this plan.

The point P5, the rule for a key given twice (R3-F09), left the panel before G0: D30 rules it.

| Gate | Task | What the owner gives |
|---|---|---|
| G0 | before T0.0a | Met on 2026-12-09: the panel ruled P1, P2, P3, P4, and the batch P6 (the list above). The ruled sentences are in the specification, the tasks are written to them, and no task waits for G0 |
| G0b | before T0.0a | Met on 2026-12-14 and 2026-12-15. The first word, on 2026-12-14: after the fresh review of this plan and its fixes, the owner approved the plan and ruled the items that the review flagged in the specification and that stopped a task between two gates (T0.26 Step 3; T1.9, T1.14 Step 1, and T2.9; T2.16 Step 3; T2.1 Step 4): each ruling closed its item and went into the specification, the `[flag]` of their tasks went, and no task stops for them. The Status line names that approval, and the hash of › Spec the commit of the specification that the owner approved with the plan. Between the two words, the Backlog tasks were created from this plan on `feat-phase-2-plan`: TASK-75 to TASK-171, one by task other than T0.0, in the order of the plan, in the milestones m-10 to m-16 (M0 to M6). The second word, on 2026-12-15: the plan and its Backlog tasks went into `master` as one commit, `feat-phase-2-plan` was deleted, and `feat-phase-2-implementation` starts from `master` (G0, P3) |
| G1 | T0.4 | Met on 2026-12-04: the dated research note `docs/research/hidden-window-2026-12.md` landed, and D3 is ruled; T0.4 needs nothing more |
| G2 | T0.34 | A push of the branch (D7); then the two `claude plugin` commands, the install of Claude Code in the distribution and the three test sessions of Claude Code (on the host, one with the default of `ledger_command` and one with the given value; one in the environment), which the owner runs from the world and the file of commands that the implementer prepares (T0.34 Steps 2 and 3; `## Execution`), giving each yes or no; then the rulings of the two edits of the specification that the note of the task proposes; on a failure, what becomes of the plugin and of criterion 7 (`product.md` › Phase 2 › End of the phase). A failure, and the rulings of the two edits, hold only T5.1, T6.2, and T6.4; the tasks that do not depend on T0.34 start and land beside it (the owner, 2026-12-18) |
| G3 | T1.15 | Approval of the first expected text file of `report period`, after three fresh readers have answered the six questions on it (D39; Step 6, then Step 7 of T1.15), before the other files copy its layout |
| G4 | T0.34, T1.19, T2.20, T3.2, T4.2, T5.5 | Whether to push the branch after the milestone; on yes, the six jobs of the workflow pass before the next task |
| G5 | T5.4 | A run of the benchmark on a laptop, for criterion 1 |
| G6 | T6.1 | The research note of the shipped prices, from primary sources, and the rows that ship (D22); a run of the benchmark of the release on a laptop (Step 4 of T6.1): its seconds go in the dated note, and a missed target is the owner's decision — a fix on a branch, or a ruling that accepts the seconds |
| G7 | T6.2 | The check of criterion 7 by hand on a machine, with the plugin from the working tree, and the commands of the check of release step 3 (Step 2 of T6.2): the install of the version; `ingest` on a temporary store; `setup --schedule yes` with `--time`, then `schedule show`; then the machine back as it was, by `setup --store <the store folder of the person>` or `schedule remove`. The owner runs them and the two sessions of Claude Code (the host, the environment) from the world and the file of commands that the implementer prepares, who puts the world back (T6.2 Steps 2 and 3; `## Execution`); before the gate, the implementer ran again, with the release, the eight clauses of T0.0b Step 4 on two systems (O-2) |
| G8 | before T6.1; T6.3 | The squash into `master`, so that the commits of a release are on the default branch; then the tag `v0.1.2` and its push |

## Review Focus

Inputs that the specs imply and that no acceptance criterion names. Each line names the task that holds its test.

1. The GUI launcher, started by the Task Scheduler, has no console, so its standard output and its standard error can
   be `None`: `main` writes nothing to a stream that is `None`, warns nothing for that, and still returns the exit code
   of the command (D3; T0.4, a test that runs `main` with `sys.stdout` and `sys.stderr` set to `None`). The hand check
   of T6.2 covers the launcher that the installer wrote, on a machine.
2. A frozen report that 0.1.1 wrote: its record holds no first day of the week, no price table, and no provider table.
   A report of 0.1.2 read against it shows no row of `changed` for a member that one record alone holds, and shows the
   version of the ledger (D18; T1.16, with tests on a record of 0.1.1; T0.23 for the version).
3. A label whose text holds `=`: `--label "topic=a=b"` gives the label key `topic` and the text `a=b`, because the value
   splits at its first `=`; `--set "project-a=01:30"` keeps its rule and splits at its last `=` (`command-line.md` ›
   Form; T2.3, the reader of the label; the split of `--set` does not change).
4. A person configuration that holds a key that the version does not know — a key inside an entry, or a key of the
   `[report]` table: every command that reads the file goes on with the other keys and warns
   `configuration_entry_unknown`; a value of a known key that the reader cannot accept still makes the file unreadable,
   with the line of the entry (ADR 0030; T1.1).
5. A currency outside ISO 4217, such as a mistyped code: it passes the check of D15, which is by form only, and the
   report shows it as a total of its own, because a report shows one total for each currency (D15; T1.4 for the check
   of `config add` and of the reader; T1.10 for the totals).
6. A copy of `ingest --detach` on Windows that a job object holds: the start carries `CREATE_BREAKAWAY_FROM_JOB`, and
   when the job object refuses the breakaway the start runs again without that flag (D6; T0.30).
7. A `--set` that names one project twice, once by its name and once by its identifier: the two resolve to one
   identifier, so the command stops with `wrong_value`, whose `key` is `--set` and whose `value` is the second value
   (D30; T0.0a).
8. A name of 0.1.1, such as `annotate`, `entries`, or `timesheet <day>` with a day: it stops with exit code 2 and the
   code that the command line gives an unknown command; no alias exists (D28; T0.0a).
9. An event of a session with no branch, which a work-item rule without `work_item` matches: it takes no work item from
   the rule; an event with no project takes no work item from any rule, with no warning (D31; T1.4b).

## File structure

The package keeps the layout of Phase 1 (`architecture.md` › Project structure): one module or subpackage for each row
of Modules, and a subpackage where a module has more than one responsibility. One file has one responsibility; the
`__init__.py` of a subpackage holds the public names that other modules use, and nothing else imports from its inner
files. The script that joins the plan makes the table below from the `**Files:**` lines of the tasks, which are the
truth: one row for each module, in the build order, with the files that its tasks create and change and the tasks;
then the rows of the other files of the repository, the tests among them, of the documentation, and of the plugin, in
the order of the first task that touches them. The section "Files by task" at the end of the plan lists the same files
task by task.

| Module | Files created | Files changed | Tasks |
|---|---|---|---|
| `events` | — | `src/ai_effort_ledger/events.py` | T0.1, T0.2, T0.16, T2.1, T2.4, T2.4a |
| `platform` | `src/ai_effort_ledger/platform/detached.py` | `src/ai_effort_ledger/platform/identity.py`, `src/ai_effort_ledger/platform/zones.py`, `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`, `src/ai_effort_ledger/platform/detached.py` | T0.3, T0.4, T0.25, T0.26, T0.30, T0.31 |
| `repository` | — | `src/ai_effort_ledger/repository/objects.py`, `src/ai_effort_ledger/repository/discovery.py`, `src/ai_effort_ledger/repository/__init__.py` | T0.5 |
| `language` | — | `src/ai_effort_ledger/language.py` | T0.0a, T0.6, T0.9, T0.25, T0.26, T0.31, T1.1, T1.2, T1.4b, T1.8, T1.9, T1.12, T1.15, T1.15a, T1.15b, T1.18, T2.2, T2.3, T2.4, T2.4a, T2.5, T2.7a, T2.11, T2.12, T2.16, T2.17, T2.19, T3.1, T4.2, T5.1 |
| `configuration` | — | `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/configuration/values.py` | T0.7, T0.8, T0.31, T1.1, T1.2, T1.3, T1.4, T1.4a, T1.6, T2.2, T2.10, T2.11, T3.1, T3.2, T4.1 |
| `store` | — | `src/ai_effort_ledger/store/segments.py`, `src/ai_effort_ledger/store/__init__.py` | T1.15, T4.2 |
| `adapters` | — | `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `src/ai_effort_ledger/adapters/claude_code/reading.py`, `src/ai_effort_ledger/adapters/claude_code/completeness.py`, `src/ai_effort_ledger/adapters/claude_code/retention.py`, `src/ai_effort_ledger/adapters/claude_code/tables.py`, `src/ai_effort_ledger/adapters/claude_code/subagents.py` | T0.2, T0.9, T0.10, T0.11, T0.12, T0.38 |
| `index` | — | `src/ai_effort_ledger/index.py` | T0.13, T0.13a, T0.14, T0.16, T1.6, T2.1, T2.5, T2.14 |
| `days` | — | `src/ai_effort_ledger/days.py` | T0.8, T1.3 |
| `ingestion` | — | `src/ai_effort_ledger/ingestion/run.py`, `src/ai_effort_ledger/ingestion/state.py` | T0.9, T0.15 |
| `selection` | — | `src/ai_effort_ledger/selection.py` | T0.16, T1.6, T2.6, T2.7a, T2.14 |
| `metrics` | `src/ai_effort_ledger/metrics/usage.py` | `src/ai_effort_ledger/metrics/human.py`, `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/metrics/agent.py`, `src/ai_effort_ledger/metrics/classes.py` | T0.12, T1.5, T1.7a, T2.7a, T2.7b |
| `attribution` | — | `src/ai_effort_ledger/attribution/names.py`, `src/ai_effort_ledger/attribution/__init__.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/attribution/rules.py`, `src/ai_effort_ledger/attribution/annotations.py` | T0.13a, T0.18, T1.4b, T1.5, T1.7a, T2.7a, T2.7b, T2.8, T2.18, T2.19 |
| `declared` | — | `src/ai_effort_ledger/declared.py` | T0.19, T0.21, T1.7, T1.7a, T1.13, T2.7, T2.7a, T2.7b, T2.8 |
| `setup` | — | `src/ai_effort_ledger/setup.py` | T0.4, T0.25, T0.26, T0.29, T1.1, T5.1 |
| `cost` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`, `src/ai_effort_ledger/cost/list_price.py`, `src/ai_effort_ledger/cost/figures.py`, `src/ai_effort_ledger/cost/shipped.py`, `src/ai_effort_ledger/cost/sources.py`, `src/ai_effort_ledger/cost/billing.py` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`, `src/ai_effort_ledger/cost/list_price.py`, `src/ai_effort_ledger/cost/billing.py`, `src/ai_effort_ledger/cost/figures.py`, `src/ai_effort_ledger/cost/shipped.py` | T1.8, T1.9, T1.10, T1.11, T2.9, T2.12, T2.13, T2.15, T2.16, T2.17, T6.1 |
| `reports` | `src/ai_effort_ledger/reports/markdown.py`, `src/ai_effort_ledger/reports/html.py` | `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/reports/record.py` | T0.20, T0.21, T0.22, T0.23, T0.24, T1.13, T1.14, T1.15, T1.16, T1.17, T1.15a, T1.15b, T1.18, T2.5, T2.7a, T2.8, T2.10, T2.17, T2.19 |
| `cli` | — | `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/cli/output.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `src/ai_effort_ledger/cli/figures.py` | T0.0a, T0.4, T0.8, T0.9, T0.13a, T0.25, T0.26, T0.31, T1.1, T1.2, T1.3, T1.4a, T1.7a, T1.10, T1.12, T1.13, T1.14, T1.15, T1.16, T1.17, T1.15b, T1.18, T2.2, T2.3, T2.4, T2.4a, T2.5, T2.8, T2.11, T2.17, T2.19, T3.1, T3.2, T4.2, T5.1 |
| Files of the repository | `tests/fixtures/expected/en/declared-add-annotation_measured_day.txt`, `tests/fixtures/expected/en/declared-add-annotation_measured_day.json`, `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.txt`, `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.json`, `tests/fixtures/expected/en/declared-list_annotations.txt`, `tests/fixtures/expected/en/declared-list_annotations.json`, `tests/fixtures/expected/en/declared-list_declared_day.txt`, `tests/fixtures/expected/en/declared-list_declared_day.json`, `tests/fixtures/expected/en/declared-retract_annotations.txt`, `tests/fixtures/expected/en/declared-retract_annotations.json`, `tests/fixtures/expected/en/timesheet-show_annotations.txt`, `tests/fixtures/expected/en/timesheet-show_annotations.json`, `tests/fixtures/expected/en/timesheet-show_declared_day.txt`, `tests/fixtures/expected/en/timesheet-show_declared_day.json`, `tests/fixtures/expected/en/timesheet-show_measured_day.txt`, `tests/fixtures/expected/en/timesheet-show_measured_day.json`, `tests/fixtures/expected/en/timesheet-show_parallel_agents.txt`, `tests/fixtures/expected/en/timesheet-show_parallel_agents.json`, `tests/fixtures/expected/en/help_declared-add-annotation.txt`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/en/help_declared-list.txt`, `tests/fixtures/expected/en/help_declared-retract.txt`, `tests/fixtures/expected/en/help_timesheet-show.txt`, `tests/fixtures/expected/it/declared-add-annotation_measured_day.txt`, `tests/fixtures/expected/it/declared-add-annotation_measured_day.json`, `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.txt`, `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.json`, `tests/fixtures/expected/it/declared-list_annotations.txt`, `tests/fixtures/expected/it/declared-list_annotations.json`, `tests/fixtures/expected/it/declared-list_declared_day.txt`, `tests/fixtures/expected/it/declared-list_declared_day.json`, `tests/fixtures/expected/it/declared-retract_annotations.txt`, `tests/fixtures/expected/it/declared-retract_annotations.json`, `tests/fixtures/expected/it/timesheet-show_annotations.txt`, `tests/fixtures/expected/it/timesheet-show_annotations.json`, `tests/fixtures/expected/it/timesheet-show_declared_day.txt`, `tests/fixtures/expected/it/timesheet-show_declared_day.json`, `tests/fixtures/expected/it/timesheet-show_measured_day.txt`, `tests/fixtures/expected/it/timesheet-show_measured_day.json`, `tests/fixtures/expected/it/timesheet-show_parallel_agents.txt`, `tests/fixtures/expected/it/timesheet-show_parallel_agents.json`, `tests/fixtures/expected/it/help_declared-add-annotation.txt`, `tests/fixtures/expected/it/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/it/help_declared-list.txt`, `tests/fixtures/expected/it/help_declared-retract.txt`, `tests/fixtures/expected/it/help_timesheet-show.txt`, `tests/fixtures/expected/en/help_declared-add.txt`, `tests/fixtures/expected/it/help_declared-add.txt`, `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_timesheet-confirm.txt`, `tests/fixtures/expected/en/help_timesheet-retract.txt`, `tests/fixtures/expected/it/help_timesheet-retract.txt`, `tests/fixtures/expected/en/config-add_project.txt`, `tests/fixtures/expected/en/config-add_project.json`, `tests/fixtures/expected/en/config-add_work_item.txt`, `tests/fixtures/expected/en/config-add_work_item.json`, `tests/fixtures/expected/en/config-add_category_rule.txt`, `tests/fixtures/expected/en/config-add_category_rule.json`, `tests/fixtures/expected/it/config-add_project.txt`, `tests/fixtures/expected/it/config-add_project.json`, `tests/fixtures/expected/it/config-add_work_item.txt`, `tests/fixtures/expected/it/config-add_work_item.json`, `tests/fixtures/expected/it/config-add_category_rule.txt`, `tests/fixtures/expected/it/config-add_category_rule.json`, `tests/fixtures/expected/en/report-timesheet_retraction.txt`, `tests/fixtures/expected/en/report-timesheet_retraction.json`, `tests/fixtures/expected/en/report-day_retraction.txt`, `tests/fixtures/expected/en/report-day_retraction.json`, `tests/fixtures/expected/it/report-timesheet_retraction.txt`, `tests/fixtures/expected/it/report-timesheet_retraction.json`, `tests/fixtures/expected/it/report-day_retraction.txt`, `tests/fixtures/expected/it/report-day_retraction.json`, `tests/test_platform_detached.py`, `tests/fixtures/expected/en/ingest-detach_started.txt`, `tests/fixtures/expected/en/ingest-detach_started.json`, `tests/fixtures/expected/it/ingest-detach_started.txt`, `tests/fixtures/expected/it/ingest-detach_started.json`, `tests/test_ingestion_detach.py`, `tests/test_plugin.py`, `tests/fixtures/claude_code/turn_origin.jsonl`, `tests/fixtures/claude_code/question_permission.jsonl`, `tests/fixtures/expected/en/config-add_work_item_rule.txt`, `tests/fixtures/expected/en/config-add_work_item_rule.json`, `tests/fixtures/expected/it/config-add_work_item_rule.txt`, `tests/fixtures/expected/it/config-add_work_item_rule.json`, `tests/test_cost.py`, `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt`, `tests/fixtures/expected/en/report-period_frozen_period.json`, `tests/fixtures/expected/en/report-period_manual_entries.json`, `tests/fixtures/expected/it/report-period_frozen_period.json`, `tests/fixtures/expected/it/report-period_manual_entries.json`, `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`, `tests/fixtures/expected/en/report-period_frozen_period.txt`, `tests/fixtures/expected/en/report-period_manual_entries.txt`, `tests/fixtures/expected/it/report-period_frozen_period.txt`, `tests/fixtures/expected/it/report-period_manual_entries.txt`, `tests/fixtures/expected/en/frozen-list_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-list_frozen_period_report.json`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-list_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-list_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/en/report-timesheet_measured_day.md`, `tests/fixtures/expected/it/report-timesheet_measured_day.md`, `tests/fixtures/expected/en/report-timesheet_measured_day.html`, `tests/fixtures/expected/it/report-timesheet_measured_day.html`, `tests/fixtures/expected/en/report-day_measured_day.md`, `tests/fixtures/expected/it/report-day_measured_day.md`, `tests/fixtures/expected/en/report-day_measured_day.html`, `tests/fixtures/expected/it/report-day_measured_day.html`, `tests/fixtures/expected/en/report-period_frozen_period.md`, `tests/fixtures/expected/it/report-period_frozen_period.md`, `tests/fixtures/expected/en/report-period_frozen_period.html`, `tests/fixtures/expected/it/report-period_frozen_period.html`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.md`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.md`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.html`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.html`, `tests/fixtures/expected/en/report-period_frozen_period_report.txt`, `tests/fixtures/expected/en/report-period_frozen_period_report.json`, `tests/fixtures/expected/it/report-period_frozen_period_report.txt`, `tests/fixtures/expected/it/report-period_frozen_period_report.json`, `tests/fixtures/expected/en/help_declared-add-usage.txt`, `tests/fixtures/expected/it/help_declared-add-usage.txt`, `tests/fixtures/text/entries-declared-usage-en.txt`, `tests/fixtures/text/entries-manual-entry-day-en.txt`, `tests/fixtures/text/period-declared-en.txt`, `tests/fixtures/expected/en/report-period_actual_cost.txt`, `tests/fixtures/expected/en/report-period_actual_cost.json`, `tests/fixtures/expected/it/report-period_actual_cost.txt`, `tests/fixtures/expected/it/report-period_actual_cost.json`, `tests/fixtures/expected/en/report-period_by_label.txt`, `tests/fixtures/expected/en/report-period_by_label.json`, `tests/fixtures/expected/it/report-period_by_label.txt`, `tests/fixtures/expected/it/report-period_by_label.json`, `tests/samples.py`, `tests/test_samples.py`, `tests/test_codes.py`, `tests/fixtures/expected/en/<command>_<store>.txt`, `tests/fixtures/expected/en/<command>_<store>.json`, `tests/fixtures/expected/it/<command>_<store>.txt`, `tests/fixtures/expected/it/<command>_<store>.json`, `tests/fixtures/expected/en/help_<command>.txt`, `tests/fixtures/expected/it/help_<command>.txt`, `tests/test_benchmark.py` | `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/support.py`, `tests/test_store_machines.py`, `tests/benchmark.py`, `tests/fixtures/expected/en/help_main.txt`, `tests/fixtures/expected/it/help_main.txt`, `tests/test_events.py`, `tests/test_adapter_claude_code.py`, `tests/test_privacy.py`, `tests/fixtures/expected/en/declared-list_annotations.json`, `tests/fixtures/expected/en/declared-list_declared_day.json`, `tests/test_platform.py`, `pyproject.toml`, `tests/test_package.py`, `tests/test_repository.py`, `tests/test_language.py`, `tests/fixtures/text/timesheet-it.txt`, `tests/test_configuration.py`, `tests/test_days.py`, `GLOSSARY.md`, `tests/test_ingestion.py`, `tests/test_metrics.py`, `tests/test_scenarios.py`, `tests/test_index.py`, `tests/test_attribution.py`, `tests/test_selection.py`, `tests/test_declared.py`, `tests/test_reports.py`, `tests/fixtures/text/day-en.txt`, `tests/fixtures/expected/en/report-day_annotations.json`, `tests/fixtures/expected/en/report-day_annotations.txt`, `tests/fixtures/expected/en/report-day_declared_day.json`, `tests/fixtures/expected/en/report-day_declared_day.txt`, `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`, `tests/fixtures/expected/en/report-day_frozen_period.json`, `tests/fixtures/expected/en/report-day_frozen_period.txt`, `tests/fixtures/expected/en/report-day_manual_entries.json`, `tests/fixtures/expected/en/report-day_manual_entries.txt`, `tests/fixtures/expected/en/report-day_measured_day.json`, `tests/fixtures/expected/en/report-day_measured_day.txt`, `tests/fixtures/expected/en/report-day_parallel_agents.json`, `tests/fixtures/expected/en/report-day_parallel_agents.txt`, `tests/fixtures/expected/it/report-day_annotations.json`, `tests/fixtures/expected/it/report-day_annotations.txt`, `tests/fixtures/expected/it/report-day_declared_day.json`, `tests/fixtures/expected/it/report-day_declared_day.txt`, `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt`, `tests/fixtures/expected/it/report-day_frozen_period.json`, `tests/fixtures/expected/it/report-day_frozen_period.txt`, `tests/fixtures/expected/it/report-day_manual_entries.json`, `tests/fixtures/expected/it/report-day_manual_entries.txt`, `tests/fixtures/expected/it/report-day_measured_day.json`, `tests/fixtures/expected/it/report-day_measured_day.txt`, `tests/fixtures/expected/it/report-day_parallel_agents.json`, `tests/fixtures/expected/it/report-day_parallel_agents.txt`, `tests/fixtures/expected/en/report-day-freeze_measured_day.json`, `tests/fixtures/expected/en/report-day-freeze_measured_day.txt`, `tests/fixtures/expected/it/report-day-freeze_measured_day.json`, `tests/fixtures/expected/it/report-day-freeze_measured_day.txt`, `tests/test_frozen_files.py`, `tests/fixtures/expected/it/frozen-show_frozen_period.json`, `tests/fixtures/expected/it/frozen-show_frozen_period.txt`, `tests/fixtures/expected/it/report-timesheet_frozen_period.json`, `tests/fixtures/expected/it/report-timesheet_frozen_period.txt`, `tests/test_setup.py`, `tests/fixtures/expected/en/setup_first.json`, `tests/fixtures/expected/en/setup_second.json`, `tests/fixtures/expected/en/schedule-show_entry.json`, `tests/fixtures/expected/en/schedule-show_no_entry.json`, `tests/fixtures/expected/it/setup_first.json`, `tests/fixtures/expected/it/setup_second.json`, `tests/fixtures/expected/it/schedule-show_entry.json`, `tests/fixtures/expected/it/schedule-show_no_entry.json`, `tests/fixtures/expected/en/help_ingest.txt`, `tests/fixtures/expected/it/help_ingest.txt`, `tests/test_platform_detached.py`, `prototype/survey.py`, `prototype/validate.py`, `tests/fixtures/claude_code/no_event_types.jsonl`, `tests/fixtures/expected/en/config-show_annotations.json`, `tests/fixtures/expected/en/config-show_annotations.txt`, `tests/fixtures/expected/en/config-show_name_conflict.json`, `tests/fixtures/expected/en/config-show_name_conflict.txt`, `tests/fixtures/expected/en/help_timesheet-show.txt`, `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/en/help_sessions.txt`, `tests/fixtures/expected/en/help_report-timesheet.txt`, `tests/fixtures/expected/en/help_report-day.txt`, `tests/fixtures/expected/it/config-show_annotations.json`, `tests/fixtures/expected/it/config-show_annotations.txt`, `tests/fixtures/expected/it/config-show_name_conflict.json`, `tests/fixtures/expected/it/config-show_name_conflict.txt`, `tests/fixtures/expected/it/help_timesheet-show.txt`, `tests/fixtures/expected/it/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_sessions.txt`, `tests/fixtures/expected/it/help_report-timesheet.txt`, `tests/fixtures/expected/it/help_report-day.txt`, `tests/test_cost.py`, `tests/fixtures/expected/en/report-period_frozen_period.json`, `tests/fixtures/expected/en/report-period_manual_entries.json`, `tests/fixtures/expected/it/report-period_frozen_period.json`, `tests/fixtures/expected/it/report-period_manual_entries.json`, `tests/test_store.py`, `tests/fixtures/text/timesheet-en.txt`, `tests/fixtures/text/timesheet_day-en.txt`, `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt`, `tests/fixtures/expected/en/help_frozen-show.txt`, `tests/fixtures/expected/it/help_frozen-show.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/en/help_config-add.txt`, `tests/fixtures/expected/it/help_config-add.txt`, `tests/fixtures/expected/en/help_declared-add-annotation.txt`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/it/help_declared-add-annotation.txt`, `tests/fixtures/expected/it/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/en/help_declared-add.txt`, `tests/fixtures/expected/it/help_declared-add.txt`, `tests/fixtures/expected/en/report-timesheet_manual_entries.json`, `tests/fixtures/expected/en/report-timesheet_manual_entries.txt`, `tests/fixtures/expected/it/report-timesheet_manual_entries.json`, `tests/fixtures/expected/it/report-timesheet_manual_entries.txt`, `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`, `tests/fixtures/text/period-declared-en.txt`, `tests/fixtures/expected/en/report-period_frozen_period.txt`, `tests/fixtures/expected/it/report-period_frozen_period.txt`, `tests/fixtures/expected/en/report-period_manual_entries.txt`, `tests/fixtures/expected/it/report-period_manual_entries.txt`, `tests/fixtures/expected/en/report-period_frozen_period_report.txt`, `tests/fixtures/expected/en/report-period_frozen_period_report.json`, `tests/fixtures/expected/it/report-period_frozen_period_report.txt`, `tests/fixtures/expected/it/report-period_frozen_period_report.json`, `tests/fixtures/expected/en/setup_first.txt`, `tests/fixtures/expected/it/setup_first.txt`, `tests/fixtures/expected/en/setup_second.txt`, `tests/fixtures/expected/it/setup_second.txt`, `tests/samples.py`, `tests/test_samples.py`, `tests/fixtures/expected/en/annotate_measured_day.txt` (deleted), `tests/fixtures/expected/en/annotate_measured_day.json` (deleted), `tests/fixtures/expected/en/entry-add_measured_day.txt` (deleted), `tests/fixtures/expected/en/entry-add_measured_day.json` (deleted), `tests/fixtures/expected/en/entries_annotations.txt` (deleted), `tests/fixtures/expected/en/entries_annotations.json` (deleted), `tests/fixtures/expected/en/entries_declared_day.txt` (deleted), `tests/fixtures/expected/en/entries_declared_day.json` (deleted), `tests/fixtures/expected/en/retract_annotations.txt` (deleted), `tests/fixtures/expected/en/retract_annotations.json` (deleted), `tests/fixtures/expected/en/timesheet_annotations.txt` (deleted), `tests/fixtures/expected/en/timesheet_annotations.json` (deleted), `tests/fixtures/expected/en/timesheet_declared_day.txt` (deleted), `tests/fixtures/expected/en/timesheet_declared_day.json` (deleted), `tests/fixtures/expected/en/timesheet_measured_day.txt` (deleted), `tests/fixtures/expected/en/timesheet_measured_day.json` (deleted), `tests/fixtures/expected/en/timesheet_parallel_agents.txt` (deleted), `tests/fixtures/expected/en/timesheet_parallel_agents.json` (deleted), `tests/fixtures/expected/en/help_annotate.txt` (deleted), `tests/fixtures/expected/en/help_entry-add.txt` (deleted), `tests/fixtures/expected/en/help_entries.txt` (deleted), `tests/fixtures/expected/en/help_retract.txt` (deleted), `tests/fixtures/expected/en/help_timesheet.txt` (deleted), `tests/fixtures/expected/it/annotate_measured_day.txt` (deleted), `tests/fixtures/expected/it/annotate_measured_day.json` (deleted), `tests/fixtures/expected/it/entry-add_measured_day.txt` (deleted), `tests/fixtures/expected/it/entry-add_measured_day.json` (deleted), `tests/fixtures/expected/it/entries_annotations.txt` (deleted), `tests/fixtures/expected/it/entries_annotations.json` (deleted), `tests/fixtures/expected/it/entries_declared_day.txt` (deleted), `tests/fixtures/expected/it/entries_declared_day.json` (deleted), `tests/fixtures/expected/it/retract_annotations.txt` (deleted), `tests/fixtures/expected/it/retract_annotations.json` (deleted), `tests/fixtures/expected/it/timesheet_annotations.txt` (deleted), `tests/fixtures/expected/it/timesheet_annotations.json` (deleted), `tests/fixtures/expected/it/timesheet_declared_day.txt` (deleted), `tests/fixtures/expected/it/timesheet_declared_day.json` (deleted), `tests/fixtures/expected/it/timesheet_measured_day.txt` (deleted), `tests/fixtures/expected/it/timesheet_measured_day.json` (deleted), `tests/fixtures/expected/it/timesheet_parallel_agents.txt` (deleted), `tests/fixtures/expected/it/timesheet_parallel_agents.json` (deleted), `tests/fixtures/expected/it/help_annotate.txt` (deleted), `tests/fixtures/expected/it/help_entry-add.txt` (deleted), `tests/fixtures/expected/it/help_entries.txt` (deleted), `tests/fixtures/expected/it/help_retract.txt` (deleted), `tests/fixtures/expected/it/help_timesheet.txt` (deleted) | T0.0a, T0.0b, T0.1, T0.2, T0.3, T0.4, T0.5, T0.6, T0.7, T0.8, T0.9, T0.10, T0.11, T0.12, T0.13, T0.13a, T0.14, T0.15, T0.16, T0.18, T0.19, T0.20, T0.21, T0.22, T0.23, T0.24, T0.25, T0.26, T0.27, T0.28, T0.29, T0.30, T0.31, T0.32, T0.33, T0.35, T0.38, T1.1, T1.2, T1.3, T1.4, T1.4a, T1.4b, T1.5, T1.6, T1.7, T1.7a, T1.8, T1.9, T1.10, T1.11, T1.12, T1.13, T1.14, T1.15, T1.16, T1.17, T1.15a, T1.15b, T1.18, T1.19, T2.1, T2.2, T2.3, T2.4, T2.4a, T2.5, T2.6, T2.7, T2.7a, T2.7b, T2.8, T2.9, T2.10, T2.11, T2.12, T2.13, T2.14, T2.15, T2.16, T2.17, T2.18, T2.19, T2.20, T3.1, T3.2, T4.1, T4.2, T5.1, T5.1a, T5.2, T5.3, T5.4, T5.6, T6.1, T6.2, T6.3 |
| Documentation | `docs/research/wsl-store-folder-check-<YYYY-MM>.md`, `docs/research/plugin-test-install-<YYYY-MM>.md`, `docs/research/native-log-survey-2026-12.md`, `docs/research/validation-2026-12.md`, `docs/research/claude-projects-2026-12.md`, `docs/research/code-checks-2026-12.md`, `docs/samples/worked_example/timesheet-show.txt`, `docs/samples/worked_example/report-day.txt`, `docs/samples/worked_example/report-day.md`, `docs/samples/worked_example/report-day.html`, `docs/samples/worked_example/report-timesheet.txt`, `docs/samples/worked_example/report-timesheet.md`, `docs/samples/worked_example/report-timesheet.html`, `docs/samples/actual_cost/report-period.txt`, `docs/samples/actual_cost/report-period.md`, `docs/samples/actual_cost/report-period.html`, `docs/samples/frozen_period_report/frozen-show.txt`, `docs/samples/frozen_period_report/frozen-show.md`, `docs/samples/frozen_period_report/frozen-show.html`, `docs/guide/how-it-works.md`, `docs/guide/workflows.md`, `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`, `docs/research/shipped-rows-v0.1.2-<YYYY-MM>.md` | `README.md`, `docs/spec/ingestion.md`, `docs/spec/command-line.md`, `docs/spec/claude-code-adapter.md`, `docs/spec/event-schema.md`, `docs/spec/architecture.md`, `docs/spec/product.md`, `docs/spec/metrics.md`, `docs/spec/configuration.md`, `docs/research/benchmark-v0.1.2-<YYYY-MM>.md` | T0.0a, T0.0b, T0.9, T0.12, T0.13a, T0.30, T0.31, T0.34, T0.35, T0.36, T0.37, T0.38, T1.7a, T1.8, T1.15a, T1.15b, T4.2, T5.1a, T5.5, T5.6, T6.1, T6.2 |
| Plugin | `plugin/.claude-plugin/plugin.json`, `plugin/hooks/hooks.json`, `.claude-plugin/marketplace.json` | `.claude-plugin/marketplace.json`, `plugin/.claude-plugin/plugin.json` | T0.33, T0.34, T6.2, T6.3, T6.4 |

What the table does not say of the files that no module builds:

- `pyproject.toml`: the table `[project.gui-scripts]` with `ai-effort-ledgerw` (T0.4); the release version 0.1.2 (T6.2)
  and the next version `0.1.3.dev0` (T6.3).
- `README.md`: the names of ADR 0032 and the daily example `timesheet show today` (T0.0a); the plugin and its two
  commands, the GUI launcher (T5.5); the worked example of a day, in the terms of the glossary and with the three
  parts of a report (T5.1a); the page of arrival of the documentation, with the guide in `docs/guide/` (T5.6); the
  version of the release in › Install (T6.2).
- `GLOSSARY.md`: an entry for each new concept, before the code that uses it names it.
- `docs/spec/`: one sentence for each `DEFAULT` decision of the table that fixes a name or a rule (D4, D5, D14, D21,
  D33, D36, D37), in the task that first applies it; the sentence of D40 in the row `reports` of `architecture.md` ›
  Modules (T1.15b); the two sentences of T0.12 in `claude-code-adapter.md` and `event-schema.md` (an event whose
  record shows no invocation takes the last one shown), which the owner ruled in the third review of the
  specification; the rulings that T0.38 lands in `claude-code-adapter.md`, each an item of › To be confirmed that
  closes and a sentence of the body; the dated note of T0.34 proposes, with `[flag]`, the two edits that would close
  the open point of `ingestion.md` › To be confirmed, and the owner rules them at G2 (R1-F10); only Step 6 of T0.34
  edits `docs/spec/ingestion.md` and `docs/spec/architecture.md`, as the owner rules at G2, beside a flag (T0.0b
  Step 6). Each divergence found during the phase is flagged in › To be confirmed of its page, never resolved by a
  task.
- `docs/research/`: the dated note of the test install (T0.34); the notes of the evidence of December 2026 — the
  survey of the native logs and the validation (T0.35), the projects of Claude (T0.36), and the code checks (T0.37) —;
  the note of the check of two systems on one store folder, written only when a clause failed (T0.0b Step 6); the note
  of the benchmark of the release, of the shipped rows, and of the hand checks (T6.1, T6.2); the note of the panel of
  prices that G6 needs (T6.1). A note holds ratios only, except the run times and the processor of the benchmark.
- `docs/samples/`: the sample reports, made from the fixture stores by `tests/samples.py` and read before they land;
  the script runs by hand before a release (T5.1a).
- `docs/guide/`: the guide of the documentation of the solution, `how-it-works.md` and `workflows.md`, with their
  diagrams and their samples (T5.6).
- `.github/workflows/tests.yml` does not change.

Tests (`tests/`):

- `support.py`: one builder `_build_<name>` for each new fixture store, its period in `FIXTURE_PERIODS`, the invented
  shipped rows, and the makers of the events of schema version 3.
- The test file of each module of the table (`test_events.py`, `test_platform.py`, `test_repository.py`,
  `test_configuration.py`, `test_store.py`, `test_adapter_claude_code.py`, `test_index.py`, `test_days.py`,
  `test_ingestion.py`, `test_selection.py`, `test_metrics.py`, `test_attribution.py`, `test_declared.py`,
  `test_setup.py`, `test_reports.py`, `test_frozen_files.py`, `test_store_machines.py`, `test_order.py`),
  `test_package.py` for the version and the GUI launcher, and `test_language.py` for each new code.
- New: `test_platform_detached.py` (the detached start, T0.30), `test_ingestion_detach.py` (the copy of
  `ingest --detach`, T0.32), `test_plugin.py` (the plugin files and the pin, T0.33), `test_cost.py` (the module `cost`,
  from T1.8), `test_samples.py` (the samples of the reports, T5.1a; the guide, T5.6), `test_codes.py` (one fixture
  store by code of Phase 2, T5.2), and `test_benchmark.py` (the probes of criterion 1, T5.4).
- `test_scenarios.py`: the scenarios of P2.1 and of P2.2 computed by hand (T1.19, T2.20).
- `test_reports_output.py`, `test_cli.py`, `test_privacy.py`: the report tests of Phase 2 and the privacy test over the
  fields of schema version 3 (T0.27, T0.28, T5.3).
- `fixtures/claude_code/`: one new hand-written native log for each new case of the adapter (T0.10, T0.11); a `user`
  record without `origin` by value of `turnOrigin`, and one record of each ruled type (T0.38).
- `fixtures/expected/<en|it>/`: one pair of files, text and JSON, for each new report test; the help of each new
  command and option.
- `benchmark.py`: the store of one year through the existing option `--days` (T1.7a); the timed command
  `report period --month` and the configuration of Phase 2 that the script writes (T1.14, T2.17); the probes of
  criterion 1 stay in `test_benchmark.py` (T5.4).
- `samples.py`: the sample reports of `docs/samples/` from the fixture stores, run by hand before a release (T5.1a);
  the samples of the guide (T5.6).

## Execution

- Mode (proposed; the owner confirms it with the approval of the plan): subagent-driven, as in Phase 1. For each task
  a fresh writer agent and a fresh reviewer agent; the reviewer compares the task with the spec sections of its
  **Spec** line before the next task starts; one review of the whole branch at the end. The owner answers the gates
  G0, G0b, and G1–G8 and nothing else: no task asks a question between two gates, and a task that meets a divergence
  flags it and stops. The exceptions, the other questions to the owner outside a gate: Step 2 of T0.37, which asks the
  owner for the first run of `uvx`, a command of the network, and waits for his yes or for the four versions; Step 0
  of T5.5, which recommends `/effort xhigh` to the owner for the acceptance walk and waits until the owner sets it,
  before the walk starts (R4-F13); Step 6 of T5.6, which asks the owner, in one panel, for the metadata of the
  repository; Step 1 of T6.1, which asks the owner to push `master` and waits; Step 3 of T6.4, which asks the owner
  to push `master` and waits; and Step 4 of T6.4, which asks the owner, in one panel with the exact list, whether to
  delete the branches that the squash merged.
- A check on the computer of the owner has two runners (T0.0b, T0.34, T0.37, T6.2). The implementer builds the world
  in temporary homes (D8), runs every step that needs none of the three below, reads the stores, and puts the world
  back. The owner runs, at the gate, what a subagent cannot run: a command of the network (a push, the two
  `claude plugin` commands, an install, the first run of `uvx`); a session of Claude Code; and a command that changes
  the store or the scheduled entry of the machine of the owner (the check of release step 3: `architecture.md` ›
  Release). Each comes from a file of commands that the implementer prepares, every command able to run as it is
  written; the owner gives each yes or no of the list.
- A task that adds no interface of the package has no Interfaces block, or an Interfaces block that names only the
  test classes or helpers it produces; its steps differ from the five-step shape on purpose: the tests (T0.27, T0.28,
  T5.2, T5.3, T5.4: its test of the builders of the probe is a regression test, and its change is the printed result
  of a script that no test runs), the scenarios (T1.19, T2.20), the process tasks (T0.0, T0.0b, T0.34, T5.5,
  T6.1–T6.4), the tasks of the master (T0.35, T0.36, T0.37: the master of the execution runs each with a helper
  subagent, never a writer in a wave), the documentation (T5.1a, T5.6), the comments and docstrings (T0.29).
  T0.5, which adds an interface, holds a Step 6 after its checkpoint: three rules that its tests pin, two of the reader
  of a `config`, one of the walk of the packs.
- Each task: write the failing tests, run them and see them fail, write the code, run the task's tests, then the full
  suite, then `python -I tests/style.py`, set the Backlog task to Done with the `backlog` command, then the checkpoint.
- Checkpoint: one local commit on the branch of the execution, with the code, the tests, and the Backlog task file of
  the task; the message starts with `Task T<m>.<n>:`. A push only at gate G4, on the word of the owner. The branch of
  the execution is `feat-phase-2-implementation` (D7; G0, P3): it starts from `master` after the squash of this plan
  (gate G0b), and one squash of its commits into `master` follows at gate G8.
- Gate G4: after T0.34, T1.19, T2.20, T3.2, T4.2, and T5.5, ask the owner whether to push the branch; on yes, push and
  check that the six jobs of the workflow pass before the next task.
- Run one test file: `python -I -m unittest discover -s tests -p "test_cost.py"`; one test: add `-k <name>`.
- The rule of T0.0 (Q-60): the table below names, for each acceptance criterion of Phase 2, the pages between the
  criterion and its tasks. The review of the plan walks each criterion from its page through those pages to its tasks
  and to the tests that its tasks name; a gap found is flagged in the review, never resolved by the reviewer. T5.5
  walks the same table again at the end of the phase, against the tests as they are.
- The benchmark script runs by hand more than once (D11): in Step 5 of T1.14, on the store of one year that T1.7a
  builds; in Step 5 of T2.17, when the division of a subscription first runs; and again at T5.4 and at T6.1. A run
  before T6.1 reports its seconds to the owner in the session only; they go into a tracked file with the dated note
  of T6.1.
- The tasks marked `[gate]` stop at their gate.
  A step marked `[flag]` stops its task at that step until the owner rules (see Global Constraints).
  A task marked `[master]` is run by the master of the execution with a helper subagent, never by a writer in a wave;
  its line **Covers:** says so (T0.35, T0.36, T0.37).
  The id T0.17 is unused (D1).

### Milestones

| Milestone | Content | Tasks | Gate |
|---|---|---|---|
| M0 | The names of ADR 0032 and the order of the help (T0.0a); the contract of Phase 1 completed where the specifications state more than the code holds; the `ingest --detach` that the plugin needs; the name that a report shows for a project (T0.13a); the check of two systems on one store folder (O-2, T0.0b); the plugin files; the test install; the evidence of the native logs of December 2026 and the projects of Claude (T0.35, T0.36), the code checks through `uvx` (T0.37), and the adapter after their rulings (T0.38) | T0.0, T0.0a, T0.0b, T0.1–T0.38 with T0.13a (T0.0 has no commit; T0.17 is unused) | G0b before T0.0a; G2 at T0.34; G4 after T0.34 |
| M1 | P2.1: the reader rule of ADR 0030, the first day of the week, weeks and months, the price and provider rows, the work-item rule (T1.4a, T1.4b), token usage, calendar time, the module `cost` with the list-price cost, `report period` with its text of three parts, record, and frozen reports; the summary and the method on the reports of a day (T1.15a); `--format markdown` and `html` (T1.15b) | T1.1–T1.19 with T1.4a, T1.4b, the speed task T1.7a of D11, and T1.15a, T1.15b | G3 at T1.15; G4 after T1.19 |
| M2 | P2.2: schema version 3, labels, `declared add usage`, declared usage, cost sources, actual cost and the division of a subscription, `--by-label`, the manual entry without an interval (O-5, ADR 0034) | T2.1–T2.20 with T2.4a, T2.7a, and T2.7b | G4 after T2.20 |
| M3 | P2.3: `config add price`, `config add model-provider` | T3.1–T3.2 | G4 after T3.2 |
| M4 | The first version of each entry and the warning for a machine that cannot read it: `first_version` of each entry, the case `[[work_item_rule]]`; `machine_cannot_read_entry` | T4.1–T4.2, after M3 in the order of the ids (D27) | G4 after T4.2 |
| M5 | End of the phase: setup step 6 and the plugin, the worked example and the samples of the reports (T5.1a), the fixture stores of the codes, the report tests, the benchmark, the acceptance walk, the documentation of the solution (T5.6) | T5.1–T5.6 with T5.1a | G5 at T5.4; G4 after T5.5 |
| M6 | Release 0.1.2 | T6.1–T6.4 | G8 before T6.1 and at T6.3; G6 at T6.1; G7 at T6.2 |

The parts P2.1, P2.2, and P2.3 are an order of work, not of releases: all of them and the plugin ship in 0.1.2
(`product.md` › Phases).

### Criterion → task map

Each row names the tasks whose tests prove the criterion, the pages between the criterion and the tasks, and the tests:
the test files that the tasks name in their **Files:** lines, or whose expected files they change, each test named in
Step 1 of its task. The tasks that only build what the tests check stay unlisted; T0.0 (the rule of the walk) and T5.5
(the walk) touch every criterion and prove none.

| Criterion | Pages | Tasks | Tests |
|---|---|---|---|
| C1 The benchmark | `product.md` › Phase 2 (1); `architecture.md` › Tests (the benchmark), › Data flow (the whole history of a work item; the outputs of a billing period); `metrics.md` › Calendar time, › Cost | T0.13, T1.6, T1.7a, T1.14, T2.14, T2.17, T5.4, T6.1 (the note) | `tests/test_index.py::TestPeriodIndexes::test_the_queries_of_a_period_read_the_indexes` (T0.13); `tests/test_selection.py` (T1.6: `test_the_history_of_a_work_item_comes_from_the_whole_store`, `test_newer_is_true_for_a_newer_line_that_the_history_reads`; T2.14: `test_billing_usage_covers_the_periods_outside_the_report`), `tests/test_index.py::test_agent_outputs_between_reads_the_cost_fields_only` (T2.14); `tests/test_declared.py::test_day_figures_without_the_idle_gaps` and `tests/test_cli.py::test_the_figures_of_a_period_without_the_idle_gaps_equal_the_others` (T1.7a); the timed command `report period --month` of `tests/benchmark.py` (T1.14) and the subscription of its configuration (T2.17), each measured by hand in Step 5; `tests/test_benchmark.py::PhaseTwoStoreTests::test_the_month_of_the_store_divides_the_fee` (T5.4); the run by hand of `tests/benchmark.py` (G5), and the dated note (T6.1) |
| C2 Sums of a period | `product.md` › Phase 2 (2); `command-line.md` › Reports, › Output, › JSON documents (`report period`); `metrics.md` › Attribution, › Calendar time, › Cost | T1.3, T1.5, T1.10, T1.12, T1.13, T1.14, T1.15, T2.8, T2.17, T2.20, T5.3 | `tests/test_days.py` (T1.3), `tests/test_metrics.py` and `tests/test_attribution.py::test_token_usage_by_bucket_adds_up_to_the_person` (T1.5), `tests/test_cost.py::test_the_figures_of_the_buckets_add_up_to_the_person` (T1.10), `tests/test_cli.py` (T1.12–T1.14, T2.17), `tests/test_reports.py` (T1.13: `test_the_parts_add_up_to_the_person_over_a_period`, `test_the_reports_of_two_periods_add_up_to_their_union`; T1.14: `test_the_list_price_cost_adds_up_like_the_tokens`; T1.15, T2.8, T2.17), `tests/test_cost.py::test_the_buckets_add_up_to_the_person_for_each_row` (T2.17), `tests/test_scenarios.py::SubscriptionScenario` (T2.20: `test_the_actual_cost_of_two_periods_adds_up_to_their_union`, the reports of two periods of actual cost add up to the report of their union), `tests/test_reports_output.py` (T1.15, T2.17; T5.3: the report tests of every command and option of Phase 2, and `test_each_output_of_phase_2_has_its_files`) |
| C3 Divisions add up | `product.md` › Phase 2 (3); `metrics.md` › Cost (the division of the fee of a billing period), › Declared values (declared usage over its local days); `command-line.md` › Output, › JSON documents | T2.6, T2.7, T2.8, T2.14, T2.15, T2.16, T2.17, T2.20 | `tests/test_selection.py` (T2.6, T2.14), `tests/test_declared.py` (T2.7), `tests/test_cost.py` (T2.15, T2.16), `tests/test_reports.py` (T2.8: `test_the_declared_agent_time_of_two_one_day_documents_adds_up_in_the_document`; T2.17: `test_the_actual_cost_texts_of_a_whole_billing_period_add_up_to_its_fee`, `test_the_actual_cost_texts_of_a_billing_period_without_usage_add_up_to_its_fee`: the divisions add up in JSON), `tests/test_scenarios.py` (T2.20) |
| C4 Groups of a label key | `product.md` › Phase 2 (4); `command-line.md` › Commands (`--label`, `--by-label`), › Form (a label), › Reports, › Frozen reports; `metrics.md` › Attribution (labels); `GLOSSARY.md` › Label key, Label, Group of no text | T2.3, T2.18, T2.19, T2.20, T5.3 | `tests/test_cli.py` (T2.3: `test_label_splits_at_its_first_equals`, `test_annotation_takes_labels_checked_against_the_allow_list`, and the label key given twice), `tests/test_attribution.py` (T2.18; T2.19: `test_the_groups_add_up_to_the_figures_without_the_key`), `tests/test_reports.py`, `tests/test_cli.py`, and `tests/test_reports_output.py` (T2.19), `tests/test_scenarios.py::LabelScenario` (T2.20: `test_the_groups_add_up_to_the_report_without_the_key`, the groups add up to the report without the key), `tests/test_reports_output.py` (T5.3: the rows `--label` and `--by-label`) |
| C5 Scenarios by hand | `product.md` › Phase 2 (5); `architecture.md` › Tests (scenario tests); `metrics.md` › Human time (a manual entry without an interval), › Activity classes, › Uncertainty, › Calendar time, › Cost, › Declared values; `command-line.md` › Commands (`declared add manual-entry --day --duration`, `declared list`), › Reports; `event-schema.md` › Keys and invariants (the two forms of a manual entry); ADR 0034 | T1.4b, T1.6, T1.7, T1.9, T1.11, T1.13, T1.19, T2.4, T2.4a, T2.5, T2.6, T2.7, T2.7a, T2.7b, T2.8, T2.9, T2.12, T2.13, T2.15, T2.16, T2.18, T2.19, T2.20, T5.3, T6.1 | `tests/test_scenarios.py` (T1.19, T2.20: every figure of the criterion computed by hand; T1.19 also the work item that a work-item rule gives from the branch, with an annotation that wins over it; T2.20 `ManualEntryScenario`: a manual entry without an interval), `tests/test_events.py` and `tests/test_cli.py` (T2.4a: the two forms of a manual entry, the command and its stops), `tests/test_index.py` and `tests/test_cli.py` (T2.5: `declared list` by `day`), `tests/test_declared.py`, `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_selection.py`, and `tests/test_reports.py` (T2.7a: a duration in the figures of its day; T2.7, T2.18: its active day, its labels, its first instant), `tests/test_declared.py` and `tests/test_scenarios.py` (T2.7b: the human time at idle gaps with manual entries), `tests/test_attribution.py` (T1.4b: the most specific rule, the event with no project, the event with no branch, and the three precedences of an annotation), the unit tests of each task in its test file, `tests/test_reports_output.py` (the report tests over the scenario stores), and the dated note of the shipped rows (T6.1) |
| C6 Codes from fixture stores | `product.md` › Phase 2 (6); `command-line.md` › JSON documents (the table of Phase 2), › Exit codes | T1.1, T1.4, T1.4b, T1.8, T1.10, T2.1, T2.12, T2.16, T2.17, T4.2, T5.2 | `tests/test_configuration.py` (T1.1, T1.4), `tests/test_attribution.py` (T1.4b: `work_item_rule_conflict`), `tests/test_cost.py` (T1.8, T1.10, T2.12, T2.16), `tests/test_events.py` and `tests/test_index.py` (T2.1), `tests/test_cli.py` (T2.17, T4.2), and `tests/test_codes.py::PhaseCodeTests::test_each_code_comes_from_its_fixture_store` with `::test_each_code_of_phase_2_is_in_the_table` (T5.2: one fixture store by code, each with its exit code; `work_item_rule_conflict` in `configuration_errors`) |
| C7 Plugin and hook | `product.md` › Phase 2 (7); `ingestion.md` › Frequency, › Store (a Linux environment), › To be confirmed; `command-line.md` › Commands (`ingest` with `--detach`), › Setup, › Exit codes (`detach_failed`, `installed_command_not_found`); `architecture.md` › Runtime, › Release, › Tests (store tests: two machines on one store folder); `GLOSSARY.md` › Linux environment; `docs/research/wsl-store-folder-2026-12.md`; ADR 0026 | T0.0b, T0.30, T0.31, T0.32, T0.33, T0.34, T5.1, T6.2, T6.4 | `tests/test_store_machines.py::StoreTests::test_two_machines_on_one_store_folder_read_whole_what_the_other_wrote` and the check by hand of a Linux environment and its host on one store folder (T0.0b); `tests/test_platform_detached.py` (T0.30: `test_a_detached_copy_runs_without_its_caller`, `test_a_start_the_system_refuses_fails_with_the_error`, `test_a_refused_breakaway_starts_again_without_the_flag`, `test_a_second_refusal_is_detach_failed`), `tests/test_cli.py` (T0.31: the checks, the copy, the two documents, the stop of D33, and, on a fixture store, the command that returns before its copy ends, A2c-35), `tests/test_ingestion_detach.py` (T0.32: `test_the_copy_waits_for_the_lock_of_a_scheduled_ingestion`, and the two other cases of A2c-33: the copy writes the events of a plain `ingest`, and a copy before the settle time holds the last events back), `tests/test_plugin.py::TestPluginFiles` (T0.33, T6.4: `test_the_hook_runs_ingest_detach_in_exec_form`, `test_the_marketplace_pins_the_plugin_to_a_commit`, which T6.4 runs again), `tests/test_setup.py::test_setup_shows_the_plugin_commands` and `tests/test_reports_output.py::MachineOutputTests::test_setup_first_shows_the_created_configuration` (T5.1), the dated note of the test install (T0.34, with the copy of `ingest --detach` in a Linux environment), and the hand check of criterion 7 and of the two systems on one store folder, recorded in the note of step 2 (T6.2) |
| C9 `config add` reads back | `product.md` › Phase 2 (8); `configuration.md` › Writes, › Format; `command-line.md` › Configuration entries | T0.8, T0.27, T1.4, T1.4a, T2.2, T2.10, T2.11, T3.1, T3.2, T5.3 | `tests/test_configuration.py` (the reader of each entry; T1.4a: `test_work_item_rules_read_in_the_order_of_the_file`), `tests/test_cli.py` (each command `config add`: the file reads back), `tests/test_reports_output.py` (T0.27; T1.4a: `test_config_add_of_a_work_item_rule`; T5.3: the rows `config add`, each followed by `config show`) |
| C10 Contract of Phase 1 | `product.md` › Phase 1 (its ten criteria), › Phase 2 (9): each sentence that the code held not at the start of Phase 2 has a test | T0.0a, T0.1–T0.29, T0.13a (T0.17 unused), T0.38, T1.4a, T1.17 | `tests/test_cli.py`, `tests/test_attribution.py` (T0.13a: the name that a report shows), `tests/test_reports_output.py`, and `tests/test_store_machines.py` (T0.0a: the names of ADR 0032, the order of the help, `--set` with a key given twice), the test file of the module of each task (M0), `tests/test_reports_output.py` (T1.4a: `test_config_add_of_a_work_item_rule`), `tests/test_frozen_files.py` (T1.17), and `tests/test_adapter_claude_code.py` (T0.38: `test_turn_origin_without_origin_gives_the_event_of_the_ruling`, `test_each_ruled_record_type_gives_what_the_ruling_says`) |
| P1-2, P1-4, P1-9 kept | `product.md` › Phase 1 (2, 4, 9) | P1-2: T0.15; P1-4: T0.20; P1-9: T0.0a, T0.21, T0.22, T0.24, T0.27, T0.28, T1.15a, T1.15b, T5.1, T5.3 | `tests/test_ingestion.py` (T0.15), `tests/test_reports.py` (T0.20–T0.22, T0.24), `tests/test_reports_output.py` (T0.0a, T0.27, T0.28; T5.1: `test_setup_first_shows_the_created_configuration`, `test_setup_second_shows_what_it_changed`; T5.3), `tests/test_cli.py` (T0.0a), and, for the reports of a day in text, Markdown, and HTML, `tests/test_reports.py`, `tests/test_frozen_files.py`, `tests/test_reports_output.py`, and `tests/test_cli.py` (T1.15a, T1.15b) |

The whole suite, run in every task, keeps the other criteria of Phase 1.

## Milestone 0 — Phase 1 contract completion and the test install of the plugin

Gate G4 after this milestone: after T0.34 the owner says whether the branch is pushed. Milestone 1 starts before
T0.34 lands (the owner, 2026-12-18): a gate holds only the tasks that depend on it, and the push of `ec902ac`
passed the six jobs of the workflow. Gates inside the milestone: G0b before T0.0a (the approval of the plan and
the squash of the plan; G0 is met); G1 at T0.4, met (the note `docs/research/hidden-window-2026-12.md` landed and
D3 is ruled); G2 at T0.34 (the owner pushes the branch, then gives the result of the test install).

This milestone completes the contract of Phase 1 (criterion C10). T0.0a comes first: it gives the commands of Phase 1
the names of ADR 0032 and the help its order, and every later task names the commands by those words. T0.0b checks
two systems on one store folder (O-2). Each task T0.1–T0.29 closes groups of the queue of Phase 1 (`Q-nn`), by a
failing test first, and leaves the whole suite green.
T0.17 is out of the plan by D1: the text of `metrics.md` › Blocked time already rules the case and no source writes the
input. T0.13a makes `<project>` take also the name that a report shows (G0, P1), on the indexes of T0.13; the
commands of Phase 2 that take it build on it (T2.4). T0.30–T0.33 build what the test install needs — the detached
start, `ingest --detach`, its tests through `ingest`, and the files of the plugin — and T0.34 runs the test install
with two runners, the implementer and the owner (`## Execution`), and records its result in a dated note. T0.35, T0.36
and T0.37 are tasks of the master of the execution with a helper subagent (`marks [master]`): the evidence of the
native logs of December 2026 on one copy (T0.35); the note on the projects of Claude and the list of the check of the
owner (T0.36); the four code checks through `uvx` (T0.37). T0.38, a task of a writer, lands in the page of the adapter
and in its code the rulings that the survey of T0.35 proposes, and stops at Step 1 until they are ruled.
The order of the ids is the order of the commits, with two exceptions: T0.35 needs nothing after T0.24 and runs
as soon as the copy is ready; T0.34 lands after the answers of G2, and the tasks that do not depend on it land
before it (the owner, 2026-12-18). A task whose **Covers** names no task depends on nothing but G0b.

### Task T0.0: the rule of the walk of the criteria — no commit, no Backlog task

**Spec:** `product.md` › Phase 2 (the nine acceptance criteria); D1 (T0.17 out of the plan).
**Covers:** behaviours —; debt Q-60; criteria C1–C7, C9, and C10; depends on nothing; marks — (a rule of the review of
this plan, not code).

**Files:**
- Modify: no file of the repository. A flag of the walk goes to `~/.claude/escalations.md` and to the `## To be
  confirmed` section of the page it concerns (`CLAUDE.md` › Documents).

- [ ] **Step 1: Read the criterion → task table** of this plan (› Execution): for each criterion C1–C7, C9, and C10 it
  names the pages between — the sections of the specification, from the command to the figure of the report — then the
  tasks and the test of each task.
- [ ] **Step 2: Walk each criterion** at each review of this plan before G0b, in the order of the rows of the table,
  C1–C7, C9, and C10 — the nine criteria of `product.md` › Phase 2: each page of its row on `HEAD`, then each task
  that the row names, then the tests of that task.
- [ ] **Step 3: Flag, never resolve.** A gap in a page — a sentence that no task builds, or a task that no sentence
  holds — is one dated line in `~/.claude/escalations.md` that names the file and the gap, and one item in the `## To
  be confirmed` section of that page. The controller corrects no page.
- [ ] **Step 4: Record the result** in the dossier of the review, a record outside the repository: the criteria walked,
  the flags written, and the tasks that carry a mark `[flag]` after the walk.

### Task T0.0a: `cli`, `language`, tests — the names of ADR 0032, the order of the help, a key given twice

**Spec:** ADR 0032; `command-line.md` › Commands (the rows and their order, the paragraph of the help), › Form (the
bullet of a key given twice: its `--set` part; the other options come with their Phase 2 tasks), › JSON documents
(`command`, the rows of the declared commands, `timesheet show`, `declared list`).
**Covers:** behaviours —; debt —; criteria C10, P1-9 (kept); depends on G0b, D28, D29, D30; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/__init__.py` (`ACTIONS`),
  `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/report_actions.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_reports_output.py` (`HELP_COMMANDS` and the
  pairs of the renamed commands), `tests/support.py` (the fixture stores write through `main`),
  `tests/test_store_machines.py`, `tests/benchmark.py` (the timesheet of one day), `README.md`,
  `tests/fixtures/expected/en/help_main.txt` and `tests/fixtures/expected/it/help_main.txt` (the order).
- Rename (`git mv`, en and it): each pair is one file, its old path → its new path; the `command` of each renamed
  JSON document becomes the new path of its command (Step 1):
  `tests/fixtures/expected/en/annotate_measured_day.txt` →
  `tests/fixtures/expected/en/declared-add-annotation_measured_day.txt`;
  `tests/fixtures/expected/en/annotate_measured_day.json` →
  `tests/fixtures/expected/en/declared-add-annotation_measured_day.json`;
  `tests/fixtures/expected/en/entry-add_measured_day.txt` →
  `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.txt`;
  `tests/fixtures/expected/en/entry-add_measured_day.json` →
  `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.json`;
  `tests/fixtures/expected/en/entries_annotations.txt` → `tests/fixtures/expected/en/declared-list_annotations.txt`;
  `tests/fixtures/expected/en/entries_annotations.json` → `tests/fixtures/expected/en/declared-list_annotations.json`;
  `tests/fixtures/expected/en/entries_declared_day.txt` → `tests/fixtures/expected/en/declared-list_declared_day.txt`;
  `tests/fixtures/expected/en/entries_declared_day.json` → `tests/fixtures/expected/en/declared-list_declared_day.json`;
  `tests/fixtures/expected/en/retract_annotations.txt` → `tests/fixtures/expected/en/declared-retract_annotations.txt`;
  `tests/fixtures/expected/en/retract_annotations.json` →
  `tests/fixtures/expected/en/declared-retract_annotations.json`;
  `tests/fixtures/expected/en/timesheet_annotations.txt` → `tests/fixtures/expected/en/timesheet-show_annotations.txt`;
  `tests/fixtures/expected/en/timesheet_annotations.json` →
  `tests/fixtures/expected/en/timesheet-show_annotations.json`;
  `tests/fixtures/expected/en/timesheet_declared_day.txt` →
  `tests/fixtures/expected/en/timesheet-show_declared_day.txt`;
  `tests/fixtures/expected/en/timesheet_declared_day.json` →
  `tests/fixtures/expected/en/timesheet-show_declared_day.json`;
  `tests/fixtures/expected/en/timesheet_measured_day.txt` →
  `tests/fixtures/expected/en/timesheet-show_measured_day.txt`;
  `tests/fixtures/expected/en/timesheet_measured_day.json` →
  `tests/fixtures/expected/en/timesheet-show_measured_day.json`;
  `tests/fixtures/expected/en/timesheet_parallel_agents.txt` →
  `tests/fixtures/expected/en/timesheet-show_parallel_agents.txt`;
  `tests/fixtures/expected/en/timesheet_parallel_agents.json` →
  `tests/fixtures/expected/en/timesheet-show_parallel_agents.json`;
  `tests/fixtures/expected/en/help_annotate.txt` → `tests/fixtures/expected/en/help_declared-add-annotation.txt`;
  `tests/fixtures/expected/en/help_entry-add.txt` → `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`;
  `tests/fixtures/expected/en/help_entries.txt` → `tests/fixtures/expected/en/help_declared-list.txt`;
  `tests/fixtures/expected/en/help_retract.txt` → `tests/fixtures/expected/en/help_declared-retract.txt`;
  `tests/fixtures/expected/en/help_timesheet.txt` → `tests/fixtures/expected/en/help_timesheet-show.txt`;
  `tests/fixtures/expected/it/annotate_measured_day.txt` →
  `tests/fixtures/expected/it/declared-add-annotation_measured_day.txt`;
  `tests/fixtures/expected/it/annotate_measured_day.json` →
  `tests/fixtures/expected/it/declared-add-annotation_measured_day.json`;
  `tests/fixtures/expected/it/entry-add_measured_day.txt` →
  `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.txt`;
  `tests/fixtures/expected/it/entry-add_measured_day.json` →
  `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.json`;
  `tests/fixtures/expected/it/entries_annotations.txt` → `tests/fixtures/expected/it/declared-list_annotations.txt`;
  `tests/fixtures/expected/it/entries_annotations.json` → `tests/fixtures/expected/it/declared-list_annotations.json`;
  `tests/fixtures/expected/it/entries_declared_day.txt` → `tests/fixtures/expected/it/declared-list_declared_day.txt`;
  `tests/fixtures/expected/it/entries_declared_day.json` → `tests/fixtures/expected/it/declared-list_declared_day.json`;
  `tests/fixtures/expected/it/retract_annotations.txt` → `tests/fixtures/expected/it/declared-retract_annotations.txt`;
  `tests/fixtures/expected/it/retract_annotations.json` →
  `tests/fixtures/expected/it/declared-retract_annotations.json`;
  `tests/fixtures/expected/it/timesheet_annotations.txt` → `tests/fixtures/expected/it/timesheet-show_annotations.txt`;
  `tests/fixtures/expected/it/timesheet_annotations.json` →
  `tests/fixtures/expected/it/timesheet-show_annotations.json`;
  `tests/fixtures/expected/it/timesheet_declared_day.txt` →
  `tests/fixtures/expected/it/timesheet-show_declared_day.txt`;
  `tests/fixtures/expected/it/timesheet_declared_day.json` →
  `tests/fixtures/expected/it/timesheet-show_declared_day.json`;
  `tests/fixtures/expected/it/timesheet_measured_day.txt` →
  `tests/fixtures/expected/it/timesheet-show_measured_day.txt`;
  `tests/fixtures/expected/it/timesheet_measured_day.json` →
  `tests/fixtures/expected/it/timesheet-show_measured_day.json`;
  `tests/fixtures/expected/it/timesheet_parallel_agents.txt` →
  `tests/fixtures/expected/it/timesheet-show_parallel_agents.txt`;
  `tests/fixtures/expected/it/timesheet_parallel_agents.json` →
  `tests/fixtures/expected/it/timesheet-show_parallel_agents.json`;
  `tests/fixtures/expected/it/help_annotate.txt` → `tests/fixtures/expected/it/help_declared-add-annotation.txt`;
  `tests/fixtures/expected/it/help_entry-add.txt` → `tests/fixtures/expected/it/help_declared-add-manual-entry.txt`;
  `tests/fixtures/expected/it/help_entries.txt` → `tests/fixtures/expected/it/help_declared-list.txt`;
  `tests/fixtures/expected/it/help_retract.txt` → `tests/fixtures/expected/it/help_declared-retract.txt`;
  `tests/fixtures/expected/it/help_timesheet.txt` → `tests/fixtures/expected/it/help_timesheet-show.txt`.
- Create: `tests/fixtures/expected/en/help_declared-add.txt`, `tests/fixtures/expected/it/help_declared-add.txt`,
  `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_timesheet-confirm.txt`,
  `tests/fixtures/expected/en/help_timesheet-retract.txt`, `tests/fixtures/expected/it/help_timesheet-retract.txt`.

**Interfaces:**
- Produces: the action paths `"declared add annotation"`, `"declared add manual-entry"`, `"declared list"`,
  `"declared retract"`, `"timesheet show"` in `ACTIONS`, with the functions `declared_add_annotation`,
  `declared_add_manual_entry`, `declared_list`, `declared_retract` (`cli/entry_actions.py`, renamed from `annotate`,
  `entry_add`, `entries`, `retract`) and `timesheet_show` (`cli/report_actions.py`, from `timesheet`); the group
  `declared add` of `cli/arguments.py`, under which T2.4 adds `usage`; the help keys
  `help_declared`, `help_declared_add`, `help_declared_add_annotation`, `help_declared_add_manual_entry`,
  `help_declared_list`, `help_declared_retract`, `help_timesheet_show`, `help_timesheet_confirm`,
  `help_timesheet_retract` (`help_timesheet` stays, the help of the group). Gone: `TIMESHEET_ACTIONS`,
  `_TIMESHEET_ALTERNATIVES`, `_timesheet_held`, `_timesheet`, `_CONFIRM_OPTIONS`, `_REPORT_PARAMETERS`,
  `_refuse_options` (the seven in `cli/arguments.py` alone: `cli/figures.py` keeps its own `_REPORT_PARAMETERS`),
  the positional `subcommand` of `timesheet`, and the keys `help_annotate`, `help_entry`, `help_entry_add`,
  `help_entries`, `help_retract`, `help_timesheet_action` (in `language.py`).
- Uses: `build_arguments`, `declare`, `_Line`, `_fault_of`, `UnknownArgument` (`cli/arguments.py`); `_given`,
  `_bucket` (`cli/entry_actions.py`); `subreaders`, `TWO_PROJECTS`, `_stops`, `_unknown`, `_missing`
  (`tests/test_cli.py`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cli.py`):

```python
    def test_the_help_lists_the_commands_in_the_order_of_the_table(self) -> None:
        commands = subreaders(build_arguments("en"))
        self.assertEqual(list(commands), [
            "sessions", "timesheet", "declared", "report", "frozen", "config", "ingest",
            "setup", "schedule", "machine", "purge", "index", "version"])
        self.assertEqual(list(subreaders(commands["timesheet"])), ["show", "confirm", "retract"])
        declared = subreaders(commands["declared"])
        self.assertEqual(list(declared), ["add", "list", "retract"])
        self.assertEqual(list(subreaders(declared["add"])), ["annotation", "manual-entry"])

    def test_an_old_name_is_an_unknown_name(self) -> None:  # ADR 0032: no alias
        for old in (["annotate"], ["entry", "add"], ["entries", DAY], ["retract", "x"]):
            with self.subTest(old=old[0]):
                self._unknown(old, "ai-effort-ledger", [old[0]])
        self._unknown(["timesheet", DAY], "timesheet", [DAY])

    def test_a_project_given_twice_in_set(self) -> None:
        for second in ("alpha-one=30min", "Same=30min"):  # by identifier, then by name
            with self.subTest(second=second):
                self._stops(["timesheet", "confirm", DAY, "--set", "alpha-one=1h",
                             "--set", second], "wrong_value",
                            {"key": "--set", "value": second},
                            f"The value {second} is not valid for --set.",
                            f"Il valore {second} non è valido per --set.",
                            action_name="timesheet confirm", entries=TWO_PROJECTS[:1])
```

  The case by name gives the name `Same` to `alpha-one` alone (one entry), so the name resolves and is no
  `ambiguous_name`; a work item given twice under one project (`alpha-one#story=1h` twice) stops the same way.
  Also: `timesheet` alone stops with `missing_argument` and `show | confirm | retract` (in the place of
  `<day> | confirm | retract`); `declared` and `declared add` alone stop with `missing_argument` and their choices;
  `timesheet show <day> --set a=1h` and `timesheet retract <day> --total 6h` stop with `unknown_argument`, now from the
  declarations of `cli/arguments.py` (`test_timesheet_*` of `TestWrongUse` take the new words):
  `test_timesheet_day_with_an_option_of_confirm` becomes `test_timesheet_show_with_an_option_of_confirm` and, with
  `test_timesheet_retract_with_an_option_of_another_form`, expects each unknown option with its value word, in the
  order of the line (`["--set", "a=1h"]`, `["--total", "6h"]`); the second call of
  `test_fault_of_a_text_that_names_no_word` becomes `faults(["sessions", DAY])`, expecting
  `{"command": "sessions", "arguments": [DAY]}` (a line with no unknown word and no missing argument, so it reaches
  the fallback tail of `_fault_of`, `cli/arguments.py:466-471`, that its docstring pins).
  `TestArguments.test_timesheet_day_or_action` takes `timesheet show <day>` for the day form (and `not-a-day` through
  the `<day>` of `show`); `test_the_duration_report_parameters_name_a_duration` reads the help of `timesheet show`;
  `test_option_without_its_value` takes `["timesheet", "confirm", DAY, "--total"]`; the assertions and the calls
  at `tests/test_cli.py:1229, :1380-1383, :1763-1769, :1920` take the new words. The `command` of the JSON document
  of each renamed command is its new path (`tests/test_reports_output.py`: the renamed pairs). `HELP_COMMANDS` holds
  the 24 commands and the group `declared add`, whose help lists the kinds; `help_main.txt` lists the commands in the
  order of the table. The fault of an old name is the `unknown_argument` of `_fault_of` (`_Line._read`: a word in the
  place of a command that no command holds), exit code 2.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The command line, the actions, the texts.** `build_arguments` declares the commands in the order of the
  table of `command-line.md` › Commands (argparse lists subcommands in the order of declaration): `sessions`;
  `timesheet` with the subcommands `show <day>` (the report parameters), `confirm <day>` (`--total`, `--set`, `--note`,
  the report parameters), `retract <day>`; `declared` with `add` (its kinds `annotation` and `manual-entry`, each with
  the options of the rows of today's `annotate` and `entry add`), `list <day>`, `retract <event_uid>`; `report`;
  `frozen`; `config`; `ingest`; `setup`; `schedule`; `machine`; `purge`; `index`; `version`. `check_values` loses the
  timesheet branch and `_Line` its timesheet case (`action_name`, `_read`); the docstring of `UnknownArgument` loses its
  clause on an option that the declarations hold for another form, named in the order of the usage. `_given` stops with
  `WrongValue("--set", text)` when the bucket of a value is already in `given`, after `_bucket` resolves the names
  (`command-line.md` › Form). The help keys and their en/it texts in `_HELP` and `HELP_KEYS`, with the glossary terms
  (_declared event_, _evento dichiarato_). Every docstring and comment of `cli` and of the tests that names an old
  command takes the new words (Grep `annotate`, `entry add`, `entries <day>`, `retract <`, `timesheet <day>`).
  `README.md` › Use: `timesheet show today`, and one paragraph that lists the renames of 0.1.2 (ADR 0032 ›
  Consequences).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.0b: tests, by the implementer — two machines on one store folder: the store test and a Linux environment

**Spec:** `ingestion.md` › Store (the paragraph of a Linux environment); `GLOSSARY.md` › Linux environment, › Machine;
`architecture.md` › Tests (store tests), › Concurrency, › Files of a machine; `configuration.md` › Writes;
`product.md` › Phase 2 (criterion 7); `docs/research/wsl-store-folder-2026-12.md` (› Method, › What held, › What
was not verified); `CLAUDE.md` › Privacy.
**Covers:** behaviours —; debt —; criteria C7; depends on T0.0a; marks — (O-2: a Linux environment is a machine,
and its store can be the store folder of its host; the check of Steps 3 to 7 runs from the shell of the implementer
on the computer of the owner).

**Files:**
- Modify: `tests/test_store_machines.py`
- Create: only when a clause of Step 4 fails, `docs/research/wsl-store-folder-check-<YYYY-MM>.md` (dated; what
  failed, with no number and no path of the person)
- Modify: only when a clause of Step 4 fails, `docs/spec/ingestion.md` (one item in › To be confirmed; the sentence
  of the body stays as it is)

**Interfaces:**
- Produces: the test `StoreTests.test_two_machines_on_one_store_folder_read_whole_what_the_other_wrote`; no
  interface of the package.
- Uses: `support.world` (its argument `store`: two worlds on one store folder are two machines on one store),
  `support.fixture_uids`, `support.stored_events`, `support.run_main`; `_json`, `_ingest`, `_assert_measured`,
  `_copies`, `_prompt`, `MEASURED`, `LATER_PROMPT_AT`, `UUID_LATER`, `ANSWER_KEY`, `ANSWER_JSON`, `SEGMENT_A`,
  `DAY_REPORT`, `NOTE`, `MACHINE_A`, `MACHINE_B` (`tests/test_store_machines.py`).

- [ ] **Step 1: Write the store test** (`tests/test_store_machines.py`, `StoreTests`; `architecture.md` › Tests ›
  Store tests: the segments, a purge, an append to the person configuration from each machine in turn, and a frozen
  report). It is a regression test: the release 0.1.1 held these clauses on the computer (the note › What held, 3, 4,
  5, and 7), so it passes before any code and keeps them in the suite. The module docstring gains its bullet.

```python
    def test_two_machines_on_one_store_folder_read_whole_what_the_other_wrote(self) -> None:
        """Two machines on one store folder with no file-sync service, as a Linux
        environment and its host use it, each read whole and at once what the other wrote:
        the segments, a purge, an append to the person configuration from each machine in
        turn, and a frozen report (ingestion.md › Store, architecture.md › Tests)."""
        with support.TemporaryFolder() as base:
            uids = support.fixture_uids()
            a = support.world(base / "a", MACHINE_A, new_uid=uids)
            b = support.world(base / "b", MACHINE_B, store=a.store, new_uid=uids)
            self.assertEqual(b.store, a.store)
            # the segments: A ingests; B reads the segment of A whole, with no copy
            self._ingest(a, MEASURED)
            self.assertEqual({name for _, name in support.stored_events(a.store)},
                             {SEGMENT_A})
            records = []
            for machine in (a, b):
                self._assert_measured(machine, 60, 300)
                code, document, error = self._json(machine, *DAY_REPORT)
                self.assertEqual((code, error), (0, ""), machine.machine)
                records.append(document["record"]["segments"])
            self.assertEqual(records[0], records[1])  # the same size and chained hash
            # a purge: B purges the answer that A wrote; both leave it out at once, and the
            # next ingestion of A that appends removes its own blocked copy
            code, document, error = self._json(b, "purge", "--key", ANSWER_JSON,
                                               "--reason", "forget", "--yes")
            self.assertEqual((code, error), (0, ""))
            self.assertEqual((document["keys"], document["written"]),
                             ([ANSWER_KEY.to_json()], True))
            self.assertEqual([name for _, name in _copies(a.store, ANSWER_KEY)], [SEGMENT_A])
            for machine in (a, b):
                self._assert_measured(machine, 60, 0)
            self._ingest(a, [*MEASURED, _prompt(LATER_PROMPT_AT, UUID_LATER)])
            self.assertEqual(_copies(a.store, ANSWER_KEY), [])
            for machine in (a, b):
                self._assert_measured(machine, 120, 0)
            # the person configuration: each machine appends in turn; each reads both
            for machine, identifier in ((a, "project-a"), (b, "project-b")):
                code, _, error = support.run_main(
                    machine.context, "config", "add", "project", "--id", identifier,
                    "--name", f"Invented {identifier}")
                self.assertEqual((code, error), (0, ""))
            for machine in (a, b):
                code, document, error = self._json(machine, "config", "show")
                self.assertEqual((code, error), (0, ""))
                self.assertEqual([(entry["id"], entry["name"]) for entry in document["entries"]
                                  if entry["entry"] == "project"],
                                 [("project-a", "Invented project-a"),
                                  ("project-b", "Invented project-b")])
            # a frozen report: B freezes the report of the day; A lists it and shows it
            code, document, error = self._json(b, *DAY_REPORT, "--freeze", "--note", NOTE)
            self.assertEqual((code, error), (0, ""))
            frozen_id = document["frozen_id"]
            self.assertTrue((a.store / "frozen" / MACHINE_B / f"{frozen_id}.json").is_file())
            code, document, error = self._json(a, "frozen", "list")
            self.assertEqual((code, error), (0, ""))
            self.assertEqual([(row["id"], row["machine"]) for row in document["frozen"]],
                             [(frozen_id, MACHINE_B)])
            code, document, error = self._json(a, "frozen", "show", frozen_id)
            self.assertEqual((code, error), (0, ""))
            self.assertEqual(document["differences"], [])
```

  The figures by hand: the session of the tests gives 60 seconds of human time (the minimum attention before the
  prompt of 09:00) and 300 seconds of agent time (the turn from 09:00 to 09:05); the purge takes the answer, so the
  turn ends nowhere and the agent time is 0; the later prompt of 11:00 adds its 60 seconds: 120.
- [ ] **Step 2: Run it and see it pass**:
  `python -I -m unittest discover -s tests -p "test_store_machines.py" -k test_two_machines_on_one_store_folder`,
  then the full suite and `python -I tests/style.py`. A failure is a divergence between the code and
  `ingestion.md` › Store: it is flagged as Step 6 says, never resolved here.

The implementer runs Steps 3 to 7 from its own shell on the computer of the owner, with a temporary home on each
system (`USERPROFILE`, `LOCALAPPDATA`, and `APPDATA` on the host; `HOME` and `XDG_*` in the environment); it asks the
owner nothing, and T0.0b is no exception of `## Execution`.

- [ ] **Step 3: Prepare two installs that touch nothing of the person** (the note › Method). On the computer of the
  owner: the wheel of the branch (`uv build` in the working tree) and a wheel of `tzdata`, copied with no network
  into a temporary folder; the Windows host and one WSL distribution whose Python is 3.11 or later (a distribution
  with Python 3.10 is below the package and is not used). Each system has a temporary home: on Windows
  `USERPROFILE`, `LOCALAPPDATA`, and `APPDATA` set to new folders under one temporary folder of the host; in the
  distribution `HOME`, `XDG_STATE_HOME`, `XDG_DATA_HOME`, and `XDG_CONFIG_HOME` set to new folders under `/tmp`.
  A virtual environment in each temporary home holds the two wheels; `AI_EFFORT_LEDGER_DEVELOPMENT=1` on both,
  because the version of the branch holds the development mark. ONE store folder under the temporary folder of the
  host: the host names it by its path, the environment through the folder where it mounts the drive of the host
  (`/mnt/<drive>/…`). Native logs: sessions of Claude Code written by hand with invented text and invented
  identifiers, in a temporary folder of each system; never the folders of native logs, the store, or the machine
  configuration of the person.
  `setup --store <the one folder> --schedule no --native-logs claude-code=<the temporary folder of the system>`
  runs on each system.

  Each command into the distribution, from PowerShell (from Git Bash, with `MSYS_NO_PATHCONV=1`), has the form
  below, where `<wsl-home>` is the temporary home of the distribution under `/tmp`: the process in the environment,
  and the copy that it starts, inherit that home and write nothing into the real home of the distribution. The form
  is written here once: T0.34 Step 3 and T6.2 Steps 2 and 3 cite it.

```sh
wsl -d <distribution> -- env HOME=<wsl-home> XDG_STATE_HOME=<wsl-home>/state \
    XDG_DATA_HOME=<wsl-home>/data XDG_CONFIG_HOME=<wsl-home>/config \
    AI_EFFORT_LEDGER_DEVELOPMENT=1 <command>
```

- [ ] **Step 4: Repeat the clauses of the note › What held**, in its order, and stop at the first that fails:
  (1) `version` in the environment shows the version of the branch; (2) the two `setup` give two machine
  identifiers, the machine configuration of the environment stays in its machine-local folder, and the second
  `setup` keeps the person configuration that the first wrote; (3) each system appends to its own
  `segments/<machine>/<YYYY-MM>.jsonl`, every name that the environment writes is valid on the host, and the lines
  of both end with LF; (4) `report day <day> --json` and `timesheet show <day> --json`, run on each system, are
  identical leaf by leaf, the size and the chained hash of each segment among them; (5) the other system reads the
  same document after each command that writes: `config add project` from the environment,
  `declared add manual-entry` from the environment, `declared retract` from the host, `report day --freeze` from
  the environment (the name of the frozen file is valid on the host), and `machine label` from the environment;
  (6) forty invented sessions by system, two `ingest` started by one command of the shell: both complete with no
  warning, and the two segments are whole; (7) the host purges the key of an event of the environment: both
  systems read the same figures at once, and the next ingestion of the environment that appends an event removes
  the blocked copy from its segment; (8) the environment gives the local time with the offset of the host. The
  clause of `ingest --detach` waits for T0.31: T0.34 Step 3 checks it in the environment.
- [ ] **Step 5: Put the two systems back**: delete by hand the temporary homes, the virtual environments, the store
  folder, and the native logs of both systems. This check installs no Claude Code; a task that installs it under
  the temporary home of the distribution through the form of Step 3 (T0.34 Step 3, which T6.2 Step 3 repeats)
  deletes that install too: what a listing of that home before and after the install shows. A distribution that the
  check started is stopped, one that ran before keeps running. No `setup` of the person runs.
- [ ] **Step 6: Record the result.** When every clause holds, the task writes nothing in `docs/`: its report names
  each clause with yes, the version of WSL and of the distribution, the commit of the branch at which they were
  checked, and no path, identifier, or number of the person; T0.34 Step 4 copies them into its dated note.
  When a clause fails `[flag]`: the sentence of `ingestion.md` › Store is flagged, never rewritten — one dated line in
  `~/.claude/escalations.md` that names the file and the clause, and one item in `ingestion.md` › To be confirmed —;
  the dated note `docs/research/wsl-store-folder-check-<YYYY-MM>.md` says what failed (the clause, the two systems,
  their versions); and the task stops at this step until the owner rules (see Global Constraints).
- [ ] **Step 7: Name what stays unverified** in the report of the task: the clause of `ingest --detach` (T0.34);
  the two sentences of `ingestion.md` › Store after the one of O-2, which this check does not run — a copy of an
  environment, such as a distribution exported and imported again, is a clone of a virtual machine, and the
  scheduled ingestion of an environment runs only while the environment runs —; and the items of the note › What was
  not verified (two versions of the ledger, another Linux environment, a network share, the time of an ingestion
  through the mount).
- [ ] **Step 8: Checkpoint**: the test of Step 1, and the note and the item of Step 6 when a clause failed.

### Task T0.1: `events` — the reader checks `event_uid`, the calendar, and the items of two fields

**Spec:** `event-schema.md` › Encoding (the table and the limits of the reader), › Fields (`entries`,
`purged_sessions`); ADR 0023.
**Covers:** behaviours —; debt Q-11, Q-12, Q-13; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/events.py`, `tests/test_events.py`

**Interfaces:**
- Produces: no new public name. `ENCODINGS` checks `event_uid` as text; `_is_instant(value: Any) -> bool` accepts a text
  only when the calendar holds its date and time; `_entries_of` demands `duration` in each item; `_sessions_of` demands
  `tool` and `session_id` in each item.
- Uses: `decode_line`, `REQUIRED_FIELDS` (`events`, on `HEAD`).

- [ ] **Step 1: Write the failing tests** (in `TestEvents`; `_broken_of(**overrides)` is the helper of the class):

```python
    def test_event_uid_that_is_not_text_is_broken(self) -> None:
        for value in (7, ["u-1"], {"u": 1}):
            self._broken_of(event_uid=value)
        decoded = events.decode_line(
            events.encode_event(sample_event(event_uid="tool_call:toolu_w1")))
        self.assertEqual((decoded.state, decoded.event["event_uid"]),
                         ("event", "tool_call:toolu_w1"))

    def test_instant_that_the_calendar_does_not_hold_is_broken(self) -> None:
        for instant in ("2026-02-30T10:00:00.000Z", "2026-04-31T10:00:00.000Z",
                        "2025-02-29T10:00:00.000Z"):
            with self.subTest(instant=instant):
                self._broken_of(timestamp=instant)
        leap = events.decode_line(
            events.encode_event(sample_event(timestamp="2024-02-29T10:00:00.000Z")))
        self.assertEqual(leap.state, "event")

    def test_an_entry_without_duration_is_broken(self) -> None:
        self._broken_of(kind="timesheet_confirmation", day="2026-11-19",
                        entries=[{"project": "alpha", "note": "invented"}])

    def test_a_purged_session_without_tool_or_session_id_is_broken(self) -> None:
        for item in ({"tool": "claude-code"}, {"session_id": "s-1"},
                     {"tool": 5, "session_id": "s-1"}):
            with self.subTest(item=item):
                self._broken_of(kind="purge", purge_reason="content", purged_sessions=[item])
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Tighten the reader** (`event-schema.md` › Encoding): `event_uid` is checked as text only, as `machine`
  is — an adapter writes the native identifier there; an instant must also be a date and a time that the calendar
  holds, so `_is_instant` reads it with `datetime.fromisoformat` through a helper cached by text, as `parse_instant`
  is, and such a line is broken at the read, never a raise at report time; each item of `entries` holds `duration`, a
  whole number, and each item of `purged_sessions` holds `tool` and `session_id`, two texts.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.2: `events`, adapter — each written event takes its lowest schema version

**Spec:** `event-schema.md` › Encoding (the lowest schema version), › Fields (`schema_version`); ADR 0023.
**Covers:** behaviours —; debt Q-10; criteria C10; depends on T0.1, T0.0a; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/adapters/claude_code/mapping.py`,
  `tests/test_events.py`, `tests/test_adapter_claude_code.py`, `tests/test_privacy.py`, `tests/test_reports_output.py`,
  `tests/fixtures/expected/en/declared-list_annotations.json`,
  `tests/fixtures/expected/en/declared-list_declared_day.json`
  and their two twins of `tests/fixtures/expected/it/`.

**Interfaces:**
- Produces: `lowest_version(kind: str, fields: Iterable[str]) -> int` in `events` — the lowest schema version that
  holds the kind and the fields and whose ledgers count it: `2` when the fields hold `token_parts`, `1` otherwise
  today; `ledger_event` stamps it. `SCHEMA_VERSION` stays the highest version this ledger writes (2).
- Uses: `ledger_event`, `map_session` (`adapters/claude_code/mapping.py`).

- [ ] **Step 1: Write the failing tests**:

```python
    def test_lowest_version_follows_the_fields(self) -> None:          # tests/test_events.py
        self.assertEqual(events.lowest_version("prompt", ()), 1)
        self.assertEqual(events.lowest_version("agent_output", ("tokens", "token_parts")), 2)
        # versions 1 and 2 hold it
        self.assertEqual(events.lowest_version("declared_usage", ("duration",)), 1)  # 1 until T2.1

    # tests/test_adapter_claude_code.py
    def test_each_event_takes_its_lowest_schema_version(self) -> None:
        mapped, _ = _mapped("advisor")
        with_parts = [event for event in _of_kind(mapped, "agent_output")
                      if "token_parts" in event]
        self.assertEqual({event["schema_version"] for event in with_parts}, {2})
        self.assertEqual(
            {event["schema_version"] for event in mapped if "token_parts" not in event}, {1})
```

  Flip the assertions that pin the constant: `test_ledger_event_fields` (`tests/test_events.py:321`) gives 1;
  the loop of `tests/test_adapter_claude_code.py:1213-1214` gives 1 for every event without token parts; the store
  that `tests/test_privacy.py:285` builds asserts the lowest version of each record;
  `test_declared_list_lists_the_manual_entries_and_the_retraction` (`tests/test_reports_output.py:735, :742`) gives 1.
  `test_thinking_tokens_are_a_part_of_the_output` (`:907`) keeps 2. The four expected files `declared-list_*.json`
  hold `"schema_version": 1`.

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Stamp the lowest version** (`event-schema.md` › Encoding): `ledger_event` writes
  `lowest_version(kind, fields)`; the adapter writes it once the usage of a response is merged — in the loop of
  `map_session` that drops the empty `tokens`, `token_parts`, `requests`, and `price_factors` — and `_skeleton` no
  longer writes the constant. `labels` on an annotation or a manual entry stays at version 1. The events that 0.1.1
  wrote with `2` stay as they are: no task rewrites a stored line (ADR 0023).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.3: `platform` — `ioreg` read with undecodable bytes replaced; the docstrings of `zones.py`

**Spec:** `architecture.md` › Runtime (the output of each program the ledger runs); `configuration.md` › Writes.
**Covers:** behaviours —; debt Q-09, Q-36; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/platform/identity.py`, `src/ai_effort_ledger/platform/zones.py`,
  `tests/test_platform.py`

**Interfaces:**
- Produces: no new name; `_ioreg_text() -> str` keeps its signature.
- Uses: `subprocess.run`.

- [ ] **Step 1: Write the failing test** (in `TestPlatform`; the fake `run` decodes the bytes as `subprocess` does
  with the options it receives; add the imports the file lacks: `io`, `subprocess`, `unittest.mock`, `Any`):

```python
    def test_ioreg_output_with_a_byte_outside_the_code_page_degrades(self) -> None:
        raw = b'+-o Device {\n  "IOPlatformUUID" = "0000-TEST\xff"\n}\n'

        def ioreg(words: list[str], **options: Any) -> subprocess.CompletedProcess:
            text = io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8",
                                    errors=options.get("errors", "strict")).read()
            return subprocess.CompletedProcess(words, 0, stdout=text)

        with unittest.mock.patch("ai_effort_ledger.platform.identity.subprocess.run", ioreg):
            self.assertEqual(platform.parse_ioreg(platform.identity._ioreg_text()), "0000-TEST�")
```

- [ ] **Step 2: Run and see it fail** (`UnicodeDecodeError`).
- [ ] **Step 3: Replace, never fail**: `_ioreg_text` runs `ioreg` with `errors="replace"`, as `_run_program` does, so
  one byte of its answer neither stops a command nor turns a live installation identifier into none
  (`architecture.md` › Runtime). The docstring of `zones.py` — the module and `system_time_zone` — takes the sentence
  of `configuration.md` › Writes: a `TZ` that names no zone that `tzdata` holds, whatever its shape, gives none, and
  the link is not consulted.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.4: `platform` — the Windows entry of the scheduled ingestion runs the GUI launcher

**Spec:** `ingestion.md` › Frequency (the entry of the scheduled ingestion); `architecture.md` › Runtime;
`docs/research/hidden-window-2026-12.md` › 9; ADR 0031; D3.
**Covers:** behaviours —; debt Q-18; criteria C10; depends on D3; marks [gate] (G1 is met: the note landed and D3 is
ruled).

**Files:**
- Modify: `pyproject.toml`, `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`,
  `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/output.py`,
  `tests/test_platform.py`, `tests/test_package.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: the GUI launcher `ai-effort-ledgerw`, from `[project.gui-scripts]` of `pyproject.toml`, the entry point
  `ai_effort_ledger.cli:main`; `gui_launcher(executable: Path) -> Path` in `platform/scheduler.py` (exported by
  `platform`): the command with `w` at the end of its stem, keeping the suffix of the command as `shutil.which`
  gives it (`.exe` or `.EXE`; so `AI-EFFORT-LEDGER.EXE` has the launcher `AI-EFFORT-LEDGERw.EXE`), when that file
  is beside the command, else the command itself. `create_entry` finds it on Windows and passes it to
  `entry_definition`, which only builds text.
- Uses: `entry_definition`, `create_entry`, `_windows_xml` (`platform/scheduler.py`); `main`, `emit`, `write_lines`
  (`cli`).

- [ ] **Step 1: Write the failing tests**:

```python
    # test_platform.py
    def test_windows_entry_runs_the_gui_launcher_beside_the_program(self) -> None:
        with support.TemporaryFolder() as folder:
            program = folder / "ai-effort-ledger.exe"
            program.write_text("", encoding="utf-8")
            # no launcher beside it: the program itself
            self.assertEqual(platform.gui_launcher(program), program)
            launcher = folder / "ai-effort-ledgerw.exe"
            launcher.write_text("", encoding="utf-8")
            self.assertEqual(platform.gui_launcher(program), launcher)
            # the caller finds the launcher and passes it: `entry_definition` only builds text
            files = platform.entry_definition("windows", launcher, _STORE, "12:00")
            self.assertIn(f"<Command>{launcher}</Command>", files[f"{platform.ENTRY_NAME}.xml"])
            # the suffix of the command stays as `shutil.which` gives it; two PureWindowsPath
            # compare with no case, on every system
            upper = folder / "upper"
            upper.mkdir()
            (upper / "AI-EFFORT-LEDGER.EXE").write_text("", encoding="utf-8")
            (upper / "AI-EFFORT-LEDGERw.EXE").write_text("", encoding="utf-8")
            found = platform.gui_launcher(upper / "AI-EFFORT-LEDGER.EXE")
            self.assertEqual(PureWindowsPath(found),
                             PureWindowsPath(upper / "AI-EFFORT-LEDGERw.EXE"))
        # cron, launchd, and systemd keep the command; the entry that `create_entry` returns names
        # the launcher

class TestNoOutputStreams(unittest.TestCase):                                   # tests/test_cli.py
    """The GUI launcher has no console: the three standard streams can be None (ingestion.md ›
    Frequency)."""

    def test_main_writes_nothing_and_gives_its_exit_code(self) -> None:
        with support.TemporaryFolder() as home:
            context = support.world(home, support.FIXTURE_MACHINE).context
            for words in (["version"], ["version", "--json"], ["ingest"]):
                with self.subTest(words=words), mock.patch("sys.stdout", None), \
                        mock.patch("sys.stderr", None), mock.patch("sys.stdin", None):
                    self.assertEqual(cli.main(words, context), 0)

    def test_the_running_context_asks_nothing_without_a_standard_input(self) -> None:
        # the path of the GUI launcher: `main` with no context builds it with `_running_context`
        with mock.patch("sys.stdin", None), \
                mock.patch("ai_effort_ledger.cli.installation_identifier", return_value=None):
            self.assertIsNone(cli._running_context().ask)       # the machine is not read

    # tests/test_package.py
    def test_gui_script_runs_main(self) -> None:
        gui = {e.name: e.value for e in importlib.metadata.entry_points(group="gui_scripts")}
        self.assertEqual(gui.get("ai-effort-ledgerw"), "ai_effort_ledger.cli:main")
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Ship the launcher and name it in the entry**: `pyproject.toml` gains
  `[project.gui-scripts]` with `ai-effort-ledgerw = "ai_effort_ledger.cli:main"` (the glossary holds the entry on
  `HEAD`; install the package again in editable mode so its metadata holds the table). On Windows `create_entry`
  finds the launcher, `gui_launcher(executable)`, and passes it on: to `_windows_create`, and so to
  `entry_definition`, which only builds text. The launcher is the GUI launcher when it is beside the command, else
  the command (`ingestion.md` › Frequency; the note › 9); its name is that of the command with `w` at the end of
  its stem, and its suffix is the suffix of the command as `shutil.which` gives it. `_windows_xml` writes it as
  `<Command>`; the `SchedulerEntry` of `create_entry` and the entry that setup shows name it as their first word;
  cron, launchd, and systemd keep the command; `InteractiveToken` and `Hidden` stay. The docstring of `_windows_xml`
  drops the sentence that says the entry keeps no console window away. `emit`, `write_lines`, and
  `_running_context` take a `None` stream: nothing is written to it and nothing is asked. No test shows the absence
  of the window on a real machine: the hand check of the release covers it (T6.2).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.5: `repository` — the root commit from the `HEAD` of the common git directory

**Spec:** `ingestion.md` › Repository identity; ADR 0018.
**Covers:** behaviours —; debt Q-32; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/repository/objects.py`, `src/ai_effort_ledger/repository/discovery.py`,
  `src/ai_effort_ledger/repository/__init__.py`, `tests/test_repository.py`

**Interfaces:**
- Produces: `root_commit(common_dir: Path) -> str | None` — the walk starts at the commit that the `HEAD` of the
  common git directory holds, so every worktree of a repository takes one root, whatever the order of reading.
- Uses: `_head_commit`, `_commit_content` (`repository/objects.py`); `resolve_folder`, `RootCommits`
  (`repository/discovery.py`).

- [ ] **Step 1: Write the failing test** (in `TestResolveRootCommit`; two chains with no parent in common):

```python
    def test_every_worktree_takes_the_root_of_the_common_head(self) -> None:
        with support.TemporaryFolder() as folder:
            common = folder / "main" / ".git"
            common.mkdir(parents=True)
            (common / "config").write_text(CONFIG_NO_REMOTE, encoding="utf-8")
            main_chain, main_names = build_chain(["main-first", "main-second"])
            topic_chain, topic_names = build_chain(["topic-first", "topic-second"])
            write_chain(common, main_chain + topic_chain)
            support.write_loose_ref(common, "refs/heads/main", main_names[1])
            support.write_loose_ref(common, "refs/heads/topic", topic_names[1])
            support.write_head(common, "refs/heads/main")
            worktree_git = common / "worktrees" / "topic"
            worktree_git.mkdir(parents=True)
            (worktree_git / "commondir").write_text("../..\n", encoding="utf-8")
            support.write_head(worktree_git, "refs/heads/topic")
            worktree = folder / "topic-worktree"
            worktree.mkdir()
            (worktree / ".git").write_text(f"gitdir: {worktree_git}\n", encoding="utf-8")
            expected = repository.RepositoryIdentity("root-commit:" + main_names[0], "observed")
            for order in ((folder / "main", worktree), (worktree, folder / "main")):
                self.assertEqual([resolve(place, ["origin"]) for place in order],
                                 [(expected, [])] * 2)
```

  Flip `test_worktree_head_when_the_main_head_is_unborn` (`tests/test_repository.py:679-707`): with the common
  `HEAD` unborn, the worktree too gives no identity and the warning `shallow_clone`.

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Start at one `HEAD`**: `root_commit` reads the `HEAD` of `common_dir` itself (`ingestion.md` ›
  Repository identity), so a linked worktree on a branch with another root takes the root of the common `HEAD`; the
  parameter `git_folder` leaves the signature, and its callers follow (`resolve_folder`, the tests of
  `TestRootCommit`). The docstring of the module, of `root_commit`, and of `resolve_folder` say it.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**
- [ ] **Step 6: Two rules of the reader of a `config` and one of the walk.** A remote written on the line of its section
  header is read, as git reads it: after the closing `]` of a header, the rest of the line is a comment, another header,
  or the start of a variable line, whose value takes the rules of every value (`_config_value`,
  `repository/discovery.py`; `ingestion.md` › Repository identity: the ledger reads the remote URL from its `config`, or
  the root commit from the object store when no remote exists). A byte order mark at the start of the file is skipped,
  as git skips it and nowhere else (`_read_remotes`). Each pack file is read once by walk, whatever the number of
  commits of the chain that it holds: `root_commit` reads the bytes of a pair of `.idx` and `.pack` at the first object
  that the walk takes from that pack, and hands them down to the walk (`repository/objects.py`). The tests, in
  `tests/test_repository.py`:

```python
    # TestRemotes
    def test_variable_on_the_line_of_its_header_is_read(self) -> None: ...
    def test_value_on_the_line_of_its_header_is_read_the_git_way(self) -> None: ...
    def test_bracket_inside_a_value_is_no_header(self) -> None: ...
    def test_config_that_starts_with_a_byte_order_mark_is_read(self) -> None: ...
    # TestRootCommit
    def test_each_pack_is_read_once_by_walk(self) -> None: ...
```

  Run and see them fail, then the code, then the full suite and `python -I tests/style.py`, and the checkpoint.

### Task T0.6: `language` — two Italian texts take the terms of the glossary

**Spec:** `GLOSSARY.md` › Invocation, › Minimum attention time.
**Covers:** behaviours —; debt Q-17; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/language.py`, `tests/test_language.py`, `tests/fixtures/text/timesheet-it.txt`, and
  every file of `tests/fixtures/expected/it/` that holds one of the two phrases (Grep).

**Interfaces:**
- Produces: no new name; `_LABELS["unknown_invocation_share"]["it"]` and `_HELP["help_option_minimum_attention"]["it"]`.
- Uses: `label`, `help_text` (`language`).

- [ ] **Step 1: Write the failing test** (in `tests/test_language.py`; `_italian_of` is the helper of the file):

```python
    def test_two_italian_texts_use_the_glossary_terms(self) -> None:
        root = Path(__file__).resolve().parents[1]
        glossary = (root / "GLOSSARY.md").read_text(encoding="utf-8")
        self.assertIn(_italian_of(glossary, "Minimum attention time"),
                      help_text("help_option_minimum_attention", "it"))
        self.assertIn(_italian_of(glossary, "Invocation"), label("unknown_invocation_share", "it"))
        # the help of HEAD already holds «attenzione minima»: the exact texts fail before Step 3
        self.assertEqual(help_text("help_option_minimum_attention", "it"),
                         "l'attenzione minima delle figure")
        self.assertEqual(label("unknown_invocation_share", "it"),
                         "quota di modalità di avvio non nota")
```

  The case `unknown_invocation_share` of `test_labels_of_the_tables` (`:263`) takes the new Italian.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the two texts**: the help of `--minimum-attention` says «l'attenzione minima delle figure»; the
  label of `unknown_invocation_share` says «quota di modalità di avvio non nota». The Italian expected texts replace
  the two phrases and nothing else; the English texts and every JSON document stay.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.7: `configuration` — the reader refuses three values: a category, a folder, a reversed range

**Spec:** `configuration.md` › Format (the values the reader cannot accept), › Matching (a folder in a rule),
› Writes (the checks before an append).
**Covers:** behaviours —; debt Q-15, Q-35, Q-38; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/writes.py`,
  `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`,
  `tests/test_configuration.py`, `tests/test_cli.py`

**Interfaces:**
- Produces (`configuration/forms.py`, exported by `configuration`): `TOOL_CATEGORIES: frozenset[str]`, moved from
  `writes.py`; `is_category(value: str) -> bool`; `is_absolute_folder(folder: str) -> bool` — `/` or `\` first, a
  drive letter and a separator, or the server of a UNC path; `is_day_range(first: str, last: str) -> bool`.
- Uses: `_identity_rule`, `_category_rule` (`configuration/person.py`); `append_entry`, `_CHECKS`
  (`configuration/writes.py`); `config_add`, which names the option of a key (`cli/store_actions.py`).

- [ ] **Step 1: Write the failing tests** (in `TestConfiguration`; `_RULES` is the file of the tests, whose
  `[[identity_rule]]` starts at line 10 and whose `[[category_rule]]` at line 17):

```python
    def test_a_category_outside_the_eight_is_unreadable(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_RULES.replace('category = "web"', 'category = "paint"'),
                            encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values["line"], 17)

    def test_a_relative_folder_in_a_rule_is_unreadable(self) -> None:
        for folder in ("home/u", "Work", "D:Work", "./x", "../Work"):
            with self.subTest(folder=folder), support.TemporaryFolder() as work:
                path = work / "configuration.toml"
                path.write_text(_RULES.replace('branch = "release-*"\n',
                                               f'branch = "release-*"\nfolder = "{folder}"\n'),
                                encoding="utf-8")
                with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                    configuration.read_person_configuration(work)
                self.assertEqual(stopped.exception.values["line"], 10)
        for kept in ("/home/u", r"\home\u", r"D:\Work", "D:/Work", r"\\server\share\x"):
            self.assertTrue(configuration.is_absolute_folder(kept), kept)

    def test_a_to_before_its_from_is_unreadable(self) -> None:
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text(_RULES.replace("2026-01-01", "2027-01-05"), encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(work)
            self.assertEqual(stopped.exception.values["line"], 10)

    def test_config_add_refuses_a_relative_folder_and_a_reversed_range(self) -> None:
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text("", encoding="utf-8")
            for values in ({"project": "example-product", "folder": "Work"},
                           {"project": "example-product", "from": "2026-12-05",
                            "to": "2026-12-01"}):
                with self.subTest(values=values), self.assertRaises(configuration.WrongValue):
                    configuration.append_entry(work, work / "lock", "identity_rule", values)
                self.assertEqual(path.read_text(encoding="utf-8"), "")
        # through the command (tests/test_cli.py): `--folder Work` exits 2 naming `--folder`;
        # `--from 2026-12-05 --to 2026-12-01` exits 2 naming `--to`; the file is as it was
```

  `test_category_constant_equals_events` (`tests/test_configuration.py:893`) reads `forms.TOOL_CATEGORIES`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Refuse the three values** (`configuration.md` › Format): `_category_rule` takes one of the eight tool
  categories; a `folder` in a rule is absolute — one check, `is_absolute_folder`, for the reader and for `config add`
  (› Matching); an entry whose `to` comes before its `from` is refused — by the reader on its two days, and by
  `append_entry` before it appends, with `WrongValue` on `to` (› Writes). Each refusal of the reader names the line of
  the entry. A file that an older version read with such a value stops the newer version until the person corrects
  the line.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.8: `configuration`, `cli` — a start the file holds, one read in `config show`, each entry reads back

**Spec:** `configuration.md` › Format (two entries of one dated list with the same start), › Writes (the read after
each append); `command-line.md` › Exit codes (`dated_fact_conflict`), › Commands (`config show`);
`product.md` › Phase 2 (criterion 8).
**Covers:** behaviours —; debt Q-14, Q-40, Q-57; criteria C9, C10; depends on T0.7; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/person.py`
  (`TimeZoneEntry` and `DayStartEntry` leave it), `src/ai_effort_ledger/configuration/__init__.py` (keeps exporting
  the two names), `src/ai_effort_ledger/configuration/values.py` (the two types, `DatedFactConflict` and the three
  describers move into it), `src/ai_effort_ledger/days.py`, `src/ai_effort_ledger/cli/store_actions.py`,
  `tests/test_configuration.py`, `tests/test_days.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `DatedFactConflict(Exception)` in `configuration` — moved from `days.py`: code `dated_fact_conflict`,
  values `first` and `second`, exit code 1; `_instant_text(instant)`, `_describe_time_zone(entry)` and
  `_describe_day_start(entry)` (`configuration/values.py`, beside it) — moved from `days.py`, which imports the
  three from there; `TimeZoneEntry` and `DayStartEntry` (`configuration/values.py`) — moved with them from
  `person.py`, which imports the two from there; `configuration` keeps exporting the two names, and the callers
  change nothing; `dated_fact_conflict(rows, key_of, describe) -> tuple[str, str] | None`
  (`configuration/values.py`, in `__all__`) — the texts of the first two rows of one list that `key_of` gives the
  same value, else None; `rows` is a sequence, `key_of` the key of a row, `describe` its text; one function for
  every dated list: the two callers of this task pass the start of an entry as the key, and T1.4 and T1.8 key the
  price rows and the provider rows with it; `_CONFLICT_KEYS: dict[str, Callable[[Mapping], tuple]]` in
  `configuration/writes.py` — for each dated list whose two rows may not share a key, the key of a row given as a
  mapping (a table of the file, or the values of the new entry), its types converted inside the function: here
  `time_zone` and `day_start`, the start of an entry as an instant; T2.11 adds `cost_source`, T3.1 `price`, T3.2
  `model_provider`, each with one direct test; `PersonConfiguration.single_values: frozenset[str] = frozenset()` at
  the end of the NamedTuple (D13), the single values the file holds.
- Uses: `read_person_configuration`, `append_entry` (`configuration`); `LocalDays._stop_conflict` (`days`);
  `_parameters` (`cli/store_actions.py`).

- [ ] **Step 1: Write the failing tests**:

```python
    # test_configuration.py
    def test_append_refuses_a_start_the_list_holds(self) -> None:
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n',
                            encoding="utf-8")
            before = path.read_bytes()
            for same in ({"zone": "Europe/Rome", "from": "1970-01-01T00:00:00Z"},
                         {"zone": "Asia/Tokyo", "from": "1970-01-01T01:00:00+01:00"}):
                with self.subTest(same=same), \
                        self.assertRaises(configuration.DatedFactConflict) as stopped:
                    configuration.append_entry(work, work / "lock", "time_zone", same)
                self.assertEqual((stopped.exception.code, stopped.exception.exit_code),
                                 ("dated_fact_conflict", 1))
                self.assertEqual(set(stopped.exception.values), {"first", "second"})
                self.assertEqual(path.read_bytes(), before)
            configuration.append_entry(work, work / "lock", "time_zone",
                                       {"zone": "Asia/Tokyo", "from": "2026-12-01T00:00:00Z"})
            self.assertEqual(len(configuration.read_person_configuration(work).time_zones), 2)

    def test_config_add_twice_with_one_start_stops(self) -> None:              # tests/test_cli.py
        with support.TemporaryFolder() as base:
            world = build_world(base)
            set_up(world, world.store, recorded=str(world.store))
            code, shown, _ = run_action(world, ["config", "add", "time-zone", "--zone",
                                                "Europe/Rome",
                                                "--from", "1970-01-01T00:00:00Z", "--json"])
            self.assertEqual((code, json.loads(shown)["error"]["code"]),
                             (1, "dated_fact_conflict"))
            _, shown, _ = run_action(world, ["config", "show", "--json", "--language", "en"])
            self.assertEqual([entry["entry"] for entry in json.loads(shown)["entries"]],
                             ["time_zone", "day_start"])

    def test_config_show_reads_the_person_file_once(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            set_up(world, world.store, recorded=str(world.store))
            # the person file alone holds the entries
            with mock.patch("tomllib.loads", wraps=tomllib.loads) as loads:
                run_action(world, ["config", "show", "--json", "--language", "en"])
            self.assertEqual(sum("[[" in call.args[0] for call in loads.call_args_list), 1)

    def test_each_entry_that_config_add_writes_reads_back(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            set_up(world, world.store, recorded=str(world.store))
            cases = (
                (["time-zone", "--zone", "Asia/Tokyo", "--from", "2026-12-01T00:00:00Z"],
                 "time_zone"),
                (["day-start", "--hour", "04:00", "--from", "today"], "day_start"),
                (["project", "--id", "example-product", "--name", "Example Product"], "project"),
                (["work-item", "--project", "example-product", "--id", "example-task",
                  "--name", "T"],
                 "work_item"),
                (["identity-rule", "--project", "example-product", "--from", "today", "--to",
                  "today"],
                 "identity_rule"),
                (["category-rule", "--tool", "mcp__*", "--category", "web"], "category_rule"),
            )
            for words, entry in cases:
                with self.subTest(entry=entry):
                    code, shown, error = run_action(world, ["config", "add", *words, "--json"])
                    self.assertEqual(code, 0, error)
                    written = json.loads(shown)
                    code, shown, _ = run_action(world, ["config", "show", "--json",
                                                        "--language", "en"])
                    read = [one for one in json.loads(shown)["entries"]
                            if one["entry"] == entry][-1]
                    # the envelope of `json_document` (`cli/output.py:72-76`): no field of
                    # the entry
                    keys = [key for key in written if key not in ("entry", "command", "warnings",
                                                                  "configuration_errors")]
                    self.assertEqual({key: read[key] for key in keys},
                                     {key: written[key] for key in keys})
```

- [ ] **Step 2: Run and see them fail**, all but `test_each_entry_that_config_add_writes_reads_back`, which passes
  at the base: a regression test of criterion 8 (`product.md` › Phase 2), it holds what the code of Phase 1 does.
- [ ] **Step 3: One check before the append, one read in `config show`**: `values.py` holds the one function for every
  dated list, `dated_fact_conflict(rows, key_of, describe)`: it walks the rows in their order and gives the texts of the
  first two whose keys are the same, else None. `append_entry` reads `_CONFLICT_KEYS` under the lock: for an entry that
  the table holds, it reads the rows of its list in the file, then the new values, and calls the function on them with
  the key function of the table and the text of an entry as `describe`: a pair raises `DatedFactConflict` before the
  write (`configuration.md` › Format). The check lives there alone, under the lock: no command runs it before
  `append_entry`, so two `config add` of one person at once cannot both pass it. `LocalDays._stop_conflict` calls
  `dated_fact_conflict` on the time zones and on the day starts it reads, with the start of an entry as the key, and its
  class moves down to `configuration`. The three that give the texts — `_instant_text`, `_describe_time_zone` and
  `_describe_day_start` — move with it, into `configuration/values.py`: `days` imports `configuration` (the import at
  the head of `days.py`), and a module never imports a module that depends on it (`CLAUDE.md` › Core), so `days` imports
  the three from `configuration`. The two types of their entries, `TimeZoneEntry` and `DayStartEntry`, move with them,
  from `person.py` into `configuration/values.py`, where `ReportParameters` lives: a describer needs the type of its
  entry, the two types hold values alone, and the import goes from `person.py` to `values.py` only (a module never
  imports a module that depends on it). `person.py` imports the two from `values.py`, and `configuration` keeps
  exporting the two names: the callers change nothing. The reader fills `single_values`, and `_parameters` takes the
  layer of the two single values of Phase 1 from it (`configuration.md` › Layers): the second read of the file leaves.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.9: adapter, `ingestion`, `language`, `cli` — two folders that hold one session

**Spec:** `ingestion.md` › Adapters (a session identifier held by more than one folder of one agent tool: every copy
is read, one event by event key, the copy that gives an event, the folder that counts it, a copy behind another,
and the two warnings); `command-line.md` › Exit codes (0 and 3), › JSON documents (the rows `ambiguous_session_folder`
and `session_copies_differ`), › To be confirmed (the item on the copies, which closes); `claude-code-adapter.md` ›
Complete events; `GLOSSARY.md` › Session identifier, › Folder of native logs, › Behind.
**Covers:** behaviours —; debt Q-06; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `GLOSSARY.md` (the entries **Session identifier**, **Folder of native logs**, **Behind**),
  `docs/spec/ingestion.md` (› Adapters), `docs/spec/command-line.md` (› Exit codes; › JSON documents: the rows
  `ambiguous_session_folder` and `session_copies_differ`; › To be confirmed)
- Modify: `src/ai_effort_ledger/adapters/claude_code/reading.py`,
  `src/ai_effort_ledger/adapters/claude_code/completeness.py`, `src/ai_effort_ledger/ingestion/run.py`,
  `src/ai_effort_ledger/ingestion/state.py`, `src/ai_effort_ledger/language.py`, `src/ai_effort_ledger/cli/output.py`
- Modify tests: `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_cli.py`,
  `tests/test_language.py`

**Interfaces:**
- Produces: the warning `session_copies_differ` (`values`: `session_id`, `first`, `second`), in `WARNING_CODES` with
  its two texts and in `INCOMPLETE_CODES`; the text of `ambiguous_session_folder`, which says that the copies give
  the same events and that the ledger keeps one event by event key (`language.py`); `copies` in `ReadResult`
  (`reading.py`): for each event, in the order of the events, the position, among the sessions read, of the copy that
  gave it; `records_of(events, records) -> list[int]` (`completeness.py`), the number of records of the session that
  give each event a field; in `reading.py`, `_merge_copies`, `_compare_copies`, `_by_key`, `_behind`, `_folders_of`,
  and `_launch_folder`; `sessions_to_read` (`ingestion/state.py`) keeps its signature and, for each tool and session
  identifier it selects, selects every copy that `found` holds, in the order of `found`.
- Uses: `read_sessions`, `_is_settled` (`reading.py`); `complete_events` (`completeness.py`); `_ingest`
  (`ingestion/run.py`); `sessions_to_read` (`ingestion/state.py`); `event_key` (`events`).

- [ ] **Step 1: Write the failing tests.** The test of two folders of `TestReadSessions` becomes
  `test_two_launch_folders_with_the_same_events_give_one_event_by_key`; the others are new. By their names:

```python
    # tests/test_adapter_claude_code.py (TestReadSessions)
    def test_two_launch_folders_with_the_same_events_give_one_event_by_key(self) -> None: ...
    def test_copies_that_differ_keep_the_events_of_both(self) -> None: ...
    def test_a_copy_that_holds_the_other_warns_nothing(self) -> None: ...
    def test_the_names_of_the_launch_folders_decide_nothing(self) -> None: ...
    def test_two_projects_folders_of_claude_desktop_are_two_folders(self) -> None: ...
    def test_a_made_identifier_after_the_difference_can_count_twice(self) -> None: ...
    def test_two_events_under_one_made_identifier_make_the_copies_differ(self) -> None: ...
    def test_three_copies_give_one_warning_by_pair(self) -> None: ...
    def test_a_copy_stopped_in_a_response_gives_place_to_the_whole_copy(self) -> None: ...
    def test_a_whole_response_beside_its_stopped_copy_warns_nothing(self) -> None: ...
    def test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other(self) -> None: ...
    def test_two_different_events_with_the_same_records_make_the_copies_differ(self) -> None: ...
    # tests/test_ingestion.py (SessionsToRead, then OneSessionInTwoFolders)
    def test_one_selected_copy_selects_every_copy_of_its_session(self) -> None: ...
    def test_one_copy_changes_nothing(self) -> None: ...
    def test_two_launch_folders_with_the_same_events(self) -> None: ...
    def test_the_copy_that_gains_events_holds_the_other(self) -> None: ...
    def test_two_launch_folders_that_differ(self) -> None: ...
    def test_copies_that_gain_events_of_their_own(self) -> None: ...
    def test_two_recorded_folders_count_for_the_folder_of_each_copy(self) -> None: ...
    def test_two_recorded_folders_that_differ(self) -> None: ...
    def test_a_copy_stopped_in_a_response_gives_the_whole_response(self) -> None: ...
    def test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other(self) -> None: ...
    def test_a_copy_stopped_while_a_subagent_runs_is_behind_the_other(self) -> None: ...
    def test_two_different_events_with_the_same_records_differ(self) -> None: ...
    def test_two_projects_folders_of_claude_desktop_count_for_the_recorded_folder(
        self) -> None: ...
    def test_the_active_copy_holds_back_the_events_of_the_session(self) -> None: ...
    def test_the_response_of_the_copy_with_more_lines_is_complete_by_that_copy(self) -> None: ...
    def test_a_made_identifier_is_complete_by_the_file_of_its_own_copy(self) -> None: ...
    def test_a_reading_without_copies_counts_for_the_first_copy(self) -> None: ...
    # tests/test_cli.py (TestEmit, then TestIngestAction)
    def test_the_two_warnings_of_one_session_identifier_give_their_exit_codes(self) -> None: ...
    def test_ingest_of_one_session_in_two_recorded_folders_exits_0(self) -> None: ...
    def test_ingest_of_copies_that_differ_exits_3(self) -> None: ...
    def test_ingest_of_a_stopped_copy_beside_its_whole_copy_exits_0(self) -> None: ...
    # tests/test_language.py (TestLanguage)
    def test_two_texts_of_one_session_identifier_use_the_glossary_terms(self) -> None: ...
```

  `test_codes_are_the_table_of_the_spec` (`tests/test_language.py`) gains the code. Through the command
  (`tests/test_cli.py`), `ingest` with and without `--json`: `sources` counts the new events by the folder of the
  copy that gave them, the document holds the warning, and the exit codes are 0 and 3 (`command-line.md` › Exit
  codes, › JSON documents).
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The pages, then the code.** `ingestion.md` › Adapters: a session identifier can be held by more than
  one folder of one agent tool — two folders of native logs that the machine configuration records, two launch
  folders of one folder of native logs, or two folders of native logs below one folder that the machine
  configuration records as well; when one copy is selected, the ledger reads every copy and keeps one event by event
  key; under one key, the copy that reads more records of the native log for that event gives it, and a record
  counts for every event to which it gives a field, such as the result of a tool call for its call and the result
  that links a subagent for the events of that subagent; at equal counts, the first copy by the order of the list of
  the machine configuration and then of the folder names gives it; each new event counts for the folder that the
  machine configuration records for its agent tool and that holds the copy that gives it, and a session with
  held-back events counts once, for the first of those folders by that order; a copy is behind another when the
  other gives every event key that it gives, as the same event or as an event that reads more records, and the copy
  holds no key that the other lacks; each behind the other warns `ambiguous_session_folder`, one alone behind the
  other warns nothing, otherwise `session_copies_differ` and the exit code for incomplete figures.
  `command-line.md`: the code in the rows 0 and 3 of › Exit codes, the two rows of › JSON documents, and the item of
  › To be confirmed on the copies, which closes. `GLOSSARY.md`: the entries **Session identifier**, **Folder of
  native logs**, and **Behind**. Then the code, under the pages:
  - `sessions_to_read` (`ingestion/state.py`) selects, with a session that it selects — a changed file, a file that
    the record never saw, a session held back or named by a purge —, every copy of it in another folder, in the
    order of `found`, so that the reading compares them all.
  - `read_sessions` (`reading.py`) reads the copies of one session as one session: each copy is mapped on its own,
    and `_merge_copies` keeps, under each event key, the event of the copy for which `records_of`
    (`completeness.py`) counts more records — its own record, with every copy of its lines for a response; the
    record of the result of its call; the result that links its subagent —, or, at equal counts, of the first copy
    in the order of the sessions given. The session is settled when no file of any copy changed for the settle time
    (`_is_settled`); `complete_events` runs on the events of each copy with the records of that copy, so an event is
    complete by the files of the copy that gives it; the session holds an event back when any copy does. Before the
    settle time keeps any event back, `_compare_copies` gives one warning by pair of copies, in the order of the
    copies, as `_behind` decides; `_folders_of` names in it the two folders of native logs, or the two launch
    folders when one folder of native logs holds both; `ReadResult.copies` names the copy that gave each event.
  - `_ingest` (`ingestion/run.py`) counts each new event for the recorded folder that holds the copy that gave it,
    and a session with held-back events once, for the folder of its first copy by the order of the reading; a
    reading that names no copy gives every event to the first copy of its session.
  - `language.py`: `session_copies_differ` joins `WARNING_CODES` with its two texts, and the text of
    `ambiguous_session_folder` says that the copies give the same events and that the ledger keeps one event by
    event key; `cli/output.py` adds the code to `INCOMPLETE_CODES`, so the command exits 3.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.10: adapter — the `invalid_record` warnings of a file are merged by line

**Spec:** `claude-code-adapter.md` › Native logs (the first 10 records of a file); `command-line.md` › JSON
documents (`invalid_record`, `invalid_records_summary`).
**Covers:** behaviours —; debt Q-25; criteria C10; depends on T0.9; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/adapters/claude_code/reading.py`, `tests/test_adapter_claude_code.py`

**Interfaces:**
- Produces: no new public name; `read_sessions` writes the warnings of the invalid records of each file.
- Uses: `read_file`, `_name_file`, `map_session`.

- [ ] **Step 1: Write the failing test** (in `TestReadSessions`; `_read_session` is the helper of the file):

```python
    def test_invalid_records_are_merged_by_line_and_capped_by_file(self) -> None:
        records = [{"type": "assistant", "message": "invented", "uuid": f"u-{number}",
                    "timestamp": "2026-11-19T08:00:00.000Z"} for number in range(12)]
        warnings = _read_session(records, {}).warnings
        named = [warning for warning in warnings if warning["code"] == "invalid_record"]
        summary = [warning for warning in warnings if warning["code"] == "invalid_records_summary"]
        self.assertEqual([warning["values"]["line"] for warning in named], list(range(1, 11)))
        self.assertEqual(len(named), 10)
        self.assertEqual([(warning["values"]["file"],
                           warning["values"]["count"]) for warning in summary],
                         [(named[0]["values"]["file"], 12)])
```

  The other three cases of S2a-15, each on a file written by hand and settled: 12 lines that are not JSON give the
  same lines and the same summary; 6 such lines and 6 records without a valid instant, mixed in both orders, give
  the first 10 lines of the merge and one summary of 12; two files of 8 each give 16 named records and no summary.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Merge by file**: `read_sessions` collects, for each file of a session, the line of every invalid
  record — those of `read_file` (not JSON, or no object) and those of the mapping (no valid instant; an `assistant`
  record with no `message` object), whose file order `_name_file` turns into the path — and writes them per file:
  the first 10 lines in their order as `invalid_record`, and one `invalid_records_summary` with the count of all of
  them when the file holds more than 10 (`claude-code-adapter.md` › Native logs). The warnings of `read_file` enter
  the result no more on their own; a caller of `read_file` alone keeps its result.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.11: adapter — the desktop limit is the shortest value above zero; a test of the interruption

**Spec:** `claude-code-adapter.md` › Retention (`desktopSessionCleanupPeriodDays`), › Records and events (the row of
the interruption).
**Covers:** behaviours —; debt Q-28, Q-41; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/adapters/claude_code/retention.py`, `tests/test_adapter_claude_code.py`

**Interfaces:**
- Produces: no new name; `retention(...)` keeps its signature.
- Uses: `_shortest_days`, `_whole`, `map_session` (`adapters/claude_code`).

- [ ] **Step 1: Write the failing tests** (in `TestRetention` and `TestMapping`; `_write_settings` and `_retention_of`
  are the helpers of the file):

```python
    def test_desktop_limit_is_the_shortest_value_above_zero(self) -> None:
        # 0 and 90 -> 90; 0 and 7 -> 30 (the longer of the desktop limit and the cleanup wins);
        # 60 and 90 -> 60; 0 in every file -> no age limit
        with support.TemporaryFolder() as folder:
            recorded = []
            for name, value in (("a", 0), ("b", 90)):
                projects = folder / name / "projects"
                projects.mkdir(parents=True)
                _write_settings(folder / name / "settings.json",
                                {"desktopSessionCleanupPeriodDays": value})
                recorded.append(str(projects))
            desktop = adapters.Retention("desktopSessionCleanupPeriodDays", 90)
            self.assertEqual(_retention_of("claude-desktop", folder,
                                           {"claude-code": recorded}), desktop)
            _write_settings(folder / "b" / "settings.json", {"desktopSessionCleanupPeriodDays": 7})
            # the cleanup of 30 wins
            desktop = adapters.Retention("desktopSessionCleanupPeriodDays", 30)
            self.assertEqual(_retention_of("claude-desktop", folder,
                                           {"claude-code": recorded}), desktop)
            _write_settings(folder / "b" / "settings.json", {"desktopSessionCleanupPeriodDays": 0})
            desktop = adapters.Retention("desktopSessionCleanupPeriodDays", None)
            self.assertEqual(_retention_of("claude-desktop", folder,
                                           {"claude-code": recorded}), desktop)
            # two values above 0: the shorter, which beats the default cleanup of 30
            for name, value in (("a", 60), ("b", 90)):
                _write_settings(folder / name / "settings.json",
                                {"desktopSessionCleanupPeriodDays": value})
            desktop = adapters.Retention("desktopSessionCleanupPeriodDays", 60)
            self.assertEqual(_retention_of("claude-desktop", folder,
                                           {"claude-code": recorded}), desktop)

    def test_tool_result_with_an_interruption_text_gives_no_interruption(self) -> None:
        record = {"type": "user", "timestamp": "2026-11-19T08:30:00.000Z",
                  "uuid": "5f5f0000-0000-4000-8000-00000000005f", "sessionId": "session-1",
                  "message": {"content": [
                      {"type": "tool_result", "tool_use_id": "call-1",
                       "content": "invented result"},
                      {"type": "text", "text": "[Request interrupted by user]"}]}}
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual([event["kind"] for event in events], ["tool_result"])
        self.assertEqual(warnings, [])
```

- [ ] **Step 2: Run and see it fail** (the first test: `None` where 90 is due).
- [ ] **Step 3: Take the shortest value above `0`**: `_shortest_days(person, _DESKTOP, 1)` — a `0` in a file sets
  no limit and is no candidate; no age limit holds only when every file gives `0` or nothing
  (`claude-code-adapter.md` › Retention). The managed file keeps its rule. The second test needs no code: the row
  of the interruption asks a record without `tool_result` (› Records and events).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.12: adapter, `metrics` — an event whose record shows no invocation inherits the last one shown

**Spec:** `claude-code-adapter.md` › Session fields (`entrypoint`); `event-schema.md` › Fields (`invocation`); ADR 0015.
**Covers:** behaviours —; debt Q-30, Q-29; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `docs/spec/claude-code-adapter.md`, `docs/spec/event-schema.md`,
  `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `src/ai_effort_ledger/metrics/human.py`,
  `tests/test_adapter_claude_code.py`, `tests/test_metrics.py`, `tests/test_scenarios.py`

**Interfaces:**
- Produces: no new public name; `_record_invocations(records: Sequence[SessionRecord]) -> dict[tuple[int, int], str]`
  in `mapping.py` — the invocation of each record by its file order and line, a record without `entrypoint` taking
  the last one shown earlier in its file (`unknown` when there is none); `event_identifiers` and `map_session` both
  read it, so the kind of an event and its identifier come from one decision (and `completeness`, which reads the
  same identifiers, follows); `_invocation_of(record, seen, warnings)` keeps only the warning of a value that no
  invocation gives.
- Uses: `invocation_of` (`adapters/claude_code/tables.py`), `map_session`, `event_identifiers`, `_events_of`
  (`mapping.py`).

- [ ] **Step 1: Write the failing test** (in `TestMapping`):

```python
    def test_a_record_without_invocation_takes_the_last_one_shown(self) -> None:
        prompt = {**support.prompt_record("Invented text of the person.",
                                          "2026-11-19T08:30:00.000Z", "u-1"),
                  "entrypoint": "cli"}                     # it shows `interactive`
        queued = support.queue_record("Invented queued text.", "2026-11-19T08:31:00.000Z")
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, prompt), adapters.SessionRecord("", 0, 2, queued)],
            "claude-code", "machine-one")
        self.assertEqual([(event["kind"], event["invocation"]) for event in events],
                         [("prompt", "interactive"), ("queued_message", "interactive")])
        self.assertEqual(warnings, [])
        # no record before shows one: `unknown`, without a warning; a record of another file
        # gives nothing to inherit; a value that no invocation gives warns, gives `unknown`,
        # and is no value to inherit
        # an `sdk-cli` record, then a `user` record with no `uuid` and no `entrypoint`: the
        # kind and the identifier of its event come from the one inherited invocation
        headless = {**support.prompt_record("Invented text of the person.",
                                            "2026-11-19T09:00:00.000Z", "u-2"),
                    "entrypoint": "sdk-cli"}
        bare = {key: value for key, value in support.prompt_record(
            "Invented later text.", "2026-11-19T09:01:00.000Z", "u-3").items() if key != "uuid"}
        events, _ = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, headless), adapters.SessionRecord("", 0, 2, bare)],
            "claude-code", "machine-one")
        self.assertEqual(events[-1]["kind"], "notification")
        self.assertTrue(events[-1]["event_uid"].startswith("notification:"))
```

  `test_queued_message` (`:1504`) follows: the inherited invocation when an earlier record of the fixture shows one.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The two pages, then the code** (the owner ruled the two sentences in the third review of the
  specification): `claude-code-adapter.md` › Session fields and `event-schema.md` › Fields (`invocation`) say that an
  event whose record shows no invocation takes that of the last earlier record of its file that shows one, `unknown`
  when there is none. `_record_invocations` keeps the last invocation that a record of each file shows, and a record
  without `entrypoint` takes it; `event_identifiers` builds the identifier of an event from that invocation, and
  `map_session` its kind, so the two agree. The comments say "the
  event" where they say "the session" (PLAN-20): `mapping.py:786-787`, `:813-814`; `metrics/human.py:173-174`,
  `:253`; the docstrings of `tests/test_metrics.py:289`, `:292`, `:1299` and of `tests/test_scenarios.py:439`. The
  events already in the store keep `unknown` until a purge names the corrected version (ADR 0015).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.13: `index` — SQL indexes on the instant and on the session; a report reads its period

**Spec:** `architecture.md` › Local index; `product.md` › Phase 2 (criterion 1); D10.
**Covers:** behaviours —; debt Q-08; criteria C1, C10; depends on D10; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/index.py`, `tests/test_index.py`
  (`TestKeyIndex::test_a_scan_that_names_no_key_reads_the_table`: its assertion changes in Step 1)

**Interfaces:**
- Produces: `_LINES_TIMESTAMP_INDEX` and `_LINES_SESSION_INDEX` — `CREATE INDEX IF NOT EXISTS` at open, partial on
  `state = 'event'`; `INDEX_FORMAT` stays 1; no new public name.
- Uses: `sessions_between`, `session_events`, `_winning_events`, `_ensure_schema` (`index`).

- [ ] **Step 1: Write the failing test** (a class beside `TestKeyIndex`, with its `_RecordingIndex`; add the imports
  the file lacks):

```python
class TestPeriodIndexes(unittest.TestCase):
    """A report finds the sessions that meet its period through the index on the instant,
    and the events of those sessions through the index on the session (`architecture.md` ›
    Local index)."""

    def test_the_queries_of_a_period_read_the_indexes(self) -> None:
        with support.TemporaryFolder() as store_folder:
            _write_segment(store_folder, b"".join(
                _line(f"2026-11-{day:02d}T10:00:00.000Z", f"uid-{day}", INGESTED,
                      tool="example_tool", session_id=f"s-{day}", kind="prompt")
                for day in range(1, 31)))
            index = _RecordingIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            index.recorder.statements.clear()
            index.sessions_and_events(support.utc("2026-11-10T00:00:00"),
                                      support.utc("2026-11-11T00:00:00"),
                                      purges=store.PurgeSet.from_events([]))
            # the queries alone, as `_plans_of_key_lookups` filters them: `BEGIN` and `COMMIT`
            # of the read transaction give no row of `EXPLAIN QUERY PLAN`
            details = [" ".join(str(cell) for row in index.recorder.execute(
                "EXPLAIN QUERY PLAN " + statement, parameters).fetchall() for cell in row)
                       for statement, parameters in list(index.recorder.statements)
                       if statement.lstrip().upper().startswith("SELECT")]
            self.assertTrue(any("USING INDEX lines_timestamp" in detail for detail in details),
                            details)
            self.assertTrue(any("USING INDEX lines_session" in detail for detail in details),
                            details)
            # no read of the whole table
            self.assertFalse([detail for detail in details if "SCAN" in detail], details)
            index.close()
```

  The test of HEAD `TestKeyIndex::test_a_scan_that_names_no_key_reads_the_table` changes with Step 3: once
  `session_events` reads the keys of the sessions through `lines_key`, its assertion that no plan names `lines_key`
  fails. It stays in `TestKeyIndex`; its assertion becomes: the plans of `session_events` name `lines_key` for
  `key IN (…)` and read no whole table. The timestamp scan and the ledger scan keep the assertion of HEAD. It fails
  before Step 3, where the two statements of `session_events` scan the table, and passes after it:

```python
    # tests/test_index.py
    def test_a_scan_that_names_no_key_reads_the_table(self) -> None:
        # the timestamp scan and the ledger scan constrain no key, so the index on the key
        # gives them nothing: neither reads row by row in the order of the keys
        with support.TemporaryFolder() as store_folder:
            store.append_events(store_folder, MACHINE, [
                _event("2026-11-30T10:00:00.000Z", "uid-1",
                       tool="example_tool", session_id="session-1"),
                _event("2026-11-30T10:10:00.000Z", "uid-2",
                       tool="example_tool", session_id="session-1"),
                _ledger_event("2026-11-30T11:00:00.000Z", "entry-uid",
                              start="2026-11-30T09:00:00.000Z",
                              end="2026-11-30T09:30:00.000Z",
                              manual_mode="additional")], NOVEMBER)
            index = _RecordingIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            purges = store.PurgeSet.from_events([])
            ran = len(index.recorder.statements)
            self.assertEqual(
                len(index.session_events([("example_tool", "session-1")], purges=purges)), 2)
            # the statements of session_events, copied before the next call: each explanation
            # runs through the recorder too
            of_events = [(statement, parameters)
                         for statement, parameters in index.recorder.statements[ran:]
                         if statement.startswith("SELECT")]
            ran = len(index.recorder.statements)
            self.assertEqual(index.sessions_between(DAY_START, DAY_END, purges=purges),
                             {("example_tool", "session-1")})
            self.assertEqual(len(index.ledger_events_between(
                [(DAY_START, DAY_END)], purges=purges)), 1)
            scans = [(statement, parameters)
                     for statement, parameters in index.recorder.statements[ran:]
                     if statement.startswith("SELECT")]
            # the timestamp scan, the ledger scan
            self.assertEqual(len(scans), 2)
            for statement, parameters in scans:
                explained = index.recorder.execute(
                    "EXPLAIN QUERY PLAN " + statement, parameters).fetchall()
                with self.subTest(statement=statement):
                    self.assertNotIn("lines_key", " ".join(row[3] for row in explained))
            details = [(statement, " ".join(row[3] for row in index.recorder.execute(
                "EXPLAIN QUERY PLAN " + statement, parameters).fetchall()))
                       for statement, parameters in of_events]
            # session_events reads the index on the session, then the index on the key: no
            # statement of it reads the table whole, and the read of the keys names the index
            # on the key
            self.assertFalse([detail for statement, detail in details if "SCAN" in detail],
                             details)
            through_key = [detail for statement, detail in details if "key IN (" in statement]
            self.assertTrue(through_key, details)
            self.assertIn("lines_key", through_key[0], details)
            index.close()
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Two indexes, two queries through them** (`architecture.md` › Local index): `_ensure_schema` creates
  the index on the instant and the index on the session of each event; `sessions_between` finds the sessions that
  hold an event of the period through the first; `session_events` finds the event keys of those sessions through the
  second — the identifiers in chunks of 500 — in place of its read of every row of the table. Its rule "one read of
  the table when most are wanted" (`len(rowids) * 3 <= len(narrow)`) goes: the keys come through `lines_session`
  (`session_id IN (...)`, chunks of 500), then the rows of every copy of those keys through `lines_key`
  (`key IN (...)`, chunks of 500), always — also the copy under another `session_id`; its docstring follows. An
  older file of the index that the same version of the ledger wrote gains the two indexes at its first open, without
  a build again (D10). The benchmark (T5.4) measures the gain.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.13a: `cli`, `attribution`, `index` — `<project>` takes also the name that a report shows

**Spec:** `command-line.md` › Form (a project), › Exit codes (`ambiguous_name`); `metrics.md` › Attribution (the name
that reports show for a project); G0, P1.
**Covers:** behaviours —; debt —; criteria C10; depends on T0.0a, T0.13; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/attribution/names.py`,
  `src/ai_effort_ledger/attribution/__init__.py` (`shown_identifiers` in its imports and `__all__`: `cli` imports
  `attribution` through it), `src/ai_effort_ledger/index.py`, `tests/test_cli.py`, `tests/test_attribution.py`,
  `tests/test_index.py`, `docs/spec/architecture.md` (› Local index: one sentence)

**Interfaces:**
- Produces: `shown_identifiers(name: str, identities: Iterable[str]) -> list[str]` in `attribution/names.py` — the
  repository identities that show `name` in a report: those whose default name is `name`, and, when `name` holds a
  slash, those whose path ends with it; sorted;
  `_project(value: str | None, option: str, person: PersonConfiguration, identities: Iterable[str]) -> str | None` —
  the reader of `<project>` of `command-line.md` › Form, in this order: `-`, an identifier, the name of one entry,
  the name that one repository identity shows; a name that two entries give, or that two repository identities show,
  stops with `AmbiguousName`, which names the identifiers; `_given(options, person, identities)` and
  `_bucket(target, text, person, identities)` (`cli/entry_actions.py`) take the identities and hand them to
  `_project`; `_repository_identities(inside: Path, store: Path) -> set[str]` (`cli/entry_actions.py`) — makes the
  folder `inside` (`inside.mkdir(parents=True, exist_ok=True)`, as `entries` does) before it opens
  `LocalIndex(inside / INDEX_FILE)`, brings the local index up to date with the store, as `_update_index` does, and
  returns `repository_identities(purges=PurgeSet.from_events(index.purge_events()))` of it;
  `_LINES_REPO_HINT_INDEX` in `index.py` — `CREATE INDEX IF NOT EXISTS` at open, partial on
  `state = 'event'`, on `json_extract(event, '$.repo_hint')`; `INDEX_FORMAT` stays 1;
  `LocalIndex.repository_identities(*, purges: PurgeSet) -> set[str]` — the `repo_hint` of every copy that no purge
  blocks (a copy that loses to a newer copy of its key still names a repository the store holds, so it counts).
- Uses: `default_name` (`attribution/names.py`); `LocalIndex`, `purge_events` (`index`); `PurgeSet` (`store`);
  `INDEX_FILE` (`ingestion/run.py`); `inside_folder`, `_update_index` (`cli`); `PersonConfiguration.projects`
  (`configuration`).

- [ ] **Step 1: Write the failing tests**:

```python
    # tests/test_attribution.py
    def test_shown_identifiers_by_the_last_part_or_the_last_parts_of_the_path(self) -> None:
        root = "root-commit:0123456789abcdef0123456789abcdef01234567"
        identities = ["example.org/team-a/product", "example.org/team-b/product",
                      "example.org/shop", root]
        self.assertEqual(names.shown_identifiers("shop", identities), ["example.org/shop"])
        self.assertEqual(names.shown_identifiers("team-a/product", identities),
                         ["example.org/team-a/product"])
        self.assertEqual(names.shown_identifiers("product", identities),
                         ["example.org/team-a/product", "example.org/team-b/product"])
        self.assertEqual(names.shown_identifiers("0123456789ab", identities), [root])
        # the case counts; a part of a name is not a name; neither is the start of a path
        for name in ("Shop", "hop", "team", "example.org/team"):
            self.assertEqual(names.shown_identifiers(name, identities), [], name)

    # tests/test_index.py
    def test_repository_identities_come_through_the_index_on_the_identity(self) -> None:
        with support.TemporaryFolder() as store_folder:
            _write_segment(store_folder, _line("2026-11-30T10:00:00.000Z", "uid-1", INGESTED,
                                               repo_hint="example.org/team-a/product")
                           + _line("2026-11-30T11:00:00.000Z", "uid-2", INGESTED,
                                   session_id="s-2", repo_hint="example.org/shop")
                           + _line("2026-11-30T12:00:00.000Z", "uid-3", INGESTED))
            index = _RecordingIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            index.recorder.statements.clear()  # the statements of the update stay out
            # a store with no purge: the one statement through the index
            self.assertEqual(index.repository_identities(purges=store.PurgeSet.from_events([])),
                             {"example.org/team-a/product", "example.org/shop"})
            # the query alone: `BEGIN` and `COMMIT` of the read transaction give no row of
            # `EXPLAIN QUERY PLAN`
            [(statement, parameters)] = [pair for pair in index.recorder.statements
                                         if pair[0].lstrip().upper().startswith("SELECT")]
            detail = " ".join(row[3] for row in index.recorder.execute(
                "EXPLAIN QUERY PLAN " + statement, parameters))
            # the detail reads "SCAN lines USING INDEX lines_repo_hint": the test asserts
            # the index, never that no SCAN is in the detail
            self.assertIn("lines_repo_hint", detail)
            index.close()

    def test_a_purged_copy_gives_no_repository_identity(self) -> None:
        key = events.EventKey(source="example_tool", native_id="native-uid-copy")
        with support.TemporaryFolder() as store_folder:
            store.append_events(store_folder, MACHINE, [
                _event("2026-11-30T10:00:00.000Z", "uid-copy",
                       repo_hint="example.org/purged")], NOVEMBER)
            store.append_events(store_folder, OTHER_MACHINE, [
                _event("2026-11-30T10:00:00.000Z", "uid-copy", writer_version="0.2.0",
                       repo_hint="example.org/corrected")], NOVEMBER)
            index = LocalIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            self.assertEqual(index.repository_identities(purges=store.PurgeSet.from_events([])),
                             {"example.org/purged", "example.org/corrected"})
            correcting = store.PurgeSet.from_events([_purge("purge-1", [key], corrected="0.2.0")])
            # the blocked copy names no identity; its corrected copy names its own
            self.assertEqual(index.repository_identities(purges=correcting),
                             {"example.org/corrected"})
            index.close()
```

  In `tests/test_cli.py`, in `TestEntryActions` (the commands have the names of T0.0a): the method
  `_world_with_shown_names(self, base)` makes a set-up world whose store folder is a fixture store written by hand,
  with sessions of `example.org/team-a/product`, `example.org/team-b/product`, and `example.org/shop`
  (`session-team-a`, `session-team-b`, and `session-shop`, with their events on `2026-11-20`), and a person
  configuration with no `[[project]]` entry. `TestWrongUse` gains one subcase of a fresh world, whose store folder
  holds no `stores/<store id>/` yet, in `test_declared_add_annotation_interval_without_its_end`: `declared add
  annotation` with `--from`, a project, and no `--to` (`--note` is optional) stops with `missing_argument` that
  names `--to`, after the project resolves through the index, not with an error of the index.

```python
    # tests/test_cli.py
    def test_project_takes_the_name_that_a_report_shows(self) -> None:
        with support.TemporaryFolder() as base:
            world = self._world_with_shown_names(base)
            context = build_context(world)
            for words in (["declared", "add", "annotation", "--session", "session-shop",
                           "--project", "shop", "--note", "Invented note."],
                          ["declared", "add", "manual-entry", "--from", "2026-11-20T10:00",
                           "--to", "2026-11-20T11:00", "--mode", "overlapping",
                           "--project", "team-a/product"],
                          ["timesheet", "confirm", "2026-11-20", "--set", "shop=1h"]):
                with self.subTest(words=" ".join(words)):
                    code, _, error = run_action(world, words, context)
                    self.assertEqual(code, 0, error)
            self.assertEqual(
                [(one["kind"], one["project"]) for one in stored_events(world)
                 if one["source"] == "ledger" and one["kind"] in ("annotation", "manual_entry")],
                [("annotation", "example.org/shop"),
                 ("manual_entry", "example.org/team-a/product")])

    def test_a_shown_name_of_two_projects_stops_with_ambiguous_name(self) -> None:
        with support.TemporaryFolder() as base:
            world = self._world_with_shown_names(base)
            held = stored_events(world)
            line = ("The name product gives more than one identifier: name one of "
                    "example.org/team-a/product, example.org/team-b/product with --project.")
            code, shown, error = run_action(world, [
                "--json", "declared", "add", "annotation", "--session", "session-shop",
                "--project", "product", "--note", "Invented note."])
            self.assertEqual((code, error), (1, f"error: {line}\n"))
            self.assertEqual(json.loads(shown)["error"], {
                "code": "ambiguous_name",
                "values": {"option": "--project", "name": "product",
                           "identifiers": ["example.org/team-a/product",
                                           "example.org/team-b/product"]},
                "message": line})
            self.assertEqual(stored_events(world), held)  # no event is written

    def test_a_value_that_nothing_resolves_stays_as_typed(self) -> None:
        with support.TemporaryFolder() as base:
            world = self._world_with_shown_names(base)
            context = build_context(world)
            code, _, error = run_action(world, [
                "declared", "add", "annotation", "--session", "session-shop", "--project",
                "Shop", "--note", "Invented note."], context)
            self.assertEqual(code, 0, error)
            [annotation] = [one for one in stored_events(world)
                            if one["kind"] == "annotation"]
            self.assertEqual(annotation["project"], "Shop")
            code, shown, error = run_action(
                world, ["report", "day", "2026-11-20", "--json"], context)
            self.assertEqual(code, 0, error)
            self.assertIn(("declared_project_unknown", {"project": "Shop"}),
                          [(warning["code"], warning["values"])
                           for warning in json.loads(shown)["warnings"]])
```

  Beside them: `test_project_takes_the_name_that_a_report_shows` gains the subcase of a fourth session, of
  `mirror.example.org/example.org/shop`, where `--project example.org/shop` writes `example.org/shop` (a value
  among the identities counts as an identifier); a `[[project]]` entry `example.org/storefront` named `shop`, in a
  store that holds `example.org/shop`, makes `--project shop` write `example.org/storefront`; and an index file
  that this version built before the index on the identity gains it at its first open:

```python
    # tests/test_cli.py
    def test_the_name_of_an_entry_wins_over_a_shown_name(self) -> None: ...
    # tests/test_index.py
    def test_an_older_file_gains_the_index_on_the_identity(self) -> None: ...
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Take the shown name** (`command-line.md` › Form). `shown_identifiers` uses `default_name` for the last
  part and for the 12 characters of a root-commit hash, and `identity.endswith("/" + name)` for the last parts of a
  path; `_project` asks it after the entries of the person configuration, and raises `AmbiguousName` with the
  identifiers when it gives more than one. `index.py` creates the index `lines_repo_hint` at open, as T0.13 creates its
  two (D10): an index that the same version of the ledger built before gains it at its first open, without a build
  again. `repository_identities` reads the identities of the events through it, with this statement, when
  `purges.holds_keys()` is false:

```sql
SELECT DISTINCT json_extract(event, '$.repo_hint') FROM lines
WHERE state = 'event' AND json_extract(event, '$.repo_hint') IS NOT NULL
```

  Its plan line reads `SCAN lines USING INDEX lines_repo_hint`, so the test asserts the index and never that no `SCAN`
  is in the plan. When a purge holds keys, a statement of the same where clause through `lines_repo_hint` reads the
  event of each copy alone, and `repository_identities` keeps the `repo_hint` of each copy that `purges.blocks` does
  not block, the copies decoded as `_winning_events` decodes them — not through `_winning_events` itself, whose where
  clause selects only what every copy of a key shares (`ingestion.md` › Store: a purged copy gives no identity).
  `declared_add_annotation`, `declared_add_manual_entry`, and `timesheet_confirm` call the helper
  `_repository_identities(inside, store)` before they resolve a project: it makes the folder of the index when a fresh
  world has none (the three callers make `inside` only after they resolve the project), brings the local index up to
  date with the store, as `_update_index` does, and returns `repository_identities(purges=...)` of the index, with the
  purges of the store, when the index holds every event of the store. Each gives what it returns to `_project` as
  `identities`: the first two directly, the third through the chain `_given(options, person, identities)` and
  `_bucket(target, text, person, identities)`, which hand it on. When no repository identity shows the value, it stays
  as typed. The name of an entry wins over a name that a report shows, and a value among the identities counts as an
  identifier. `architecture.md` › Local index gains one sentence: "The first command that needs the local index of
  a store on a machine makes it, also a command that then stops."
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.14: `index` — `confirmations_of` deduplicates the days and reads them in chunks

**Spec:** `architecture.md` › Local index; `command-line.md` › Exit codes (a command that stops writes a stop error).
**Covers:** behaviours —; debt Q-22; criteria C10; depends on T0.13; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/index.py`, `tests/test_index.py`

**Interfaces:**
- Produces: no new name; `confirmations_of(days: Iterable[str], *, purges: PurgeSet) -> list[Event]` keeps its
  signature and accepts any number of days.
- Uses: `_winning_events` with `selections` (`index`).

- [ ] **Step 1: Write the failing test** (in `TestQueries`; add `date` and `timedelta` to the imports if the file
  lacks them; `sqlite3` is imported already):

```python
    def test_confirmations_of_many_days_reads_in_chunks(self) -> None:
        with support.TemporaryFolder() as store_folder:
            index = LocalIndex(store_folder / "index.sqlite")
            start = date(2026, 11, 30)
            # one day more than the variables that this SQLite takes in one statement: the
            # list fails before the change on every build; `days + days` holds twice as many
            limit = index._connect().getlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER)
            days = [(start + timedelta(days=number)).isoformat() for number in range(limit + 1)]
            first = _ledger_event("2026-11-30T10:00:00.000Z", "confirm-uid-1",
                                  kind="timesheet_confirmation", day=days[0],
                                  entries=[{"duration": 1800}])
            later = days[-1]                    # a day of the last chunk
            second = _ledger_event(f"{later}T10:00:00.000Z", "confirm-uid-2",
                                   kind="timesheet_confirmation", day=later,
                                   entries=[{"duration": 1800}])
            store.append_events(store_folder, MACHINE, [first, second], NOVEMBER)
            index.update(store_folder)
            purges = store.PurgeSet.from_events([])
            expected = [{**first, "ingested_at": INGESTED}, {**second, "ingested_at": INGESTED}]
            self.assertEqual(index.confirmations_of(days, purges=purges), expected)
            self.assertEqual(index.confirmations_of(days + days, purges=purges), expected)
            index.close()
```

- [ ] **Step 2: Run and see it fail** (`sqlite3.OperationalError: too many SQL variables`, on every SQLite build).
- [ ] **Step 3: Chunk the days**: `confirmations_of` keeps each day once and reads them in chunks of 500 variables,
  through `selections` of `_winning_events`, and sorts the result as today; a period of any length stops no command.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.15: `ingestion` — the size and the time of change of a file are recorded before the adapter reads it

**Spec:** `ingestion.md` › Frequency (the record of each file of a session), › Store; `product.md` › Phase 1
(criterion 2); `architecture.md` › Data flow (steps 4 and 9).
**Covers:** behaviours —; debt Q-31, Q-27; criteria C10, P1-2 (kept); depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/ingestion/run.py`, `src/ai_effort_ledger/ingestion/state.py`, `tests/test_ingestion.py`

**Interfaces:**
- Produces: no new name; `_ingest` records `state.files` and `state.file_versions` before it calls `read_sessions`.
- Uses: `file_stamp`, `SourcesState` (`ingestion/state.py`); `sessions_to_read`.

- [ ] **Step 1: Write the failing tests** (in `RunIngestion`; `build_world`, `ingest`, `prompt_of`, `settle`,
  `SETTLE`, `_UUID_ONE`, `_UUID_TWO`, and `_TOOL_AT` are of the file; `write_session`, `session_file`,
  `output_record`, and `stored_events` of `support`):

```python
    def test_held_back_events_enter_at_the_first_ingestion_after_the_settle_time(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            # a prompt, then the last response: a session that is not settled holds it back
            support.write_session(world.logs, "session-one", [
                prompt_of(_UUID_ONE),
                support.output_record("Invented answer.", _TOOL_AT, _UUID_TWO, "msg_last_01")],
                {}, base / "work")
            path = support.session_file(world.logs, "session-one")
            settle([path])                    # of this file: two settle times before `NOW`
            changed = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
            # one second before the settle time passes: the session is not settled yet
            first = ingest(world, now=changed + timedelta(seconds=SETTLE - 1))
            count = len(support.stored_events(world.store_folder))
            self.assertEqual(first.sources[0].sessions_held_back, 1)
            # the same file, older now
            second = ingest(world, now=changed + timedelta(seconds=3 * SETTLE))
            self.assertEqual(second.sources[0].sessions_held_back, 0)
            self.assertGreater(len(support.stored_events(world.store_folder)), count)

    # test_a_record_appended_during_the_reading_enters_at_the_next_ingestion: an adapter that
    # appends one record to the file after it read it; the record that `run_ingestion` keeps
    # was taken before the reading, so the next ingestion reads the file again
```

  The second test wraps `support.adapters_for_tests(world.home)` in an adapter whose `read_sessions` appends a
  settled prompt record to the main file after it reads, calls `ingestion.run_ingestion` twice with it, and asserts
  that the event of the appended record is absent after the first call and present after the second.
- [ ] **Step 2: Run and see it fail**: only the second test fails before the change; the first pins the behaviour of
  today and passes.
- [ ] **Step 3: Record first, read second**: the loop that records the size and the time of change of each file of
  the sessions to read moves before the call of `read_sessions` of its adapter — step 4 of the data flow, no more
  step 9 — so a record that the agent tool writes between the reading and the end of the ingestion changes the size
  the ingestion recorded and enters at the next ingestion (`ingestion.md` › Frequency). The sessions held back are
  read again although their files did not change, as today. The docstrings of `run.py` and of `state.py` say it.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.16: `selection`, `index`, `events` — `newer_schema_version`; left-out lines keep their fields

**Spec:** `event-schema.md` › Encoding (the warning of an older ledger); `command-line.md` › JSON documents
(`newer_schema_version`); ADR 0023; G0, P2.
**Covers:** behaviours —; debt Q-26; criteria C10; depends on T0.14; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`,
  `tests/test_events.py`, `tests/test_selection.py`, `tests/test_index.py`

**Interfaces:**
- Produces: `LocalIndex.newer_between(start: datetime, end: datetime, days: Iterable[str], kinds: Iterable[str] | None
  = None) -> bool` — the index holds a line of a newer schema version, of any state, that is of one of the kinds (of
  any kind when `kinds` is `None`) and whose `timestamp` or interval meets `[start, end)` of the period, or whose
  `day` is one of `days`, the names of the days of the period (read in chunks, as T0.14 reads): a day of the person
  is no range of UTC instants;
  `LocalIndex.newer_in(sessions: Iterable[str] | None, kinds: Iterable[str] | None) -> bool` — the index holds a line
  of a newer schema version that is of one of the kinds (of any kind when `kinds` is `None`) and of one of the
  sessions (of any session when `sessions` is `None`); the session of a line is its `session_id`, or the session that
  an annotation of a session `annotates`; a line left out is a line of its session;
  `Decoded(state, event, newer, known: Event | None = None)`, `known` the last field (D13): `event` stays `None`
  unless the state is `event`; `known` is the event itself for the state `event`, for a left-out line the fields of
  `FIELDS` whose value passes its `ENCODINGS` check (a field of another shape is dropped, and the line stays left
  out), and `None` for a broken line. The filters of the two functions follow one rule: `None` means any
  session or any kind, an empty iterable none — no line is of one of none, so the answer is false.
- Uses: `decode_line`, `Decoded`, `FIELDS`, `ENCODINGS` (`events`); `_row`, `has_newer` (`index`); `select`,
  `_warnings`, `_day_names` (`selection`).

- [ ] **Step 1: Write the failing tests** (`_event`, `_declared`, `_write`, `_select` are the helpers of
  `tests/test_selection.py`; `_line`, `_write_segment`, `INGESTED` those of `tests/test_index.py`; `sample_event`,
  `NEWER` those of `tests/test_events.py`):

```python
    # tests/test_events.py
    def test_a_left_out_line_keeps_the_fields_it_shows_in_known(self) -> None:
        decoded = events.decode_line(
            events.encode_event(sample_event(schema_version=NEWER, kind="daydream",
                                             writer_version=1)))
        self.assertEqual((decoded.state, decoded.event), ("left_out", None))
        self.assertEqual(decoded.known["timestamp"], sample_event()["timestamp"])
        self.assertEqual(decoded.known["kind"], "daydream")  # the column of the index
        self.assertNotIn("writer_version", decoded.known)   # another shape: dropped
        read = events.decode_line(events.encode_event(sample_event()))
        self.assertEqual(read.known, read.event)

    # tests/test_selection.py
    def test_a_newer_line_far_from_the_report_gives_no_warning(self) -> None:
        with support.TemporaryFolder() as store_folder:
            inside = _event("2026-11-30T10:00:00.000Z", "uid-inside")
            away = _event("2026-11-20T10:00:00.000Z", "uid-away", session_id=OTHER_SESSION,
                          schema_version=events.SCHEMA_VERSION + 1, kind="invented_kind")
            _write(store_folder, [inside, away])
            given = _select(store_folder)
            self.assertFalse(given.newer)
            self.assertNotIn({"code": "newer_schema_version", "values": {}}, given.warnings)

    def test_a_period_with_no_session_reads_no_newer_line(self) -> None:
        with support.TemporaryFolder() as store_folder:
            away = _event("2026-11-20T10:00:00.000Z", "uid-away", session_id=OTHER_SESSION,
                          schema_version=events.SCHEMA_VERSION + 1, kind="invented_kind")
            _write(store_folder, [away])
            given = _select(store_folder)       # the report reads no session: an empty set
            self.assertFalse(given.newer)
            self.assertNotIn({"code": "newer_schema_version", "values": {}}, given.warnings)
            index = LocalIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            self.assertFalse(index.newer_in((), None))    # no session: none of them
            self.assertTrue(index.newer_in(None, None))   # `None`: any session
            index.close()

    def test_a_newer_line_read_at_any_instant_or_in_the_margin_warns(self) -> None:
        newer = {"schema_version": events.SCHEMA_VERSION + 1}
        september = "2026-09-10T10:00:00.000Z"
        inside = _event("2026-11-30T10:00:00.000Z", "uid-inside")
        retracted = {"source": "example_tool", "native_id": "native-uid-inside"}
        cases = {
            "retraction": _declared(september, "uid-retraction", kind="retraction",
                                    retracts=retracted, **newer),
            "annotation": _declared(september, "uid-annotation", kind="annotation",
                                    project="project-a",
                                    annotates={"tool": TOOL, "session_id": SESSION}, **newer),
            "margin": _event("2026-12-01T01:00:00.000Z", "uid-ahead", kind="invented_kind",
                             **newer),
        }
        for name, case in cases.items():
            with self.subTest(name):
                with support.TemporaryFolder() as store_folder:
                    _write(store_folder, [inside, case])
                    given = _select(store_folder)
                    self.assertTrue(given.newer)
                    self.assertIn({"code": "newer_schema_version", "values": {}}, given.warnings)
        # "day": a newer line of no session whose `day` is the day of the report and whose
        # instant is in September warns; the same line on the day before does not
        for day, warns in (("2026-11-30", True), ("2026-11-29", False)):
            with self.subTest("day", day=day), support.TemporaryFolder() as store_folder:
                _write(store_folder, [inside, _declared(september, "uid-day",
                                                        kind="invented_kind", day=day, **newer)])
                self.assertEqual(_select(store_folder).newer, warns)

    def test_a_left_out_line_keeps_its_columns(self) -> None:                 # tests/test_index.py
        with support.TemporaryFolder() as store_folder:
            _write_segment(store_folder, _line(
                "2026-11-30T11:00:00.000Z", "uid-ahead", INGESTED, session_id="s-1",
                schema_version=events.SCHEMA_VERSION + 1, kind="invented_kind"))
            index = LocalIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            rows = index._connect().execute(
                "SELECT state, newer, timestamp, kind, session_id FROM lines").fetchall()
            self.assertEqual(rows, [("left_out", 1, "2026-11-30T11:00:00.000Z",
                                     "invented_kind", "s-1")])
            index.close()
```

  `test_newer_schema_warns` and `test_lines_of_an_earlier_update_still_warn` (`tests/test_selection.py:310-338`)
  stay: their newer line is in the period, and the left-out one is found through its kept instant.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Keep the fields, then ask the period and the reads**: `decode_line` gives a left-out line its known
  fields in `known` (`state` `left_out`, `newer` true, `event` `None`); `_keeps` (`ingestion/run.py`) and the five test
  helpers that read `event is None` stay as they are. `index._row` writes for a left-out row the columns `source`,
  `tool`, `session_id`, `kind`, `timestamp`, `ingested_at`, `day`, `start`, `end`, and `event` = the JSON of `known`,
  with `key` NULL; `newer_in` reads `annotates` from `event` for both states, and every read except `newer_between` and
  `newer_in` keeps `state = 'event'`. `select` asks `newer_between` with the bounds of its period,
  `_day_names(first, last)`, and any kind, then `newer_in` three times: for every line of the sessions that it reads,
  with any kind; for the retractions and the purges of any instant, with `sessions=None` — any session — and their two
  kinds; and for the annotations of the sessions that it reads. The warning comes once when one of the four is true
  (`event-schema.md` › Encoding): a line of a newer schema version has its `timestamp`, its interval, or its `day` in
  the period of the report, or is among the events that the report reads, at any instant or in its sessions. A newer
  line of another period, in a session that the report does not read, gives none; a report that reads no session gives
  none either (an empty iterable of sessions means none). A read at any instant that a later task adds (T1.6, T2.14)
  asks `newer_between` with the bounds and the day names of its period and the kinds it reads, or `newer_in` with
  the sessions and the kinds it reads, for the rows that it returns; a call that means any session passes
  `sessions=None`. `has_newer` stays for the tests of the index. `INDEX_FORMAT` stays. An index keeps the reading of the
  reader that wrote it: an index built before this task keeps the empty columns of its left-out lines, and so misses the
  warning that an empty index gives, which `architecture.md` › Local index does not allow (no result depends on the
  index). T2.1 makes another version of the ledger build the index again (D10), so the first update of 0.1.2 builds an
  index of 0.1.1 again; on the branch before T2.1, `index rebuild` does it.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.18: `attribution` — one `manual_entry_overlap` for each `additional` entry that loses an overlap

**Spec:** `metrics.md` › Declared values (the modes), › Attribution (two entries of the same mode);
`command-line.md` › JSON documents (`manual_entry_overlap`).
**Covers:** behaviours —; debt Q-34; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/attribution/split.py`, `tests/test_attribution.py`

**Interfaces:**
- Produces: no new name; `_entry_overlap_changes` warns for the entries of mode `additional` too.
- Uses: `attribute`, `Metrics.manual`, `Metrics.warnings`, `event_key`.

- [ ] **Step 1: Write the failing tests** (the helpers `_person`, `_manual_entry`, `_signal`, `_at`, `_REPO`, and
  `figures_of` are those of `tests/test_attribution.py`):

```python
    def test_an_additional_entry_that_loses_to_another_entry_warns(self) -> None:
        person = _person(projects=[ProjectName("acme/first", "Invented First"),
                                   ProjectName("acme/second", "Invented Second")])
        earlier = _manual_entry(_at("10:00"), _at("11:00"), "entry-earlier",
                                timestamp=_at("09:00"), mode="additional", project="acme/first")
        later = _manual_entry(_at("10:30"), _at("11:30"), "entry-later",
                              timestamp=_at("09:05"), mode="additional", project="acme/second")
        _, report = self.figures_of([], [earlier, later], person)
        self.assertEqual(report.warnings, [{"code": "manual_entry_overlap",
                                            "values": {"event_uid": "entry-earlier"}}])

    def test_an_additional_entry_that_loses_twice_warns_once(self) -> None:
        person = _person(projects=[ProjectName("acme/older", "Invented Older"),
                                   ProjectName("acme/newer", "Invented Newer")])
        signal = _signal(_at("10:00"), "uid-only", repo_hint=_REPO)    # measured 09:59-10:00
        overlapping = _manual_entry(_at("10:10"), _at("10:15"), "entry-overlapping",
                                    timestamp=_at("09:00"), project="acme/older")
        additional = _manual_entry(_at("09:50"), _at("10:20"), "entry-additional",
                                   timestamp=_at("09:05"), mode="additional",
                                   project="acme/newer")
        _, report = self.figures_of([signal], [overlapping, additional], person)
        # it loses to measured human time and to the overlapping entry: one warning
        self.assertEqual(report.warnings, [{"code": "manual_entry_overlap",
                                            "values": {"event_uid": "entry-additional"}}])
```

  `test_entry_rank_dominates_timestamp` (`:1062-1079`) expects `[]` today: it expects one warning, for
  `entry-newer`, the `additional` entry that loses 10:10–10:15 to the entry in mode `overlapping`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Warn for each overlap removed**: the report gives one `manual_entry_overlap`, with the `event_uid` of
  the entry, for each entry in mode `additional` that loses an overlap — to measured human time, as today, or to another
  manual entry (`metrics.md` › Declared values: the report warns about every overlap it removed, also when another
  manual entry takes the time). `_entry_overlap_changes` gives the warning of an `additional` entry that loses to
  another manual entry, and skips an `event_uid` that `metrics.warnings` already names (the loss to measured time stays
  in `metrics/classes.py`): one warning for each entry, whatever it loses to. The docstring of the split
  (`split.py:9-11`) gains the rule of the mode. The fixture `manual_entries` holds no entry that loses to another: its
  expected files stay.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.19: `declared` — `declared_value_below_measured` compares with the values that the report shows

**Spec:** `metrics.md` › Declared values (the comparison in whole seconds that the report shows).
**Covers:** behaviours —; debt Q-24; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/declared.py`, `tests/test_declared.py`

**Interfaces:**
- Produces: no new name; `_below_measured` takes the lines of the timesheet in the place of the exact figures.
- Uses: `TimesheetLine.measured`, `day_figures` (`declared`).

- [ ] **Step 1: Write the failing test** (in `DayFiguresTests`; the test builds its `Metrics` by hand and passes
  them, with the annotations, through `split.attribute` and `day_figures`, as
  `test_no_warning_when_declared_equals_shown_measured` does near `tests/test_declared.py:463`):

```python
    def test_the_comparison_sums_the_values_that_the_report_shows(self) -> None:
        """Two projects of two work items, four intervals of 100.6 s of human time that
        do not overlap: the person shows 402 s and the buckets 101, 101, 100, 100, so the
        first project shows 202 and the second 200. A declared value of 201 warns for the
        first project and not for the second (metrics.md › Declared values)."""
        person = _person([ProjectName(_ALPHA, "Alpha"), ProjectName(_BETA, "Beta")])
        starts = ("10:00", "10:05", "10:10", "10:15")
        repos = (_ALPHA, _ALPHA, _BETA, _BETA)
        signals = [_signal(_at(start), f"uid-{number}", repo_hint=repo, session_id=f"s-{number}")
                   for number, (start, repo) in enumerate(zip(starts, repos))]
        metrics = Metrics([HumanInterval(_ms(start), _ms(start) + 100_600, signal, "signal_gap")
                           for start, signal in zip(starts, signals)], [], [], [], [])
        # four annotations give the sessions their work items, `w1` and `w2` of each project
        notes = [{"schema_version": events.SCHEMA_VERSION, "source": "ledger",
                  "event_uid": f"note-{number}", "timestamp": _at("12:00"),
                  "writer_version": "0.1.0", "actor": "human", "kind": "annotation",
                  "machine": _MACHINE, "work_item": item,
                  "annotates": {"tool": _TOOL, "session_id": f"s-{number}"}}
                 for number, item in enumerate(("w1", "w2", "w1", "w2"))]
        confirmation = _confirmation("uid-one", _at("18:00"), [_entry(_ALPHA, 201),
                                                               _entry(_BETA, 201)])
        local_days = support.scenario_days()
        report = split.attribute(signals, notes, [], metrics, person, local_days, [confirmation])
        figures = day_figures(_DAY, report, stream_of(signals), [confirmation], set(),
                              local_days, _PARAMETERS)
        # the four work items, then the two projects without a work item, which measure 0
        self.assertEqual([line.measured for line in figures.timesheet.lines],
                         [101, 101, 100, 100, 0, 0])
        self.assertEqual(figures.timesheet.measured_total, 402)         # the person
        self.assertEqual(figures.timesheet.warnings,
                         [{"code": "declared_value_below_measured",
                           "values": {"project": _ALPHA}}])
```

  `test_declared_below_measured_warns_per_project` and `test_no_warning_when_declared_equals_shown_measured`
  (`tests/test_declared.py:442-480`) stay green.
- [ ] **Step 2: Run and see it fail** (no warning today: the fresh division of the exact figure gives 201).
- [ ] **Step 3: Compare what the report shows**: `_below_measured` sums, for each project, the `measured` of its
  lines of the timesheet — the values in whole seconds that the report shows — and compares the declared value of
  the project with that sum (`metrics.md` › Declared values); the division of the exact figures among the projects
  is no more repeated there.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.20: `reports`, `declared` — `report day` takes the whole seconds of the timesheet division

**Spec:** `metrics.md` › Declared values (the division of the whole seconds of a day), › Agent time;
`command-line.md` › JSON documents (`report day`); `product.md` › Phase 1 (criterion 4).
**Covers:** behaviours —; debt Q-23; criteria C10, P1-4 (kept); depends on T0.19; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/documents.py`, `tests/test_reports.py`, `tests/fixtures/text/day-en.txt`

**Interfaces:**
- Produces: no new public name; `day_document(figures: DayFigures, names: Names) -> dict` keeps its signature, and
  `_measures` takes the whole seconds of its holder.
- Uses: `largest_remainder`, `bucket_order`, `_seconds` (`declared`); `DayTimesheet.lines`.

- [ ] **Step 1: Write the failing test** (in `DayDocumentTests`; `_day_of_milliseconds` and `_names` are the helpers
  of `tests/test_reports.py`):

```python
    def test_the_measures_take_the_seconds_that_the_timesheet_shows(self) -> None:
        document = reports.day_document(_day_of_milliseconds(), _names())
        alpha, beta = document["work_items"][0], document["projects"][1]
        self.assertEqual((alpha["human_time"], beta["human_time"]), (1201, 1100))
        # the sum of the lines: on a measured day, the total
        self.assertEqual(document["person"]["human_time"], 2301)
        # the whole seconds of the person (DayTimesheet.agent_time, 2201) divided over the
        # buckets (largest_remainder): they add up to the total, and the work item takes
        # 1500 where its 1500.5 s rounded alone would give 1501
        self.assertEqual((alpha["agent_time"], beta["agent_time"]), (1500, 701))
        self.assertEqual(document["person"]["agent_time"], 2201)
        self.assertEqual((document["person"]["blocked_time"], beta["blocked_time"]),
                         (1401, 1401))
```

  The tests that read `_day_of_milliseconds()` today are updated to the seconds of the timesheet (the agent time of
  the work item shows 1500; the human time of Beta is 1100 with its manual entry).
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: One division, read at every level** (`metrics.md` › Declared values): the human time of a project is the
  sum of the `with_manual` of its lines, and that of the person the sum of the `with_manual` of every line (the total of
  the day on a measured day only; on a declared day the declared total stays in `declared`); the agent time of the
  person divides among the buckets with `largest_remainder`, ties in `bucket_order`, and a project takes the sum of its
  buckets; the blocked time of each holder is rounded alone, as today.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.21: `reports`, `declared` — the totals row shows three values; two keys of the timesheet

**Spec:** `command-line.md` › Reports (the totals row of a day), › JSON documents (`timesheet show`,
`report timesheet`).
**Covers:** behaviours —; debt Q-02; criteria C10, P1-9 (kept); depends on T0.20; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/reports/documents.py`,
  `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`,
  `tests/test_declared.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, and the expected files of
  `timesheet-show`, `report-timesheet`, and `report-timesheet-freeze` of `tests/fixtures/expected/{en,it}/`

**Interfaces:**
- Produces: `DayTimesheet.with_manual_entries_total: int | None = None` at the end of the NamedTuple (D13): the
  measured human time with manual entries of a declared day, None on a measured day, where it equals `total`; the
  JSON key `with_manual_entries_total` in `timesheet show` and in each day of `report timesheet`, and `proposed_total`
  in `timesheet show`; the shape tables of `frozen.py` take the two keys.
- Uses: `day_figures` (`declared`); `_timesheet_of`, `timesheet_day_document` (`reports/documents.py`);
  `_totals_row`, `_day_sections`, `_TIMESHEET_COLUMNS` (`reports/text.py`); the label `with_manual_entries`.

- [ ] **Step 1: Write the failing tests** (`_sheet` of `tests/test_reports.py` gains the new field: the sum of the
  `with_manual` of its lines on a declared day):

```python
    def test_the_documents_hold_the_totals_of_the_day(self) -> None:      # tests/test_reports.py
        declared = _day_figures(_DAY, "declared_day", (3000, 2000, None), None)
        measured = _measured()
        report = reports.timesheet_document([declared, measured], _names())
        self.assertEqual([day["with_manual_entries_total"] for day in report["days"]],
                         [7200, None])
        day = reports.timesheet_day_document(declared, {(_ALPHA, _ITEM): 2900,
                                                        UNATTRIBUTED: 100}, _names())
        self.assertEqual(day["proposed_total"], 3000)
        self.assertIsNone(reports.timesheet_day_document(declared, None,
                                                         _names())["proposed_total"])
```

  In `tests/test_declared.py`, the days built by `day_figures` hold the new total on a declared day and None on a
  measured day. `test_timesheet_day_keys` (`tests/test_reports.py:688-690`) takes `with_manual_entries_total` and
  `proposed_total`; the list order of the keys follows `command-line.md:524` (… `measured_total`,
  `with_manual_entries_total`, `human_time_at_idle_gaps`, `unknown_invocation_share`, `proposed_total`, `entries`,
  `context`).
  The report tests en/it of `timesheet show`, `report timesheet`, and `report timesheet --freeze` read their expected
  files again: the totals row holds three values, and the totals row of `timesheet show <day>` the sum of the proposed
  values under the column `proposed`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Three cells, three keys** (`command-line.md` › Reports, › JSON documents): `day_figures` fills
  `with_manual_entries_total` with the sum of the `with_manual` of the lines of a declared day; the documents write
  it, and `timesheet_day_document` the sum of the proposed values; `_totals_row` writes the measured human time of
  the day, its measured human time with manual entries, and its total human time — the declared total on a declared
  day — under their columns, and the sum of the proposed values under `proposed` when the table holds it.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.22: `reports`, `language` — `report day` on a declared day shows the declared values

**Spec:** `command-line.md` › Reports (`report day`), › JSON documents (`report day`).
**Covers:** behaviours —; debt Q-03; criteria C10, P1-9 (kept); depends on T0.21; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/reports/frozen.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, and the
  expected files of `report day` in the two languages:
  `tests/fixtures/expected/en/report-day_annotations.json`, `tests/fixtures/expected/en/report-day_annotations.txt`,
  `tests/fixtures/expected/en/report-day_declared_day.json`, `tests/fixtures/expected/en/report-day_declared_day.txt`,
  `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`,
  `tests/fixtures/expected/en/report-day_frozen_period.json`, `tests/fixtures/expected/en/report-day_frozen_period.txt`,
  `tests/fixtures/expected/en/report-day_manual_entries.json`,
  `tests/fixtures/expected/en/report-day_manual_entries.txt`,
  `tests/fixtures/expected/en/report-day_measured_day.json`, `tests/fixtures/expected/en/report-day_measured_day.txt`,
  `tests/fixtures/expected/en/report-day_parallel_agents.json`,
  `tests/fixtures/expected/en/report-day_parallel_agents.txt`,
  `tests/fixtures/expected/it/report-day_annotations.json`, `tests/fixtures/expected/it/report-day_annotations.txt`,
  `tests/fixtures/expected/it/report-day_declared_day.json`, `tests/fixtures/expected/it/report-day_declared_day.txt`,
  `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt`,
  `tests/fixtures/expected/it/report-day_frozen_period.json`, `tests/fixtures/expected/it/report-day_frozen_period.txt`,
  `tests/fixtures/expected/it/report-day_manual_entries.json`,
  `tests/fixtures/expected/it/report-day_manual_entries.txt`,
  `tests/fixtures/expected/it/report-day_measured_day.json`, `tests/fixtures/expected/it/report-day_measured_day.txt`,
  `tests/fixtures/expected/it/report-day_parallel_agents.json`,
  `tests/fixtures/expected/it/report-day_parallel_agents.txt`,
  `tests/fixtures/expected/{en,it}/report-day-freeze_measured_day.{json,txt}`, `tests/fixtures/text/day-en.txt`,
  `tests/test_store_machines.py`

**Interfaces:**
- Produces: the key `declared` in the document of the person, of each project, and of each work item of
  `report day` — the total of the day, the sum of the entries of the project, the sum of the entries with the work
  item — and None on a measured day; the key `project` in the document of each work item. `declared` is the last key
  of each holder (after `activity_classes` for the person, after `inferred_agent_share` for a project and a work
  item), and `project` is the first key of a work item, before `work_item` (the order of `command-line.md:528`).
- Uses: `_measures`, `_project_document`, `_work_item_document`, `day_document` (`reports/documents.py`);
  `_day_report`, `_measures_row` (`reports/text.py`); the labels `human_time` and `with_manual_entries`;
  `_MEASURE_KINDS` and `_WORK_ITEM_KINDS` (`reports/frozen.py`).

- [ ] **Step 1: Write the failing test** (in `DayDocumentTests`; `_declared`, `_measured`, `_names`, `_ALPHA` are
  the helpers of `tests/test_reports.py`):

```python
    def test_a_declared_day_holds_the_declared_value_of_each_holder(self) -> None:
        figures = _declared()
        document = reports.day_document(figures, _names())
        self.assertEqual(document["person"]["declared"], figures.timesheet.total)
        self.assertEqual([held["declared"] for held in document["work_items"]],
                         [line.declared for line in figures.timesheet.lines
                          if line.bucket[1] is not None])
        self.assertIsNone(reports.day_document(_measured(), _names())["person"]["declared"])
        self.assertEqual(document["work_items"][0]["project"], {"id": _ALPHA, "name": "Alpha"})
```

  The four exact-key tests of `tests/test_reports.py` — `test_day_keys` (`:480-514`),
  `test_parallel_ratio_of_every_holder` (`:518-539`), `test_human_time_is_the_human_time_with_manual_entries`
  (`:573-606`) and `test_classes_add_up_in_whole_seconds` (`:625-669`) — take `declared` and `project` at those
  places. The report tests en/it of `report day` read their expected files again: the declared day holds `declared` in
  its JSON document and the column "With manual entries" in its text, the measured day "Human time"; every text
  shows the project of each work item.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The evidence and the declared value** (`command-line.md` › Reports): `day_document` (for the
  person), `_project_document`, and `_work_item_document` write `declared` last, from the lines of the timesheet —
  the total of the day for the person, the sums of the lines of a project and of a work item — or None on a measured
  day; `_work_item_document` writes `project`; in `reports/frozen.py`, `_MEASURE_KINDS` gains `declared` (a whole
  number or null) and `_WORK_ITEM_KINDS` gains `project`, so a frozen report of an earlier version still reads;
  `_day_report` labels the column
  of the evidence by the state of the day, adds the column of the declared value on a declared day, and gives the
  table of the work items its column `project`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.23: `reports` — work items keyed by project in `differences`; `changed` shows the version

**Spec:** `command-line.md` › Frozen reports, › JSON documents (the rows `report day` and `frozen show`).
**Covers:** behaviours —; debt Q-04, Q-05; criteria C10; depends on T0.22; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/frozen.py`, `tests/test_reports.py`, `tests/test_frozen_files.py`,
  `tests/test_reports_output.py` (the docstring at `:38-41`, which names the row that the language of the record
  adds), and the expected files whose `changed` loses the row of `parameters.language` or whose `differences` gain
  the `project` of a work item: `tests/fixtures/expected/en/report-day_frozen_day.json`,
  `tests/fixtures/expected/en/report-day_frozen_day.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period.json`,
  `tests/fixtures/expected/it/frozen-show_frozen_period.txt`, `tests/fixtures/expected/it/report-day_frozen_day.json`,
  `tests/fixtures/expected/it/report-day_frozen_day.txt`, `tests/fixtures/expected/it/report-day_frozen_period.json`,
  `tests/fixtures/expected/it/report-day_frozen_period.txt`,
  `tests/fixtures/expected/it/report-timesheet_frozen_period.json`,
  `tests/fixtures/expected/it/report-timesheet_frozen_period.txt`

**Interfaces:**
- Produces: no new public name; a row of `differences` for a work item holds `project` and `work_item`, and a row
  of `changed` can name the member `ledger`.
- Uses: `_figures_of`, `_record_changes`, `differences`, and `_LATER_FIGURES` in place of `_LATER_DAY_FIGURES`
  (`reports/frozen.py`); `report_record` (`reports/record.py`).

- [ ] **Step 1: Write the failing tests** (in `FrozenReportTests` of `tests/test_reports.py`, on frozen documents
  built by hand, as its tests do):
  - two work items of one identifier under two projects: each row of `differences` locates its project;
  - a frozen work item that holds no `project`: it matches the work item of now with the same identifier when one
    project alone holds that identifier in the day, and gives no row when two do;
  - a frozen record whose `ledger` differs from the one of now: `changed` holds the row of `ledger` with its two
    values; an equal version, a different `language`, and a member of the record — a parameter or a part such as
    `first_day_of_week` or a table — that one record alone holds give no row; a rule or a dated fact that one list
    alone holds at a position still gives its row (`{en,it}/report-day_frozen_period.json` keeps the row of
    `identity_rules[1]`);
  - `declared` of a report day (the ruling on the flag of T0.22): two reports of one declared day whose declared
    values differ give one row for the person, the project, and the work item; a day declared after the freeze
    gives the row `declared` with `now` alone, and a day measured after it with `frozen` alone; a frozen day of
    0.1.0 or 0.1.1, which holds `declared` on no holder, gives no row of it; a project that starts after a freeze
    of this version gives its row `declared` with `now` alone; the `declared` of an entry of `report timesheet`
    keeps its row on a day declared after the freeze;
  - in `tests/test_frozen_files.py`, a work item of a frozen `report day` with no `project` is no damage: the shape
    table keeps `("document", "work_items", "work_item")`, and a frozen work item of 0.1.1 still reads.

  The functions of these bullets, in this order:

  ```python
  # tests/test_reports.py
  def test_differences_locate_the_project_of_a_work_item(self) -> None: ...
  def test_a_frozen_work_item_without_project_matches_by_identifier(self) -> None: ...
  def test_changed_shows_the_version_and_leaves_out_the_language(self) -> None: ...
  def test_the_declared_value_of_each_holder_of_a_day_differs(self) -> None: ...
  def test_a_day_declared_after_the_freeze_gives_its_declared_values_with_now_alone(
          self) -> None: ...
  def test_a_day_measured_after_the_freeze_keeps_the_frozen_declared_values(self) -> None: ...
  def test_a_frozen_day_of_an_earlier_version_gives_no_row_of_the_declared_value(
          self) -> None: ...
  def test_a_project_declared_after_the_freeze_gives_its_declared_value_with_now_alone(
          self) -> None: ...
  def test_an_entry_keeps_its_declared_value_on_a_day_declared_after_the_freeze(
          self) -> None: ...
  # tests/test_frozen_files.py
  def test_a_frozen_work_item_without_project_is_read(self) -> None: ...
  ```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Key and version** (`command-line.md` › Frozen reports): `_figures_of` keys a work item by its
  project and its identifier, and a frozen work item without `project` matches by identifier under the condition of
  the page; `_record_changes` compares the version of the ledger and writes its row when the two records differ in
  it, and compares a member only when both records hold it: a member of the record — a parameter or a part such as
  `first_day_of_week` or a table — that one record alone holds gives no row; a rule or a dated fact that one list
  alone holds at a position still gives its row. The `language` of the record gives no row.
  `declared` is one of the figures of the person, of a project, and of a work item, last among them.
  `_LATER_FIGURES` names the figures that this version writes on every holder of their sections and that 0.1.0
  and 0.1.1 do not compute (`with_manual_entries_total` of a day; `declared` of the person, a project, and a work
  item); the frozen day computes such a figure when any holder of the sections of the figure holds its key, never
  the one holder that a row locates. The `declared` of an entry stays compared.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.24: `reports` — shares and the parallel ratio with the decimal separator of the language

**Spec:** `command-line.md` › Output (shares and the parallel ratio).
**Covers:** behaviours —; debt Q-39; criteria C10, P1-9 (kept); depends on T0.22; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/text.py`, `tests/test_reports.py`, `tests/fixtures/text/timesheet-it.txt`
  (its shares take the comma), and every expected text of `tests/fixtures/expected/it/` that shows a share or a
  parallel ratio (Grep), and `tests/test_frozen_files.py` (two Italian rows of `differences`)

**Interfaces:**
- Produces: no new name; `_decimal(value: float | None, language: str) -> str` takes the language of the output.
- Uses: `_DECIMAL_SEPARATOR` (`reports/text.py`), a table keyed by the two language codes; every call of
  `_decimal` in `text.py` passes the language.

- [ ] **Step 1: Write the failing test** (in `TextOutputTests`; `_day_report` and `_record` are the helpers of the
  file):

```python
    def test_shows_use_the_separator_of_the_language(self) -> None:
        english = reports.render(_day_report(_record()), "en")
        italian = reports.render(_day_report(_record()), "it")
        self.assertIn("0.50", english)
        self.assertIn("0,50", italian)
        self.assertNotIn("0.50", italian)
```

  The Italian expected texts that show a share or a parallel ratio take the comma, and
  `tests/fixtures/text/timesheet-it.txt` (`tests/test_reports.py:1007` compares it with the Italian text); the English
  texts and every JSON document stay as they are.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: One separator by language** (`command-line.md` › Output): `_decimal` writes two decimals with a
  decimal point in English and a decimal comma in Italian, as a cost does, and each call passes it the language.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.25: `platform`, `setup`, `cli` — the line of cron where only cron exists; the odd run of backslashes

**Spec:** `ingestion.md` › Frequency (where only cron exists); `command-line.md` › Commands (`schedule`), › JSON
documents (`schedule show`, `setup`), › Exit codes.
**Covers:** behaviours —; debt Q-01; criteria C10; depends on G0b; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`,
  `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `src/ai_effort_ledger/cli/__init__.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_platform.py`, `tests/test_setup.py`, `tests/test_cli.py`, and the
  expected JSON documents that gain the key `cron_line` (`tests/test_reports_output.py` compares them and does not
  change): `tests/fixtures/expected/en/setup_first.json`, `tests/fixtures/expected/en/setup_second.json`,
  `tests/fixtures/expected/en/schedule-show_entry.json`, `tests/fixtures/expected/en/schedule-show_no_entry.json`,
  `tests/fixtures/expected/it/setup_first.json`, `tests/fixtures/expected/it/setup_second.json`,
  `tests/fixtures/expected/it/schedule-show_entry.json`, `tests/fixtures/expected/it/schedule-show_no_entry.json`
- Modify: `GLOSSARY.md` (the entry **Terminal**)

**Interfaces:**
- Produces: `cron_line(executable: Path, store_folder: Path, time: str) -> str` (exported by `platform`), the line
  to add to the table of cron; `carries_percent(word: str) -> bool` — every `%` of the word follows an even number
  of backslashes, zero included; the JSON key `cron_line` in `schedule show` and `setup`, `null` elsewhere, with
  `schedule` `null` where only cron exists; the JSON document of `schedule create` holds no `cron_line`
  (`command-line.md` › JSON documents), and its text shows the line; `SetupResult.cron_line: str | None = None`, the
  last field (D13), which carries the line to `cli`, and whose docstring names the key; `_is_terminal(stream:
  object) -> bool` and `_console_mode(descriptor: int) -> bool` (`cli/__init__.py`), whether the standard input is
  a terminal.
- Uses: `_cron_line`, `scheduler_kind`, `show_entry` (`platform/scheduler.py`); `_scheduled_ingestion`,
  `SetupResult` (`setup.py`); `schedule_show`, `schedule_create`, `schedule_document`, `schedule_text` (`cli`);
  `_running_context` and `Context.ask` (`cli/__init__.py`).

- [ ] **Step 1: Write the failing tests**:

```python
    # tests/test_platform.py
    def test_carries_percent_after_an_even_run_of_backslashes(self) -> None:
        for carried in ("D:/Work/Product", r"D:\Work\100%\bin", r"C:\a\\%b", "/opt/product"):
            self.assertTrue(platform.carries_percent(carried), carried)
        for refused in (r"D:\Work\%bin", r"C:\a\\\%b", r"/opt/\%bin"):
            self.assertFalse(platform.carries_percent(refused), refused)
        line = platform.cron_line(PurePosixPath("/opt/bin/ai-effort-ledger"),
                                  PurePosixPath("/home/person/Store"), "06:05")
        self.assertEqual(line, "5 6 * * * '/opt/bin/ai-effort-ledger' ingest --store"
                               " '/home/person/Store'")
```

  On a fake platform where only cron exists (`system` `Linux` and `shutil.which` patched to give nothing, in
  `cli.setup_actions`): `schedule show --json` holds `cron_line` and `schedule: null`, `schedule create --json` holds
  `schedule: null` and no key `cron_line`, the text of both shows the line, and `create` runs no scheduler program
  (`tests/test_cli.py`); `setup` shows the line in its text and holds `cron_line` (`tests/test_setup.py`).
  `test_setup_json_holds_no_key_for_the_person_configuration_file` (`tests/test_cli.py:2111-2113`) takes `cron_line`; in
  `test_schedule_show_create_remove` the `create --json` assertions (`:2220`, `:2228`) expect
  `None if kind == "cron" else entry(...)`, and `show` on cron expects `cron_line`. An install folder whose path holds a
  `%` after an odd run of backslashes makes `schedule show`, `schedule create`, and `setup` exit 2 with `wrong_value`
  that names the install folder, before anything is written; the store folder keeps its refusal.
  The terminal check (the ruling on the flag of the task): the five tests of `TestNoTerminal` (`tests/test_cli.py`),
  `test_a_terminal_on_windows_is_what_the_console_mode_says`,
  `test_the_running_context_asks_nobody_at_the_null_device_or_a_pipe`,
  `test_the_running_context_holds_a_question_at_a_console_on_windows` (skipped with its reason off Windows and
  where the process has no console), `test_setup_at_the_null_device_asks_nothing_and_writes_no_label`, and
  `test_purge_at_the_null_device_asks_nothing_and_writes_nothing`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Show the line, refuse the odd run** (`ingestion.md` › Frequency): where only cron exists, setup
  and `schedule show` give the line of `_cron_line` as `cron_line`, in the text and in the JSON document, and
  `schedule create` shows it in its text as `schedule show` does, keeps it out of its JSON document, and creates
  nothing (`command-line.md` › Commands, › JSON documents). When
  `carries_percent` refuses the path of the installed command, the three stop with `WrongValue` that names the
  install folder, before the entry; cronie strips the `\%` of an even run, and no form carries the `%` after an odd
  run. A question needs a terminal (`command-line.md` › Form; `GLOSSARY.md` › Terminal, a new entry):
  `_running_context` gives the context a question only when `_is_terminal` says that the standard input is one — on
  Windows a console alone (`_console_mode`), on macOS and Linux what `isatty` says —, never at the null device, a
  pipe, or a file, so `setup` and `purge` ask nothing of a run without a person.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.26: `cli`, `platform`, `setup`, `language` — the entry runs the absolute path of the installed command

**Spec:** `ingestion.md` › Frequency (the entry of the scheduled ingestion); `command-line.md` › Exit codes
(`installed_command_not_found`; its two rows are on `HEAD`), › Setup (step 6); D2.
**Covers:** behaviours —; debt Q-19; criteria C10; depends on T0.25, D2; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/setup_actions.py`,
  `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`,
  `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`,
  `tests/test_setup.py`, `tests/test_language.py`

**Interfaces:**
- Produces: `_installed_executable(which, started) -> Path | None` — None when neither `which` nor the word that
  started the process gives an absolute path; `Context.executable: Path | None`; `SetupContext.executable:
  Path | None` and the new field `SetupContext.program: str`, the last field, with no default (`cli` gives it
  `PROGRAM`, which `setup` cannot import; the two builders, `cli/__init__.py` and `tests/test_setup.py`, pass it by
  keyword): the word of the installed command, the value `program` of `installed_command_not_found`;
  `InstalledProgramNotFound(program: str)` in `platform/scheduler.py` — code `installed_command_not_found`, values
  `{"program": ...}`, exit code 1; the code in `STOP_CODES` and in `WARNING_CODES`, with its two texts.
- Uses: `schedule_create`, `schedule_show`, `_running_context`, `Context.setup_context` (`cli`);
  `_scheduled_ingestion` (`setup.py`).

- [ ] **Step 1: Write the failing tests**. Flip `test_the_bare_word_without_a_path_of_the_start`
  (`tests/test_cli.py:1679`) — the three words give None — and add:

```python
    # tests/test_cli.py
    def test_schedule_create_stops_when_no_absolute_path_exists(self) -> None:
        with support.TemporaryFolder() as home:
            world = support.world(home, support.FIXTURE_MACHINE)
            context = world.context._replace(executable=None)
            code, shown, _ = run_action(world, ["schedule", "create", "--json"], context)
            self.assertEqual((code, json.loads(shown)["error"]["code"]),
                             (1, "installed_command_not_found"))
            self.assertEqual(json.loads(shown)["error"]["values"], {"program": "ai-effort-ledger"})
            # the stub of the scheduler that no test reaches: the scheduler program never runs

    # tests/test_cli.py
    def test_schedule_show_stops_where_only_cron_exists_and_no_absolute_path_exists(
            self) -> None:
        # the cron subcase of `test_schedule_show_create_remove`: the machine folder of Linux,
        # set up, `shutil.which` finding nothing
        with (mock.patch("shutil.which", return_value=None),
              support.TemporaryFolder() as base, contextlib.chdir(base)):
            world = build_world(base)
            world = world._replace(
                machine=Path(platform.machine_folder("Linux", world.environ, world.home)))
            set_up(world, world.store, recorded=str(world.store))
            context = build_context(world)._replace(system="Linux", executable=None)
            code, shown, _ = run_action(world, ["schedule", "show", "--json"], context)
            self.assertEqual((code, json.loads(shown)["error"]["code"]),
                             (1, "installed_command_not_found"))

    # tests/test_setup.py (`RunSetup`) — the same case
    def test_setup_where_only_cron_exists_and_no_absolute_path_exists_warns(self) -> None:
        with support.TemporaryFolder() as base, mock.patch("shutil.which", return_value=None):
            world = build_world(base, system="Linux")
            result = setup.run_setup(
                options_for(world, schedule=True),
                build_context(world, system="Linux")._replace(executable=None))
            self.assertIsNone(result.cron_line)
            self.assertIn("installed_command_not_found",
                          [warning["code"] for warning in result.warnings])
            self.assertIsNotNone(result.ingest)                  # setup goes on with step 7
```

  In `tests/test_setup.py` (`RunSetup`): a context whose `executable` is None makes `setup` complete with the
  warning `installed_command_not_found`, create no entry, and run its first ingestion (step 7); a context with a
  path behaves as today. In `tests/test_language.py`, `WARNING_CODES & STOP_CODES` holds the two codes (`:144`),
  and the hand list of the table of the specification takes the code. `tests/test_setup.py` and `cli/__init__.py`
  build `SetupContext` by keyword; each passes the new last field `program`: `cli` its `PROGRAM`, `build_context`
  of `tests/test_setup.py` the text `"ai-effort-ledger"`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: No absolute path, no entry** (`ingestion.md` › Frequency; `command-line.md` › Exit codes):
  `_installed_executable` gives None for the bare word; `schedule create` stops with `InstalledProgramNotFound`
  right after its check of the development mark, before anything is written and before it runs the scheduler;
  `_scheduled_ingestion` gives the entry that the scheduler holds — None when it holds none — with the warning of
  the same code, creates nothing, and setup goes on with step 7; that check comes before those of the store word
  (`_refuse_store_word`) and of the install folder (`check_install_folder`, which takes a Path). The entry and the
  line of cron are built only from an absolute path. Where only cron exists and no absolute path exists,
  `schedule show` stops with
  `InstalledProgramNotFound` (`installed_command_not_found`), as `schedule create` does — its only output there is
  the line, which needs the path —, and setup warns the same code with `cron_line` `null` and goes on
  (`command-line.md` › Exit codes, › Setup).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.27: tests — report tests en/it of `config add project`, `work-item`, and `category-rule`

**Spec:** `product.md` › Phase 1 (criterion 9); `command-line.md` › Configuration entries, › JSON documents
(`config add`).
**Covers:** behaviours —; debt Q-20; criteria C9, C10, P1-9 (kept); depends on T0.8; marks — (tests and expected files
only).

**Files:**
- Modify: `tests/test_reports_output.py`
- Create: `tests/fixtures/expected/en/config-add_project.txt`, `tests/fixtures/expected/en/config-add_project.json`,
  `tests/fixtures/expected/en/config-add_work_item.txt`, `tests/fixtures/expected/en/config-add_work_item.json`,
  `tests/fixtures/expected/en/config-add_category_rule.txt`,
  `tests/fixtures/expected/en/config-add_category_rule.json`,
  `tests/fixtures/expected/it/config-add_project.txt`, `tests/fixtures/expected/it/config-add_project.json`,
  `tests/fixtures/expected/it/config-add_work_item.txt`, `tests/fixtures/expected/it/config-add_work_item.json`,
  `tests/fixtures/expected/it/config-add_category_rule.txt`,
  `tests/fixtures/expected/it/config-add_category_rule.json`

**Interfaces:**
- Produces: none; three methods of `StoreOutputTests`, beside `test_config_add_of_an_identity_rule`.
- Uses: `_assert_config_add(name, entry, document, *words)` (`tests/test_reports_output.py`).

- [ ] **Step 1: Write the tests** (no production code changes):

```python
    # tests/test_reports_output.py
    def test_config_add_of_a_project(self) -> None:
        self._assert_config_add("config-add_project", "project", {"id": "alpha", "name": "Alpha"},
                                "project", "--id", "alpha", "--name", "Alpha")

    def test_config_add_of_a_work_item(self) -> None:
        self._assert_config_add("config-add_work_item", "work_item",
                                {"project": "alpha", "id": "task", "name": "Example task"},
                                "work-item", "--project", "alpha", "--id", "task",
                                "--name", "Example task")

    def test_config_add_of_a_category_rule(self) -> None:
        self._assert_config_add("config-add_category_rule", "category_rule",
                                {"tool": "mcp__*", "category": "other"},
                                "category-rule", "--tool", "mcp__*", "--category", "other")
```

- [ ] **Step 2: Run and see it fail** (no expected file of these names).
- [ ] **Step 3: Write the twelve expected files by hand**: run each command on the fixture world of the class in each
  language, read its text and its JSON document, and write them as the files of `en/` and `it/` — invented names
  only (`CLAUDE.md` › Privacy); the twins of a language hold the same values.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.28: tests — report tests en/it over the fixture store `retraction`

**Spec:** `product.md` › Phase 1 (criterion 9); `metrics.md` › Declared values (a retracted manual entry counts
nothing); `command-line.md` › Reports.
**Covers:** behaviours —; debt Q-21; criteria C10, P1-9 (kept); depends on T0.24; marks — (tests and expected files
only).

**Files:**
- Modify: `tests/test_reports_output.py`
- Create: `tests/fixtures/expected/en/report-timesheet_retraction.txt`,
  `tests/fixtures/expected/en/report-timesheet_retraction.json`, `tests/fixtures/expected/en/report-day_retraction.txt`,
  `tests/fixtures/expected/en/report-day_retraction.json`, `tests/fixtures/expected/it/report-timesheet_retraction.txt`,
  `tests/fixtures/expected/it/report-timesheet_retraction.json`, `tests/fixtures/expected/it/report-day_retraction.txt`,
  `tests/fixtures/expected/it/report-day_retraction.json`

**Interfaces:**
- Produces: none; two methods of `ReportOutputTests` (the store `retraction` is in `FIXTURE_NAMES` and in
  `FIXTURE_PERIODS` already: one day, `FIXTURE_DAY_ONE`).
- Uses: `_assert_output(name, store, *words)`.

- [ ] **Step 1: Write the tests**:

```python
    # tests/test_reports_output.py
    def test_report_timesheet_of_a_retracted_day(self) -> None:
        day = support.FIXTURE_DAY_ONE.isoformat()
        self._assert_output("report-timesheet_retraction", "retraction",
                            "report", "timesheet", "--from", day, "--to", day)

    def test_report_day_of_a_retracted_day(self) -> None:
        day = support.FIXTURE_DAY_ONE.isoformat()
        self._assert_output("report-day_retraction", "retraction", "report", "day", day)
```

- [ ] **Step 2: Run and see it fail** (no expected file of these names).
- [ ] **Step 3: Write the eight expected files by hand**, as T0.27 does: the day is a measured day whose figures
  hold no part of the retracted manual entry (no time of `beta` from 12:00 to 13:00), and no declared value. The
  store holds no timesheet confirmation, so the case of a retracted confirmation stays with its unit tests.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.29: `setup`, tests — a docstring and two comments follow the pages

**Spec:** `configuration.md` › Writes (the person configuration that setup creates); `claude-code-adapter.md` ›
Records and events (a `user` record that has no `origin`); `ingestion.md` › Adapters (the settle time).
**Covers:** behaviours —; debt Q-33, Q-37, Q-42; criteria C10; depends on G0b; marks — (no code changes).

**Files:**
- Modify: `src/ai_effort_ledger/setup.py`, `tests/test_adapter_claude_code.py`

**Interfaces:**
- Produces: none — comments and docstrings only.
- Uses: nothing new.

- [ ] **Step 1: The docstring of `_person_configuration`** (`setup.py:203-209`) says that the file holds a
  `[[time_zone]]` entry only when the system gives a zone (`configuration.md` › Writes).
- [ ] **Step 2: The comment of `tests/test_adapter_claude_code.py:1564`** says «a `user` record that has no
  `origin`», as the page does.
- [ ] **Step 3: The comment of `test_same_store_at_any_hour`** (`tests/test_adapter_claude_code.py:1920-1921`) says
  that the same native log gives the same store at any hour of ingestion, once the settle time of each of its
  sessions passed.
- [ ] **Step 4: Run the full suite and `python -I tests/style.py`.**
- [ ] **Step 5: Checkpoint.**

### Task T0.30: `platform` — a fully detached start of a command

**Spec:** `architecture.md` › Runtime (a copy of itself), › Modules (the row of `platform`); D4, D6; behaviour A2c-31.
**Covers:** behaviours A2c-31; debt —; criteria C7; depends on D4, D6; marks —.

**Files:**
- Modify: `docs/spec/architecture.md` (the row of `platform` in Modules), `src/ai_effort_ledger/platform/__init__.py`
- Modify: `GLOSSARY.md` (the entry **Detached copy**)
- Create: `src/ai_effort_ledger/platform/detached.py`, `tests/test_platform_detached.py`

**Interfaces:**
- Produces: `start_detached(words: Sequence[str], cwd: Path, environ: Mapping[str, str]) -> int` (exported by
  `platform`) — starts the program of `words` fully detached, with `cwd` as its working folder, `environ` as its whole
  environment, and its three standard streams on `DEVNULL`, and gives the identifier of its process;
  `DetachFailed(Exception)` — code `detach_failed`, values `program` and `error`, exit code 1; in
  `platform/detached.py`, the three Windows flags by their values (`DETACHED_PROCESS = 0x00000008`,
  `CREATE_NEW_PROCESS_GROUP = 0x00000200`, `CREATE_BREAKAWAY = 0x01000000`, the Win32 flag
  `CREATE_BREAKAWAY_FROM_JOB` under a name that holds no word under _Avoid_), because `subprocess` names them on
  Windows only, and the system read by `platform.system()` of the standard library at each start, so that
  the test of the fallback runs on the three systems of the CI.
- Uses: `subprocess.Popen` and `platform.system` of the standard library only.

- [ ] **Step 1: Write the failing tests** (a new file; the copy is an interpreter of the test that writes a file):

```python
    # tests/test_platform_detached.py
    def test_a_detached_copy_runs_without_its_caller(self) -> None:
        with support.TemporaryFolder() as folder:
            marker = folder / "started.txt"
            # the copy writes its process and its session, then renames the file in one
            # atomic step: the test reads no half file and asks nothing of a process that ended
            script = ("import os, pathlib, sys, time; time.sleep(1); "
                      "sid = os.getsid(0) if hasattr(os, 'getsid') else 0; "
                      "pathlib.Path(sys.argv[1] + '.tmp').write_text("
                      "'%d %d' % (os.getpid(), sid)); "
                      "os.replace(sys.argv[1] + '.tmp', sys.argv[1])")
            pid = platform.start_detached([sys.executable, "-I", "-c", script, str(marker)],
                                          folder, dict(os.environ))
            self.assertGreater(pid, 0)
            deadline = time.monotonic() + 30
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(0.1)
            started, session = (int(part) for part in marker.read_text(encoding="utf-8").split())
            if os.name == "posix":       # a new process session: the copy leads its own
                self.assertEqual(started, pid)
                self.assertEqual(session, pid)
            else:                        # the `python.exe` of a virtual environment starts the
                self.assertGreater(started, 0)       # interpreter as a child: another pid

    def test_a_start_the_system_refuses_fails_with_the_error(self) -> None:
        with support.TemporaryFolder() as folder:
            with self.assertRaises(platform.DetachFailed) as failed:
                platform.start_detached(["no-such-program-0000", "ingest"], folder,
                                        dict(os.environ))
            self.assertEqual((failed.exception.code, failed.exception.exit_code),
                             ("detach_failed", 1))
            self.assertEqual(failed.exception.values["program"], "no-such-program-0000")
            self.assertTrue(failed.exception.values["error"])

    def test_a_refused_breakaway_starts_again_without_the_flag(self) -> None:
        """The system given as Windows: the job object refuses the breakaway, and one more
        start runs without that flag (D6)."""
        starts: list[int] = []
        with support.TemporaryFolder() as folder, \
                mock.patch("platform.system", return_value="Windows"), \
                mock.patch.object(detached.subprocess, "Popen", _refusing_popen(starts, False)):
            pid = platform.start_detached(["ledger", "ingest"], folder, dict(os.environ))
        self.assertEqual(pid, 4321)
        self.assertEqual(starts, [detached.DETACHED_PROCESS | detached.CREATE_NEW_PROCESS_GROUP
                                  | detached.CREATE_BREAKAWAY,
                                  detached.DETACHED_PROCESS | detached.CREATE_NEW_PROCESS_GROUP])

    def test_a_second_refusal_is_detach_failed(self) -> None:
        """The start without the breakaway refused too: `DetachFailed`, after two starts."""
        starts: list[int] = []
        with support.TemporaryFolder() as folder, \
                mock.patch("platform.system", return_value="Windows"), \
                mock.patch.object(detached.subprocess, "Popen", _refusing_popen(starts, True)):
            with self.assertRaises(platform.DetachFailed) as failed:
                platform.start_detached(["ledger", "ingest"], folder, dict(os.environ))
        self.assertEqual(len(starts), 2)
        self.assertEqual((failed.exception.code, failed.exception.values["program"]),
                         ("detach_failed", "ledger"))
```

  The fake of the two last tests, at the level of the module (`detached` is
  `ai_effort_ledger.platform.detached`; `mock.patch("platform.system")` patches the module of the standard library):

```python
def _refusing_popen(starts: list[int], refuse_every_start: bool) -> type:
    """A fake `Popen` that records the flags of each start and refuses the start that asks
    for a breakaway, or every start (D6)."""

    class _Popen:
        pid = 4321

        def __init__(self, words: Sequence[str], **options: Any) -> None:
            starts.append(options["creationflags"])
            if refuse_every_start or options["creationflags"] & detached.CREATE_BREAKAWAY:
                raise PermissionError("access denied")

    return _Popen
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Two starts, one by system**: a new process session on macOS and Linux (`start_new_session=True`);
  on Windows `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB`, and the start again
  without the last flag when the job object that holds the caller refuses a breakaway — a `PermissionError` of the
  start with the flag (D6). An `OSError` of the last start raises `DetachFailed` with the first word of the command
  and the text of the error. The row of `platform` in Modules gains "the detached start of a command" (D4).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.31: `cli`, `language` — `ingest --detach`: the checks, the copy, and the two documents

**Spec:** `command-line.md` › Commands (`ingest` with `--detach`), › Exit codes (`detach_failed`,
`installed_command_not_found`), › JSON documents (`ingest`); `ingestion.md` › Frequency; `architecture.md` › Runtime,
› Files of a machine; behaviours A2b-10, A2b-11, A2c-32, A2c-35; D5, D33.
**Covers:** behaviours A2b-10, A2b-11, A2c-32, A2c-35; debt Q-55, Q-16; criteria C7; depends on T0.26, T0.30, D5,
D33; marks — (P2-30: the text of `setup_required`).

**Files:**
- Modify: `docs/spec/architecture.md` (› Runtime: the name of the variable, D5), `docs/spec/command-line.md` (D33:
  the row of `ingest` in › Commands, and the paragraph after the table of stop errors in › Exit codes),
  `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`,
  `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/configuration/values.py` (the docstring of
  `SetupRequired`), `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_language.py`,
  `tests/test_reports_output.py`, `tests/fixtures/expected/en/help_ingest.txt` and
  `tests/fixtures/expected/it/help_ingest.txt` (the line of `--detach`)
- Modify: `GLOSSARY.md` (the entries **Detached copy** and **GUI launcher**),
  `src/ai_effort_ledger/platform/detached.py` and `src/ai_effort_ledger/platform/scheduler.py` (their docstrings),
  `tests/test_platform_detached.py` (the program that it starts)
- Create: `tests/fixtures/expected/en/ingest-detach_started.txt`,
  `tests/fixtures/expected/en/ingest-detach_started.json`, `tests/fixtures/expected/it/ingest-detach_started.txt`,
  `tests/fixtures/expected/it/ingest-detach_started.json`

**Interfaces:**
- Produces: the option `--detach` of `ingest` (help key `help_option_detach`); `DETACHED_VARIABLE =
  "AI_EFFORT_LEDGER_DETACHED"` and `LAST_DETACHED_FILE = "last_detached.json"` in `cli/store_actions.py`; the JSON
  key `detached` of `ingest`; the label `detached` of its text; the code `detach_failed` in `STOP_CODES`, with its
  two texts; the two texts of `setup_required` (`_TEXTS["setup_required"]`), which name the two configurations.
- Uses: `platform.start_detached`, `platform.DetachFailed` (T0.30); `InstalledProgramNotFound`,
  `Context.executable` (T0.26); `require_setup`, `before_write`, `inside_folder`, `machine_data_folder`,
  `json_document` (`cli`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cli.py`, with `start_detached` replaced by a fake that
  records the words, the working folder, and the environment it receives):
  - `ingest --detach --json` exits 0; its document holds `detached: true` and no `sources`; the copy runs
    `[<the program>, "ingest", "--store", <the store folder resolved>]`, without `--detach` — the program is, on
    Windows, `gui_launcher(<the command>)`, the GUI launcher beside the command when that file exists, else the
    command (the rule of ADR 0031), and the command on macOS and Linux —, in the machine-local data folder, never
    the working folder of the hook, with the environment of the command and `AI_EFFORT_LEDGER_DETACHED=1` (the
    fake receives `{**context.environ, DETACHED_VARIABLE: "1"}`); its text says that the ingestion runs in the
    background;
  - `last_detached.json`, in the folder of the store of the machine-local data folder: the command writes its
    document, the copy its own in place of it, and each run replaces the last (A2c-32); absent before the first;
  - no setup: `setup_required`, exit 1, with the new text of the code as its message (Step 3), and no copy starts;
    a development version without its variable: `development_version`, exit 1, no copy starts (A2b-10);
  - a start that the operating system refuses: `detach_failed`, exit 1, `program` and `error` in the envelope;
  - no absolute path of the installed command (`Context.executable` None, T0.26): `installed_command_not_found`,
    exit 1, `program` the word of the command that the ledger has, and no copy starts — the stop of `schedule create`
    for the same condition (D2, D33);
  - a run without `--detach` and with the variable in its environment — the copy — writes its JSON document to
    the file and prints nothing;
  - the report tests en/it of `ingest --detach`, text and JSON (the pair `ingest-detach_started`); and, on a fixture
    store, a copy that signals when it ends: the command has returned before that (A2c-35).

  The functions of these bullets, in `tests/test_cli.py` and in this order; the report tests are the pair
  `ingest-detach_started` of `tests/test_reports_output.py`:

  ```python
  def test_ingest_detach_starts_the_copy_and_returns(self) -> None: ...
  def test_ingest_detach_starts_the_gui_launcher_on_windows_beside_the_executable(
          self) -> None: ...
  def test_ingest_detach_starts_the_executable_on_windows_with_no_gui_launcher(self) -> None: ...
  def test_ingest_detach_starts_the_executable_on_macos_and_linux(self) -> None: ...
  def test_ingest_detach_gives_the_copy_the_store_folder_resolved(self) -> None: ...
  def test_ingest_detach_writes_last_detached_for_the_run_and_its_copy(self) -> None: ...
  def test_ingest_detach_needs_setup_and_a_release_version(self) -> None: ...
  def test_ingest_detach_refused_start_is_detach_failed(self) -> None: ...
  def test_ingest_detach_without_absolute_path_stops_and_starts_no_copy(self) -> None: ...
  def test_ingest_detach_copy_writes_its_document_to_the_file(self) -> None: ...
  def test_ingest_detach_returns_before_the_copy_ends(self) -> None: ...
  ```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Guard, start, write, return**: `ingest --detach` runs the guards of every command that writes
  before it starts the copy (`command-line.md` › Commands); with no absolute path of the installed command it stops
  with `InstalledProgramNotFound` (`program` the word of the command) and starts nothing (D33); else it starts the
  same installed command without `--detach` through `platform.start_detached` — on Windows through `gui_launcher`,
  so the copy opens no console window (`GLOSSARY.md` › Detached copy, › GUI launcher) —, with `--store` the store
  folder resolved, the machine-local data folder as working folder and `{**context.environ, DETACHED_VARIABLE:
  "1"}` as its environment — the environment of the
  command with `AI_EFFORT_LEDGER_DETACHED=1` (D5: the name enters `architecture.md` › Runtime) — writes its
  document to `last_detached.json`, and returns at once; the copy finds the variable, writes its own document to
  the same file in place of the last, and prints nothing (`ingestion.md` › Frequency). The docstring of
  `_run_program` names the programs by the words of the page: the schedulers, `ioreg` on macOS, and the copy of
  `ingest --detach` (PLAN-35). The page takes D33 in two sentences of `command-line.md`: the row of `ingest` adds
  that, with `--detach`, a machine where the ledger finds no absolute path of the installed command stops with
  `installed_command_not_found` and no copy starts; the paragraph after the table of stop errors names
  `installed_command_not_found` as the stop form in `schedule create`, in `schedule show` where only cron exists, and in
  `ingest --detach`. The two texts of `setup_required` name the two configurations, because `require_setup` raises it
  (`command-line.md` › Setup; P2-30: the second of its two code fixes); the docstring of `SetupRequired`
  (`configuration/values.py`) names both configurations too. In English: «The machine configuration is
  missing, or the store folder holds no person configuration; run setup first.». In Italian: «Manca la
  configurazione della macchina oppure la cartella dell'archivio non contiene la configurazione personale;
  eseguire prima setup.». The six assertions of the old text in `tests/test_cli.py` take the new text: two in
  `test_json_stop_writes_error_envelope`, one in `test_text_stop_writes_one_error_line`, one in
  `test_italian_messages`, and two in `test_action_before_setup_exits_1_and_asks_for_setup`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T0.32: tests of `ingestion` — the copy under the lock, no event of the hook, the settle time

**Spec:** `ingestion.md` › Store (the lock), › Frequency (the hook and the settle time); `product.md` › Phase 2
(criterion 7); behaviour A2c-33.
**Covers:** behaviours A2c-33; debt —; criteria C7; depends on T0.31, T0.15; marks — (tests; a failure is fixed where it
shows, in the module that the test names).

**Files:**
- Create: `tests/test_ingestion_detach.py`

**Interfaces:**
- Produces: none; the copy of the tests is a real process: the interpreter of the test that runs
  `ai_effort_ledger.cli.main(["ingest", "--store", <store>])`. Its own helpers, in the new file:
  `_write_prompt_session(logs, cwd) -> Path`, and `_start_copy(world) -> subprocess.Popen`, which starts that copy
  with the environment `dict(os.environ)` updated with `support.world_environ(home)`, `HOME` and `USERPROFILE` set
  to the home of the world, and `AI_EFFORT_LEDGER_DETACHED=1` — a merge, so that `PATH` and `SYSTEMROOT` stay, and
  the copy reads the machine-local data folder and the home of the world on the three systems.
- Uses: `StoreLock`, `LOCK_FILE`, `INDEX_FILE`, `inside_folder` (`platform`, `ingestion/run.py`, `cli`);
  `stored_events`, `world`, `world_environ`, `write_session`, `session_file`, `prompt_record`, `settle` (`support`).
  Each world of the task is built with `installation=None`: the real installation identifier of the copy then
  renews no machine identifier.

- [ ] **Step 1: Write the tests**:

```python
# the file of the task
def _write_prompt_session(logs: Path, cwd: Path) -> Path:
    """Write one session that holds one prompt of the person, invented text, into the folder of
    native logs, and give the path of its file."""
    record = support.prompt_record("Invented text of the person.", "2026-11-20T09:15:00.000Z",
                                   "3f1c0000-0000-4000-8000-0000000000b1")
    support.write_session(logs, "session-one", [record], {}, cwd)
    return support.session_file(logs, "session-one")


def _start_copy(world: support.World) -> subprocess.Popen:
    """Start the copy of `ingest --detach` as a real process of the world: the environment
    of the test merged with that of the world, the home of the world, and the variable of
    the copy."""
    environ = {**os.environ, **support.world_environ(world.home), "HOME": str(world.home),
               "USERPROFILE": str(world.home), "AI_EFFORT_LEDGER_DETACHED": "1"}
    script = ("import sys; from ai_effort_ledger.cli import main; "
              "sys.exit(main(['ingest', '--store', sys.argv[1]]))")
    return subprocess.Popen([sys.executable, "-I", "-c", script, str(world.store)],
                            env=environ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


    def test_the_copy_waits_for_the_lock_of_a_scheduled_ingestion(self) -> None:
        with support.TemporaryFolder() as home:
            world = support.world(home, support.FIXTURE_MACHINE, installation=None)
            path = _write_prompt_session(world.logs[0], home / "work")
            support.settle([path])
            target = inside_folder(world.context, world.store)           # `cli.inside_folder`
            target.mkdir(parents=True, exist_ok=True)     # a fresh world has no such folder
            with StoreLock(target / LOCK_FILE):
                # Popen of the interpreter with the variable set
                copy = _start_copy(world)
                time.sleep(2)
                self.assertIsNone(copy.poll())            # the copy waits: the lock is taken
                self.assertFalse((target / "last_detached.json").exists())
            # the lock is free: the copy ingests and ends
            self.assertEqual(copy.wait(timeout=120), 0)
            self.assertIn("sources",
                          json.loads((target / "last_detached.json").read_text(encoding="utf-8")))
            # the one prompt, once: the hook writes no event of its own
            self.assertEqual(len(support.stored_events(world.store)), 1)
```

  The two other cases of A2c-33, each on a world of `support.world` with one fresh session: the events of the store
  after the copy are exactly those of a plain `ingest` of the same logs on a second world, compared without the
  fields `machine` and `event_uid` (the two worlds are two machines) — the hook writes no event of its own; the
  copy that runs before the settle time holds the last events back, and a later `ingest`, after the settle time,
  enters them (the scheduled ingestion stays for them).
- [ ] **Step 2: Run and see them pass**, or fail on a defect of `ingest --detach`, of the lock, or of the held-back
  sessions.
- [ ] **Step 3: Fix what fails** in the module the test names; no new behaviour.
- [ ] **Step 4: Run the full suite and `python -I tests/style.py`.**
- [ ] **Step 5: Checkpoint.**

### Task T0.33: the files of the repository — the plugin and its marketplace entry

**Spec:** `architecture.md` › Project structure, › Release (step 6); `ingestion.md` › Frequency (the hook), › To be
confirmed (the entry); `GLOSSARY.md` › Plugin, › Plugin option; `docs/research/claude-code-plugin-2026-11.md` › 1,
› 2, › 3; D7; behaviours A2c-29, A2c-30.
**Covers:** behaviours A2c-29, A2c-30; debt —; criteria C7; depends on T0.31, D7; marks — (two commits, by D7).

**Files:**
- Create: `plugin/.claude-plugin/plugin.json`, `plugin/hooks/hooks.json`, `.claude-plugin/marketplace.json`,
  `tests/test_plugin.py`

**Interfaces:**
- Produces: the manifest of the plugin — `name` `ai-effort-ledger`, `version` equal to the version of
  `pyproject.toml`, `description`, and `userConfig.ledger_command` (`type` `string`, `default` `ai-effort-ledger`,
  a `title`, a `description`); `plugin/hooks/hooks.json` with one `SessionEnd` hook in exec form; the marketplace
  `.claude-plugin/marketplace.json` — `name` `ai-effort-ledger`, `owner` (an object with `name` alone), `plugins` —
  with one entry, `name` and `source`, whose `source` is an object with `source` `git-subdir`, `url` (the HTTPS
  address of the repository), `path` `plugin`, `ref`, and `sha`, pinned to the branch and to the commit that holds
  `plugin/`.
- Uses: `events.version_key` in the test alone; the plugin itself holds no Python.

- [ ] **Step 1: Write the failing test** (`tests/test_plugin.py`; the files are read as JSON). The test reads its
  expectation and pins no literal branch name, so it holds at every step of the release (`architecture.md` ›
  Release, steps 3–6): `ref` is the branch of the execution, or the tag `v<version>` of a release whose version is
  not above the version of `pyproject.toml` (`events.version_key`: a development version of the same number comes
  before the release); `sha` is a full hash; the `version` of the manifest equals the version of `pyproject.toml`.

```python
class TestPluginFiles(unittest.TestCase):
    """The plugin of the ledger and its marketplace entry, as the pages give them
    (ingestion.md › Frequency; architecture.md › Project structure)."""

    def test_the_hook_runs_ingest_detach_in_exec_form(self) -> None:
        root = Path(__file__).resolve().parents[1]
        plugin = root / "plugin"
        manifest_path = plugin / ".claude-plugin" / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        hooks = json.loads((plugin / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(list(hooks), ["SessionEnd"])
        self.assertEqual(hooks["SessionEnd"][0]["hooks"], [{
            "type": "command", "command": "${user_config.ledger_command}",
            "args": ["ingest", "--detach"], "async": True}])
        self.assertEqual(manifest["userConfig"]["ledger_command"]["default"], "ai-effort-ledger")
        self.assertEqual(manifest["version"], _package_version(root))   # read from pyproject.toml

    def test_the_marketplace_pins_the_plugin_to_a_commit(self) -> None:
        root = Path(__file__).resolve().parents[1]
        path = root / ".claude-plugin" / "marketplace.json"
        market = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([entry["name"] for entry in market["plugins"]], ["ai-effort-ledger"])
        entry = market["plugins"][0]
        self.assertEqual(sorted(entry), ["name", "source"])
        source = entry["source"]
        self.assertEqual((source["source"], source["path"]), ("git-subdir", "plugin"))
        self.assertEqual(sorted(source), ["path", "ref", "sha", "source", "url"])
        self.assertEqual((market["name"], sorted(market)),
                         ("ai-effort-ledger", ["name", "owner", "plugins"]))
        self.assertEqual(sorted(market["owner"]), ["name"])
        self.assertTrue(source["url"].startswith("https://github.com/"),
                        "a person without a key on the host installs")
        self.assertRegex(source["sha"], r"^[0-9a-f]{40}$")
        # `ref` is the branch of the execution, or the tag of a release whose version is not
        # above the package: no literal name (architecture.md › Release, steps 3-6)
        tag = re.fullmatch(r"v([0-9]+(?:\.[0-9]+)*)", source["ref"])
        if tag is None:
            self.assertRegex(source["ref"], r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")     # a branch
        else:   # `0.1.2.dev0` comes before `v0.1.2`; `0.1.3.dev0` after it
            self.assertLessEqual(events.version_key(tag.group(1)),
                                 events.version_key(_package_version(root)))


def _package_version(root: Path) -> str:
    """The version of `pyproject.toml`, as `tests/test_package.py` reads it."""
    with open(root / "pyproject.toml", "rb") as stream:
        return tomllib.load(stream)["project"]["version"]
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the plugin and commit it alone** (commit A: the manifest and the hook; nothing else):

```json
{"hooks": {"SessionEnd": [{"hooks": [{"type": "command",
                                      "command": "${user_config.ledger_command}",
                                      "args": ["ingest", "--detach"], "async": true}]}]}}
```

  The manifest holds `name`, `version` (the version of `pyproject.toml`), `description`, and `userConfig` as the
  Interfaces give (`claude-code-plugin-2026-11.md` › 1: the manifest at `plugin/.claude-plugin/plugin.json`, the
  hook at `plugin/hooks/hooks.json`; › 3: exec form through `args`).
- [ ] **Step 4: Write the marketplace entry, with the pin**: `.claude-plugin/marketplace.json` holds three keys and
  no other: `name` `ai-effort-ledger` (so a person installs `ai-effort-ledger@ai-effort-ledger`), `owner` (an object
  with `name` alone: the account that owns the repository on GitHub, read from the remote; no personal name, no
  e-mail), and `plugins`, the one entry, with `name` and `source`. Its `source` is an object with five keys and no
  other: `source` `git-subdir` (an object with no key `source` matches no type: `plugins.i.source: Invalid
  input`), `url` the HTTPS address of the repository, never `git@`, `path` `plugin` (no `./`),
  `ref` `feat-phase-2-implementation`, `sha` the full hash of commit A (`git rev-parse HEAD` after step 3) — D7.
  No `claude` command runs in this task: `claude plugin validate` in the world of T0.34 is the proof by the program
  that reads the file.
  **Run and see the test pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint** (the commit of the task). A later change to `plugin/` before T6.2 moves the `sha`; from
  T6.2, T6.4 moves `ref` and `sha` (the release step 6, to the tag).

### Task T0.34: the test install of the plugin — gate G2

**Spec:** `ingestion.md` › To be confirmed (the first item: the `git-subdir` entry, the substitution of
`ledger_command`, the async `SessionEnd` hook, the copy under a job object on Windows), › Frequency;
`GLOSSARY.md` › Test install; `architecture.md` › Release (step 3, the procedure of a temporary store);
`docs/research/claude-code-plugin-2026-11.md` › 2, › 8; D7, D8; behaviour A2c-34; `ingestion.md` › Store (a Linux
environment), `product.md` › Phase 2 (criterion 7: the copy of `ingest --detach` in a Linux environment) and
`docs/research/wsl-store-folder-2026-12.md` › What was not verified (O-2).
**Covers:** behaviours A2c-34; debt Q-54; criteria C7; depends on T0.33, T0.32, T0.0b, D7, D8; marks [gate] (two
commits: the note before G2, the pages after it) — G2: the owner pushes the branch, then gives the result of the test
install, and rules the two edits of the specification that the note proposes with `[flag]`; on a failure, the owner
rules what becomes of the plugin and of C7 before T5.1, T6.2, and T6.4.
G4 after this task: the owner says whether the branch is pushed, and the six jobs of the workflow pass before T1.1. O-2:
Step 3 also checks that the copy of `ingest --detach` outlives, in a Linux environment, the session that started it.

**Files:**
- Create: `docs/research/plugin-test-install-<YYYY-MM>.md` (dated; facts and ratios only, no personal value; it
  proposes the two edits of the specification that would close the open point, each marked `[flag]`)
- Modify: only if the test install says so, the entry of T0.33 (`.claude-plugin/marketplace.json`)
- Modify: `docs/spec/ingestion.md`, `docs/spec/architecture.md` (› Project structure, › Release steps 3 and 5) —
  only Step 6 edits them, as the owner rules at G2 (`CLAUDE.md` › Documents)

- [ ] **Step 1: Gate G2 — the push.** The owner pushes `feat-phase-2-implementation` (D7): the entry of T0.33 names the
  branch and the commit of the plugin, and Claude Code fetches them from GitHub. No subagent runs a git command of
  the network. The task waits here until the owner says the push is done.

Two runners, as `## Execution` says of a check on the computer of the owner. The implementer prepares Step 2 and the
file of commands, runs `claude plugin validate` (a local command), reads what Step 3 names, writes the note and puts
back (Step 4). The owner runs at gate G2, each from the file of commands and as it is written, what a subagent cannot
run: the two `claude plugin` commands (they fetch from GitHub), the install of Claude Code in the distribution, and
the three test sessions (on the host, one with the default of `ledger_command` and one with the given value; one in
the environment); the owner gives each yes or no of the list.

- [ ] **Step 2: Prepare a world that touches nothing of the person** (D8): a temporary home on the host — the shell
  of every command of the test install and the shell that starts Claude Code carry `USERPROFILE`, `LOCALAPPDATA`,
  and `APPDATA` set to new folders under one temporary folder, as T0.0b Step 3 does; each command of the owner on
  the host carries that world itself, through one launcher (`powershell.exe -NoProfile -ExecutionPolicy Bypass
  -File <the launcher> <the command>`), which proves the world before each command that writes and runs nothing
  when a variable is wrong, never an `echo` —; a temporary configuration
  folder of Claude Code (`CLAUDE_CONFIG_DIR` set to a new empty folder `<temp>`); the command of the working tree
  installed in editable mode; a temporary store made by
  `setup --store <temporary folder> --schedule no --native-logs claude-code=<temp>/projects`, which writes its
  machine configuration into the machine-local folder of that home, so no file of the person changes, and records
  one folder of native logs, that of the test session, whether or not it exists yet; Claude Code started with
  `AI_EFFORT_LEDGER_DEVELOPMENT=1`, because the hook runs a version with the development mark. The scheduled
  ingestion of the person reads its own machine configuration: it writes nothing into the temporary store and reads
  no test session.
- [ ] **Step 3: Install from GitHub; three sessions**: Claude Code starts from a shell whose `PATH` puts the folder
  of the scripts of the `.venv` first, and `ai-effort-ledger version` in that shell shows `0.1.2.dev0` before the
  session, so the run with no `--config` finds the command of the working tree and no other install. UNVERIFIED, and no
  note holds it, until this step runs it: that Claude Code starts on the host in a shell whose `USERPROFILE` is the
  temporary folder of Step 2. When Claude Code does not start there (its launcher, or a file it needs, lives under the
  real home folder of Windows), the shell of the sessions keeps the real `USERPROFILE` and the temporary `LOCALAPPDATA`
  and `APPDATA`: the machine-local folder of the ledger is under `LOCALAPPDATA` (`platform/folders.py`: `machine_folder`
  takes it), so D8 holds either way and no file of the person changes; the note (Step 4) records what held. Run
  `claude plugin validate` on the manifest (`plugin/.claude-plugin/plugin.json`, whose `version` is `0.1.2.dev0`) and
  record whether it accepts it, yes or no; a failure goes to the owner at G2. Before the two `claude plugin` commands
  and after the sessions, the implementer counts the files, by folder, of the real configuration folder of Claude Code
  of the person. The count is a proof by name: a file or folder is of the test install when its path names the
  temporary folder, the marketplace, the plugin, or the identifier of a test session; only those go in the note by
  their kind and are removed at the put-back; every other difference belongs to the sessions of the person that run
  in the meantime and stays. By the page `Explore the .claude directory` of the handbook of Claude Code (read
  2026-12-16), `CLAUDE_CONFIG_DIR` moves the personal settings, the session history, the plugins, and
  `.claude.json`; `child-logs/` stays under `~/.claude`, which on Windows is `%USERPROFILE%\.claude`; the page says
  nothing of `projects/`: the run reads where the transcript of each test session went. Then
  `claude plugin marketplace add <owner>/<repository>#feat-phase-2-implementation`, then
  `claude plugin install ai-effort-ledger@ai-effort-ledger` — once with no `--config`, then, after
  `claude plugin uninstall`, once with `--config ledger_command=<the absolute path of the command>`; after each
  install, run one short interactive session with invented text, and end it. Record, as yes or no — or "not
  exercised", with its reason, for a clause that the run cannot decide, which the owner rules at G2 —: the
  `git-subdir` source installed the commit of `sha`; Claude Code substituted the
  default and the given value of `ledger_command` into `command`; the async `SessionEnd` hook ran at the end of the
  session; `last_detached.json` holds `detached: true`, then the document of the copy with new events; on Windows, the
  copy outlived Claude Code under its job object (D6). Then, in a Linux environment whose host is this machine (O-2;
  `product.md` › Phase 2, criterion 7): one WSL distribution with Python 3.11 or later; the temporary home, the wheels,
  and the `setup` of T0.0b Step 3 with the wheel of this commit, whose `--store` names the temporary store of Step 2 as
  the environment sees it, through the mount of the drive of the host (one store folder, two machines); and Claude Code,
  which the owner installs at the version of the host through the `env` form of T0.0b Step 3 (a command of the file).
  Each command into the distribution has that form, where `<wsl-home>` is the temporary home of the distribution under
  `/tmp`, with two variables more: `CLAUDE_CONFIG_DIR=<wsl-home>/claude`, and a `PATH` in full — the folder of the
  scripts of the virtual environment of `<wsl-home>` first, the folder of the launcher of Claude Code, then the folders
  of the system; no `$PATH` is expanded, because the form runs as it is written in a PowerShell window, with no state
  of a window; from Git Bash it does not, since the paths are rewritten before `wsl.exe` reads them. UNVERIFIED, and
  no note holds it: what the install of Claude Code writes under `<wsl-home>`. This step is the run that verifies it:
  the implementer lists the home of the distribution before the owner runs the file and after it, the note (Step 4)
  records where the files of the install went, and the put-back deletes what the two listings show.

  In the distribution, the test install as on the host: `<wsl-home>/claude` is the temporary `CLAUDE_CONFIG_DIR`, whose
  `projects` folder the `--native-logs` of that `setup` names (as Step 2 does on the host); the plugin installed by
  the two `claude plugin` commands of this step (`marketplace add`, then `install` with
  `--config ledger_command=<the absolute path of the command>`, the command of the virtual environment of the
  distribution); one short interactive session of Claude Code with invented text, then its end. Record, as yes or
  no: after that session ended, the `last_detached.json` of the machine-local data folder of the environment holds
  `detached: true`, then the document of the copy with the new events, so the copy of `ingest --detach` outlived
  the session of Claude Code that started it. A session is one in the sense of `GLOSSARY.md` › Session: a command
  of the host that returns is no session. The environment is put back as T0.0b Step 5 says.
- [ ] **Step 4: Put the machine back**: delete the temporary homes (that of the host; `<wsl-home>` as T0.0b Step 5 says,
  with the install of Claude Code that the two listings of Step 3 show), the temporary store and the temporary
  configuration folder; no `setup` of the person runs. Then write the dated note — the version of Claude Code, where the
  files of its install in the distribution went (the two listings of Step 3), each yes or no of step 3, the source form
  that held, the count of the events of each test session (the host with the default, the host with the given value,
  the environment) by the machine that recorded it,
  and the yes or no of the eight clauses of T0.0b Step 4 at the commit of the branch where they were checked, with the
  version of WSL and of the distribution (the report of T0.0b names them: the note is the tracked record of that check
  before the release) — with no path of the machine, and PROPOSE in it, each marked `[flag]`, the two edits that would
  close the open point: the item of `ingestion.md` › To be confirmed leaves and the body says what the test install
  showed; the row of `.claude-plugin/marketplace.json` in `architecture.md` › Project structure loses "to confirm with
  the test install" and gains the dated note as its source — one change: the pin at its two states is in the row
  already, and the proposal quotes the words of the page, never a name of a decision of the plan. Only Step 6 edits
  the pages
  of the specification, as the owner rules at G2. Gate G2 puts the two edits to the owner, who rules what becomes of the
  plugin and of the open point. A step that failed is NOT fixed here: it goes to the owner at G2 (the fallbacks the page
  names: a relative-path entry with `version` changed only at a release; `ledger_command` required).
- [ ] **Step 5: Checkpoint** (the note).
- [ ] **Step 6: After G2, the pages as the owner ruled**: delete the open item of the plugin from `ingestion.md` ›
  To be confirmed and write in the body of `ingestion.md` what the ruling keeps; edit the row of
  `.claude-plugin/marketplace.json` in `architecture.md` › Project structure as ruled, with no clause on the pin,
  which the row holds at its two states (`CLAUDE.md` › Documents: the ruling becomes a sentence in the body), and
  write in `architecture.md` › Release steps 3 and 5 the `version` of
  `plugin/.claude-plugin/plugin.json` beside that of `pyproject.toml`, as the owner rules at G2 on the `git-subdir`
  source (the version of the manifest is part of the open item of `ingestion.md` › To be confirmed); and, when the
  owner rules a fallback of the page at G2, the entry of `.claude-plugin/marketplace.json` as ruled, in the same
  commit. No other step of the task edits a page of the specification. Then the checkpoint (the two pages), then gate
  G4: the owner says whether to push the branch, and the six jobs of the workflow pass before T1.1. The two commands
  that setup step 6 shows are on `HEAD` already (`command-line.md` › Setup); setup shows them from T5.1.

### Task T0.35: the evidence of the native logs of December 2026 — the survey, the prototype, the core on one copy

**Spec:** `claude-code-adapter.md` › To be confirmed (the items that wait for a real sample of a native log), › Native
logs, › Session fields, › Records and events, › Forks; `event-schema.md` › To be confirmed (the fork), › Keys and
invariants (the rule of forked sessions); `ingestion.md` › Adapters (a record type or a structure that the adapter does
not know produces a warning and no event), › To be confirmed; `metrics.md` › Human time, › Agent time, › Uncertainty, ›
To be confirmed; `product.md` › Phase 2 › End of the phase (an open point that waits for evidence closes when the
evidence exists); `docs/research/native-log-survey-2026-11.md`, `docs/research/validation-2026-11.md`, and
`docs/research/fork-2026-11.md` (the notes of Phase 0, the models of the two notes); `CLAUDE.md` › Documents, ›
Privacy, › Prototype; the rulings by delegation R1 and R5 of 2026-12-17 (issue #4: no diary protocol; no new
mechanism for the format of the native logs).
**Covers:** behaviours —; debt —; criteria —; depends on T0.2, T0.12, T0.15, T0.24 (the adapter, the ingestion, and
the reports of a day that the steps run, as the tasks of M0 give them on the commit of the run); marks [master] (the
master of the execution with a helper subagent, never a writer in a wave: the copy holds the text of prompts, and the
core and the prototype run on it in a temporary world; nothing after T0.24 is needed, so the task runs as soon as the
copy is ready).

**Files:**
- Modify: `prototype/survey.py`, `prototype/validate.py`
- Create: `docs/research/native-log-survey-2026-12.md`, `docs/research/validation-2026-12.md` (dated; ratios and the
  three totals of the sample, as the note of November does; no value of a free-text field, no personal path, no name
  of a project of the person, no text of a prompt)

Two runners, as `## Execution` says of a task marked `[master]`: the helper subagent extends `prototype/survey.py`
(Step 2), and `prototype/validate.py` where Step 6 needs a figure that the script does not give yet, and runs the
commands of Steps 1 to 4 and of Step 7 — the inventory, the survey and the validation on the copy, the core in its
temporary world, and the put-back; the master reads their outputs and writes the two notes of Steps 5 and 6. The
owner runs nothing.

- [ ] **Step 1: The copy, read and never changed.** The copy of the native logs of 2026-12-17 under `%TEMP%`
  (`aiel-snapshot-2026-12\`: `cc\` and `desktop\<n>\`, the layout of `prototype/survey.py --snapshot DIR`): the task
  opens its files to read them alone; no file of it and no text of it enters the repository, a tracked file, or a
  report. The inventory by counts — the files by root, their size by root, the range of the dates of their
  records, the versions of Claude Code and the entry points (the first record of each file that shows one) — is
  `native-log-inventory.md` in the folder of the reports of the workspace of the engine (`X/reports/`: `X` is the
  folder `exec/` of that workspace, outside the repository), never tracked.
- [ ] **Step 2: Extend `prototype/survey.py`.** The script keeps its rule: it writes counts, key names, and the JSON
  types of values; of the values of a record it writes the types, the versions, the entry points, the origin kinds,
  the decision kinds, and the names of the tools of delegation, and from now on the value names of `promptSource` and
  `turnOrigin`; a key that is not an identifier is written `<key>`, and no value of a free-text field is written. It
  gains: the record types by version, counted by the top-level key `type` after a JSON parse of each line, never by the
  first `"type":"…"` of a line — a record of the newer versions writes `message` before `type`, so the first is a
  nested one; for a `user` record without `tool_result` and without `isMeta`, the pair of the values of `promptSource`
  and `turnOrigin` beside `origin.kind`, by value names, with the class of its text (plain; a known tag; another tag,
  by its name; the interruption prefix), the text being read for that test alone; the field names of each record type
  that neither the table of Records and events nor the list of the types that produce no event names
  (`api-request-route`, `continued-in`, `fork-context-ref`, and `progress`, which the page names from the survey of
  November), with the JSON type of each value; the field names of the attachments, the `attachment` records by their
  type (`remote_session_change`, `queued_command`, `session_context` on the sample of today); the fields that the
  adapter reads (`claude-code-adapter.md` › Session fields: `sessionId`, `version`, `cwd`, `gitBranch`, `entrypoint`,
  `agentId`): the presence of each as a share of the records that give events; the forks: the native identifiers
  (`uuid`, `message.id`, the `id` of a `tool_use` block) that the files of two sessions hold — the pairs of sessions by
  count of shared identifiers and, for each pair, which session holds records of its own inside the time range of the
  shared ones (`GLOSSARY.md` › Original), by counts. The tests of the prototype pass
  (`python -I -m unittest discover -s prototype/tests`).
- [ ] **Step 3: The survey and the validation on the copy.** `python -I prototype/survey.py --snapshot <the copy>` and
  `python -I prototype/validate.py --snapshot <the copy>`: their output stays under `prototype/out/` (git-ignored),
  `survey-<date>.md` and `validation-<date>.md`, which hold absolute values. The notes of Steps 5 and 6 take ratios and
  the three totals of the sample alone: the files, the records, and the lines that are not valid JSON.
- [ ] **Step 4: The core on the same copy.** A temporary world that touches nothing of the person, as T0.34 Step 2
  builds it (D8): a temporary home (`USERPROFILE`, `LOCALAPPDATA`, and `APPDATA` set to new folders under one
  temporary folder), the command of the working tree installed in editable mode, `AI_EFFORT_LEDGER_DEVELOPMENT=1`, and
  a temporary store made by `setup --json --store <temporary folder> --schedule no` with one `--native-logs
  claude-code=<root>` by root of the copy: each root is the content of a folder of native logs, which the adapter reads
  under `claude-code` as it stands, whereas under `claude-desktop` it searches `.claude/projects` below the recorded
  folder, which the copy does not hold (`claude-code-adapter.md` › Native logs); the events of the roots of the
  desktop then carry `tool` `claude-code`, which no figure of the comparison reads. `setup` runs the first ingestion
  itself: its step 7 is "First ingestion: run `ingest`", and the document of `setup --json` holds it under the key
  `ingest`, "(as in `ingest`)" (`command-line.md` › Setup, › JSON documents): the `sources` of its `ingest` give
  the new events of each root, and its `warnings` the warnings (every document holds `warnings`: › JSON
  documents), which the note holds by code and by count. Then `ingest --json`, once more: it adds no event, and
  its `sources` give zero new events by root — the determinism of the core on the copy. Then
  `report day <day> --json` for each local day of the range of the copy — `person.human_time` and `person.agent_time`
  (the idle gap of 10 minutes, the reference gap of the prototype), `blocked_time`, `activity_classes`, and
  `human_time_at_idle_gaps` — and the prompts of each local day: the events of kind `prompt` of the segments of the
  temporary store, counted by the local day of their timestamp after a JSON parse of each line. The sums of the days
  are the figures of the range; `report period` gives them in one document from T1.13 (a period of one day equals
  `report day`), which lands after this task in the order of the ids. Against the prototype on the same copy
  (`prototype/validate.py`: the human time, the agent time, and the human signals by local day): one ratio by day and
  by quantity, the core over the prototype, with the median, p10, and p90 of each; a day outside 0.9 to 1.1 is read
  by counts and key names, never by text, and its cause goes in the note. The note names the commit of the core and of
  the prototype that ran.
- [ ] **Step 5: The note `docs/research/native-log-survey-2026-12.md`.** It holds: the inventory as ratios and the
  three totals (the files by root, the size by root, the range of the dates, the versions, the entry points); the
  record types by version, each as a share of the records; the values of `promptSource` and `turnOrigin` by value
  names, beside the origin kinds; the attachments by type and by key names; the fields that the adapter reads, as
  shares; the forks, by counts; the baseline of the format of the native logs (R5): the record types by version, the
  key paths of each type with the JSON type of their values, the entry points and the origin kinds — the state of
  December 2026, against which a later survey reads a change; the defenses are those that `ingestion.md` › Adapters
  and the warning `unknown_record_type` give, and no mechanism is added. Then one line by open point of the
  specifications whose text waits for a real sample of a native log — each section To be confirmed gives its own
  list; on the tree of today: `provider_hint`; the record types that the page does not name; `promptSource` and
  `turnOrigin`; the fork (`event-schema.md` › To be confirmed: the shared events and `forked_from`; the fork made with
  `/branch`); the token categories of other providers (`metrics.md` › To be confirmed); the session that an
  orchestrator drives (`ingestion.md` › To be confirmed) — found or not found, with its evidence by names and counts.
  The three open points on human time keep their trigger (20 declared days): one line says so. Last, the proposals of
  ruling for T0.38, each with its evidence: `api-request-route`; `promptSource` and `turnOrigin` when `origin` is
  absent; the record types `continued-in`, `fork-context-ref`, and `progress`. The ruling is by the master on the
  delegation of the owner, or by the owner on the card of M0; this task rules nothing and edits no page.
- [ ] **Step 6: The note `docs/research/validation-2026-12.md`.** It holds: the prototype against the core by local
  day (Step 4), as ratios; the determinism of the prototype (a second read and a reversed order of the files) and
  that of the core (the second `ingest --json` of Step 4: zero new events by root); the heuristic of the prompts
  of the formats without `origin` against the key `origin`, and against the rule of the adapter, by
  counts; the sensitivity to the idle gap — the human time of the core at 5, 10, and 15 minutes
  (`human_time_at_idle_gaps`) and that of the prototype at 5, 10, 15, and 30 minutes, each as a ratio to its value at
  10 minutes; and one conclusion by check, as the note of November ends.
- [ ] **Step 7: Put the world back.** Delete the temporary store, the temporary home, and the temporary folders of
  Step 4; the copy stays where it is, for T0.36 and for the owner. No file of the core changes: the suite of the
  prototype and the whole suite of the core pass, and `python -I tests/style.py` exits 0.
- [ ] **Step 8: Checkpoint** (the two scripts and the two notes, with the Backlog task).

### Task T0.36: the projects of Claude — the dated note and the list of the check of the owner

**Spec:** `product.md` › Phase 2 › Problem (work that leaves no native log on the machine stays out of each figure
until the person declares it; a session that runs on a machine of the person counts, whatever device drives it and
whatever starts it), › Non-goals (no network access: the ledger opens no connection in any phase);
`claude-code-adapter.md` › Native logs (the folders of native logs and the session files that the adapter reads);
`ingestion.md` › Frequency (the hook of Phase 3); `GLOSSARY.md` › Session, › Machine, › Project (a project of Claude,
a conversation with threads at claude.ai, is not a project of the ledger), › Adapter; the handbook of Claude Code as
it was fetched on 2026-12-17 (Projects, Remote Control, cloud sessions), quoted with its date; `CLAUDE.md` ›
Documents, › Privacy; D41.
**Covers:** behaviours —; debt —; criteria —; depends on D41 (nothing that is not on `HEAD`: the note reads the pages
of the specification and the three pages of the handbook as they were fetched); marks [master] (the master of the
execution with a helper subagent; the task blocks nothing — its check is not a gate, and its result goes to the card
of M0).

**Files:**
- Create: `docs/research/claude-projects-2026-12.md` (dated; quotes with their date; names and counts; no personal
  value, no real folder name, no name of a project of the person)
- Create: the list of the check of the owner, projects-check.md of X/reports/ (a record of the workspace of the
  engine, outside the repository, never tracked)

- [ ] **Step 1: The three pages, quoted with their date.** The pages of the handbook of Claude Code on Projects
  (`claude-projects`), on Remote Control (`remote-control`), and on cloud sessions (`claude-code-on-the-web`), as
  they were fetched on 2026-12-17 and kept in the folder of the reports of the workspace of the engine
  (`issue4-handbook-2026-12-17/` under `X/reports/`, as T0.35 Step 1 names it). The note quotes, with the address of
  each page and the date, the sentences it rests on: a session of Remote Control "run[s] directly on your machine"; a
  thread on the computer is "a Claude Code session in a folder on your computer", with "the hooks and permission
  rules" of that machine; a cloud thread "don't pick up anything from the Claude Code setup on your own machine"; and
  the sentence that says where the person reaches a project (claude.ai/code, the desktop app, the mobile app).
- [ ] **Step 2: The three places where work runs.** The note names them, each with the sentence of its page: a
  session of Remote Control runs directly on the machine; a thread on the computer is a session of Claude Code in a
  folder of that computer, with its hooks and its rules of permission — a session of the machine as the adapter reads
  one today, whatever device drives it and whatever starts it (D41); a cloud thread takes nothing from the
  installation of Claude Code of the machine, so it leaves no native log there and stays out of each figure until the
  person declares it (`product.md` › Phase 2 › Problem).
- [ ] **Step 3: The correction of the dialog.** The dialog of the ruling A3 said that the project conversation "stays
  in the cloud". The page of Projects does not say where the project conversation runs: it says where the person
  reaches it, and names no file on the computer and no export of usage. The note writes "not stated" for where it
  runs, and "no file found on the machine" for what Step 4 measures and does not find; it writes "in the cloud" of the
  project conversation nowhere.
- [ ] **Step 4: What the machine holds today, by names and counts.** The master counts, on the computer of the owner
  and with a script of the helper that writes names and counts alone, what the configuration folder of Claude Code and
  the folders of Claude Desktop hold for a project conversation and for its threads: the folders by the pattern of
  their name, the files by extension, the records by type and by entry point. No name of a folder, of a project, or
  of a person, and no text enters the note; the note says what was counted and when, and "no file found on the
  machine" for what the page of Projects lets one expect and the machine does not hold.
- [ ] **Step 5: The three unknown points.** The note names what only a thread on the computer of the owner settles:
  which folder holds the native log of a thread, and whether the ledger reads it as it reads a session started by a
  person; where the project conversation runs, and whether its prompts leave a file on the machine; what a cloud
  thread leaves on the machine. Each stays open until the check of Step 7 runs; none is written in a page of the
  specification.
- [ ] **Step 6: The options and the chosen one.** Three options, each with its pros, its cons, and its cost: measure
  the computer and sample a thread at the first thread on the computer of the owner, then give the adapter its rule
  (chosen, by the ruling A3 of 2026-12-17: every session that runs on a machine of the person counts as today,
  including a thread; the cost is the note, one check of about ten minutes, and at most one small task; the hooks can
  follow later); hooks now; declare by hand only. Not offered: that the ledger reads the usage of the account from
  the network (`product.md` › Non-goals).
- [ ] **Step 7: The list of the check of the owner** (`projects-check.md` of `X/reports/`): about ten minutes, at the
  first thread on his computer of a project of Claude; the owner runs it alone, and each of its commands runs as it
  is written, as `## Execution` says of a check on the computer of the owner. It prepares a scratch folder with a
  repository of nothing personal — one commit, one file of invented text, no remote — and then, in order: one thread
  on the computer of a project of Claude on that folder; one message in the box of the thread; one message through
  the project conversation; one approval of a permission that the thread asks. Before and after, the list has the
  owner run the script of Step 4 again. Then what the master reads: names and counts — the native log of the thread,
  when a file is found: its folder by the rule of `claude-code-adapter.md` › Native logs, its records by type and by
  key name, and `sessions <day>` and `report day <day>` of the ledger on a temporary store; and what changes: one
  small task to the adapter when a file is found and the ledger does not read the thread as a session started by a
  person; none when no file is found — the page says so, and the note says "no file found on the machine".
- [ ] **Step 8: The task blocks nothing.** The check is not a gate: M0 goes on without its result. The card of M0
  gains the list, the three unknown points, and where the result goes.
- [ ] **Step 9: Checkpoint** (the note, with the Backlog task).

### Task T0.37: the code checks through `uvx` — one dated note; adopt, reject, or defer each tool by its numbers

**Spec:** `CLAUDE.md` › Core (the static check `python -I tests/style.py`; only the standard library and `tzdata` at
run time, and any other dependency, also for development only, asks the owner first); `architecture.md` › Tests (the
workflow and the static check); `docs/research/lint-tool-2026-11.md` (the comparison of the static checks of Phase 0,
which chose the checker of the standard library); the ruling A4 of the owner of 2026-12-17 and the ruling by
delegation R6 (issue #4); D42.
**Covers:** behaviours —; debt —; criteria —; depends on D42 (nothing that is not on `HEAD`: the tools read a copy of
the tree); marks [master] (the master of the execution with a helper subagent; Step 2 is `[gate]`, because `uvx`
fetches a tool at its first run, a command of the network; Step 5 is `[flag]`, because a tool is adopted only by a
new decision of the owner).

**Files:**
- Create: `docs/research/code-checks-2026-12.md` (dated; the version of each tool, its numbers, and its verdict; no
  path of the machine)

No other file of the repository changes.

- [ ] **Step 1: A copy of the tree under `%TEMP%`, outside the repository.** `git archive HEAD` of the branch of the
  execution, unpacked into a new folder under `%TEMP%`; in it a temporary virtual environment (`uv venv`, then
  `uv pip install -e <the copy> --offline`: a package that the cache lacks is a point for the gate of Step 2), so
  that the tools import the package; the suite runs there once (`python -I -m unittest discover -s tests`): the
  baseline of Step 3. Nothing enters `pyproject.toml`, the virtual environment of the repository, or the workflow:
  no section of a tool is written, and each tool runs with its own defaults from the folder of the copy.
- [ ] **Step 2: The first run of `uvx` `[gate]`.** `uvx` fetches a tool at its first run: a command of the network,
  which a subagent never runs (`## Execution`). The owner gives his yes before the first run, or warms the cache of
  `uvx` himself from his terminal: `uvx pyright --version`, `uvx mypy --version`, `uvx ruff --version`, and
  `uvx coverage --version`, each able to run as it is written. The task waits here for the yes or for the four
  versions.
- [ ] **Step 3: The four tools on the copy.** Each from the folder of the copy, with the temporary environment of
  Step 1 first on the `PATH`: `uvx pyright src tests`; `uvx mypy src`; `uvx ruff check src tests prototype`;
  `uvx --with-editable <the copy> coverage run --branch -m unittest discover -s tests`, then `uvx coverage report -m`
  by module. The helper writes the exact forms in a file of commands and proves each on the copy once the cache is
  warm; a form that `uvx` does not know is corrected there, and the note holds the four forms that ran. The whole
  output stays under `%TEMP%`, in the folder of the copy. A table by tool: its version, its count of findings by rule,
  the lines and the branches covered, by module.
- [ ] **Step 4: The false positives and the uncovered branches.** Each finding of pyright, of mypy, and of ruff is
  read one by one and classed: a defect, a false positive with its cause, or a finding of style; the count of each
  class goes in the note, with its examples by rule. The lines and the branches that the suite does not cover are read
  where they matter — ingestion, the adapter, the reports — and each is named by module and by function, with what a
  test would need to cover it.
- [ ] **Step 5: Adopt, reject, or defer `[flag]`.** For each tool the note proposes one verdict, with its numbers, its
  cost (a package more to install and to follow, exemptions to keep), and its reason, and reads it against the checker
  of the standard library (`docs/research/lint-tool-2026-11.md`). A tool is adopted only by a new decision of the
  owner: the step stops here with the four verdicts proposed, and the owner rules on the card of M0 or at the next
  gate. Nothing is adopted by this task.
- [ ] **Step 6: The note, and nothing else.** `docs/research/code-checks-2026-12.md`: the commit of the copy, the four
  versions, the tables of Step 3, the classes of Step 4, the verdicts of Step 5. No other file of the repository
  changes: the whole suite and `python -I tests/style.py` are as before.
- [ ] **Step 7: Put the machine back.** Delete the copy of the tree and its temporary environment under `%TEMP%`; the
  cache of `uvx` stays, as the owner warmed it.
- [ ] **Step 8: Checkpoint** (the note, with the Backlog task).

### Task T0.38: adapter — the page and the code after the rulings that T0.35 proposes

**Spec:** `claude-code-adapter.md` › To be confirmed (the items that the rulings close), › Records and events (the
list of the record types that produce no event; the rule of the text tags of a `user` record that has no `origin`;
the warning for a type that the table and the list do not name), › Forks; `event-schema.md` › Fields (`input_origin`),
› Keys and invariants (the rule of forked sessions); `ingestion.md` › Adapters (a record type or a structure that the
adapter does not know produces a warning with the record type and the format version, never an event with a guessed
meaning; a record counts for every event to which it gives a field; the four cases that depend on the hour);
`command-line.md` › JSON documents (`unknown_record_type`, `unknown_origin_kind`, `record_copies_differ`);
`event-schema.md` › Keys and invariants (the copies of one record: the copy that gives the event, when the copies
warn, the lines of a response), › To be confirmed; `claude-code-adapter.md` › Session fields; `architecture.md` ›
Tests (adapter fixtures); `docs/research/native-log-survey-2026-12.md` (the evidence of each ruling); `CLAUDE.md` ›
Documents (the ruling becomes a sentence in the body of the page), › Privacy.
**Covers:** behaviours —; debt —; criteria C10; depends on T0.35, T0.9, T0.10, T0.11, T0.12; marks [flag] (Step 1
stops the task until the rulings are written: by the master on the delegation of the owner, or by the owner on
the card of M0; T0.35 proposes, this task lands).

**Files:**
- Modify: `docs/spec/claude-code-adapter.md` (the items of To be confirmed that the rulings close, and the sentences
  of the body that the rulings become), `docs/spec/event-schema.md` (› Keys and invariants, › To be confirmed),
  `docs/spec/ingestion.md` (› Adapters), `docs/spec/command-line.md` (the rows `unknown_origin_kind` and
  `record_copies_differ`)
- Modify: `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `src/ai_effort_ledger/adapters/claude_code/tables.py`,
  `src/ai_effort_ledger/adapters/claude_code/subagents.py`,
  `src/ai_effort_ledger/adapters/claude_code/completeness.py`, `src/ai_effort_ledger/adapters/claude_code/reading.py`
  (the docstring of `read_sessions`)
- Modify tests: `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_privacy.py`,
  `tests/fixtures/claude_code/no_event_types.jsonl` (one record of each ruled type that produces no event)
- Create: `tests/fixtures/claude_code/turn_origin.jsonl` (`user` records without `origin` and without `tool_result`,
  by value of `turnOrigin`, invented text) and `tests/fixtures/claude_code/question_permission.jsonl` (the results of
  `AskUserQuestion` and `ExitPlanMode` calls with a `permissionDecision`, invented text); no ruled record type gives
  an event, so no fixture is named by a type

**Interfaces:**
- Produces: no new public name; `RECORD_TYPES` (`tables.py`) gains each ruled type that produces no event; in
  `mapping.py`, `TURN_ORIGINS` beside `ORIGIN_KINDS`, `_turn_origin_of` and `_origin_of` (the one origin of a
  record of the person: `origin.kind`, else `turnOrigin`), `_warn_once_by_origin`, `_meta_without_event` (a record
  with `isMeta` gives no event unless it is a `user` record of a machine origin), `_merge_copy` and `_merge_usage`
  (the usage of every copy of a line of a response); `EVENT_FIELDS` (`subagents.py`), the top-level fields that
  the adapter reads, which the comparison of the copies reads alone; `_response_name` (`completeness.py`).
- Uses: `map_session`, `event_identifiers`, `_map_person`, `_map_permission`, `_input_of`, `_machine_origin_of`,
  `_unknown_structure`, `ORIGIN_KINDS`, `DECISION_TOOLS`, `NOTIFICATION_TAG`, `NO_ORIGIN_TAGS` (`mapping.py`);
  `deduplicate`, `_differing_fields` (`subagents.py`); `_own_records_of`, `_facts_of` (`completeness.py`);
  `read_file`, `_warn_unknown_type` (`reading.py`); `RECORD_TYPES` (`tables.py`).

- [ ] **Step 1: The rulings `[flag]`.** The task writes the three rulings that
  `docs/research/native-log-survey-2026-12.md` proposes, each with its evidence by names and counts: the list of the
  record types that produce no event — does `api-request-route` enter it, or does the table give it a row; the rule
  of `turnOrigin` when `origin` is absent — the event of a `user` record that has no `origin` and whose `turnOrigin`
  is not `human`: a prompt, or a notification with `input_origin` `peer` or `task_notification`; the three record
  types `continued-in`, `fork-context-ref`, and `progress` — each produces no event, as the other types of the list
  do, or gives one: a session that continues in another session is one session or a forked session (› Forks). The
  master rules on the delegation of the owner, or the owner rules on the card of M0; the task stops here until the
  rulings are written. As ruled: the four types `api-request-route`, `continued-in`, `fork-context-ref`, and
  `progress` produce no event and no warning, and the rule of the fork stays; the `turnOrigin` of a record that has
  no `origin` follows the rule of `origin.kind` (`peer` and `task_notification` give a notification with that
  `input_origin`, `human` or none leaves the record to the text tags, another value gives `unknown_origin_kind` and
  no input event), and one function gives the origin of every `user` record of the person, with or without the
  result of a tool; the result of an `AskUserQuestion` or `ExitPlanMode` call gives the one `decision_request` and
  the one `decision` of its question, never a second pair of type `permission`; a record with `isMeta` gives no
  event, except a `user` record of a machine origin. The copies of one record in the files of several agents of a
  session: the first copy, in the order of the files, that sits in the file of the agent that it names gives the
  event, else the first copy; the copies warn `record_copies_differ` only when they differ in a top-level field that
  the adapter reads, other than `uuid` and `agentId`; a copy of a line of a response is a line of that response, so
  the usage comes from every copy; and the records of an output of the model, in one copy of a session, count the
  copies of its lines, for a response with or without `message.id`.
- [ ] **Step 2: Write the failing tests** (in `TestMapping`; the fixtures are written by hand with invented text, and
  each enters `_MARKERS` or `_PERSON_MARKERS` of `tests/test_adapter_claude_code.py` and `MARKERS` of
  `tests/test_privacy.py`, so that the privacy test reads it: `turn_origin.jsonl`, a `user` record without `origin`
  and without `tool_result` by value of `turnOrigin` — `human`, `peer`, `task_notification`, absent, and a value the
  page does not name —; one record of each ruled type in `no_event_types.jsonl`, or a fixture of its own for a type
  whose ruling gives an event):

```python
    def test_turn_origin_without_origin_gives_the_event_of_the_ruling(self) -> None:
        # a `user` record without `origin`, in the file of the main agent, by value of
        # `turnOrigin`: the event and the `input_origin` that the ruling gives
        # (claude-code-adapter.md › Records and events), and a warning that names a value
        # the page does not name, with no event from that key

    def test_each_ruled_record_type_gives_what_the_ruling_says(self) -> None:
        # one record of each ruled type: no event and no warning for a type of the list,
        # the event of its row for a type of the table
```

  `test_record_types_without_event` counts the records of its fixture as it grows;
  `test_unknown_record_type_warns_once_per_type_and_version` stays and passes after the rulings: a type that neither
  the table nor the list names gives `unknown_record_type` once by type and by format version, and no event.
  `test_codes_are_the_table_of_the_spec` (`tests/test_language.py`) changes only when a ruling adds a code.
  The other tests of the rulings, in `tests/test_adapter_claude_code.py` and `tests/test_ingestion.py`
  (`question_permission.jsonl` gives the first):

```python
    # TestMapping
    def test_answer_of_a_question_gives_one_decision(self) -> None: ...
    def test_turn_origin_of_a_record_with_a_result_gives_its_notification(self) -> None: ...
    def test_unknown_turn_origin_of_a_record_with_a_result_warns(self) -> None: ...
    def test_unknown_structure_of_origin_warns_on_a_record_with_a_result(self) -> None: ...
    def test_is_meta_keeps_the_notification_of_a_machine_origin(self) -> None: ...
    # TestSubagents
    def test_context_copy_of_a_subagent_keeps_the_main_copy(self) -> None: ...
    def test_copy_that_names_its_own_file_stays(self) -> None: ...
    def test_copies_differing_only_where_no_event_reads_do_not_warn(self) -> None: ...
    # every top-level key that the adapter reads is in EVENT_FIELDS, `uuid`, or `agentId`
    def test_event_fields_are_the_fields_the_adapter_reads(self) -> None: ...
    def test_copy_of_a_response_line_gives_its_usage(self) -> None: ...
    def test_copy_of_a_response_line_gives_a_price_factor(self) -> None: ...
    def test_price_factor_of_copies_follows_the_order_of_the_files(self) -> None: ...
    def test_copy_of_a_response_that_comes_before_its_row_gives_its_usage(self) -> None: ...
    def test_a_result_of_two_calls_links_the_subagent_to_the_first_call(self) -> None: ...
    def test_a_field_that_one_copy_lacks_makes_the_copies_differ(self) -> None: ...
    # tests/test_ingestion.py, RunIngestion, then OneSessionInTwoFolders
    def test_a_later_copy_of_a_response_line_does_not_change_the_stored_response(self) -> None: ...
    def test_the_copy_of_a_response_line_counts_for_the_response(self) -> None: ...
    def test_the_copy_of_a_line_of_a_response_without_an_id_counts_for_it(self) -> None: ...
```

- [ ] **Step 3: Run and see them fail.**
- [ ] **Step 4: The page, then the code.** `claude-code-adapter.md`: each item of › To be confirmed that a ruling
  closes leaves, and the ruling becomes a sentence of the body (`CLAUDE.md` › Documents) — the list of the record types
  that produce no event gains each ruled type; the paragraph of the text tags of a record that has no `origin` says
  what `turnOrigin` gives; the table of Records and events gains a row for a type that gives an event. Then the code:
  `RECORD_TYPES` (`tables.py`) and `_input_of` (`mapping.py`) follow the page; a value of `turnOrigin` that the page
  does not name gives a warning that names it and no event from that key, as a value of `origin.kind` does. The events
  already in the store keep what they have until a purge names the corrected version (ADR 0015).
  The other rulings, the page first and then the code: the row of a permission leaves the result of
  `AskUserQuestion` and `ExitPlanMode` (`_map_permission` returns, after the checks of the source, when the call has
  a `decision_type`); the sentence of `isMeta` names the records of a machine origin (`_meta_without_event`, in
  `map_session` and `event_identifiers`); `event-schema.md` › Keys and invariants and `claude-code-adapter.md` ›
  Session fields say which copy gives the event, `record_copies_differ` compares the fields of `EVENT_FIELDS` alone
  (its row of `command-line.md` follows), and the copies of a line are lines of the same response (`_merge_copy`,
  before a copy is dropped); `ingestion.md` › Adapters names a fourth case that depends on the hour — a copy of a
  line that the file of another agent writes after the response is complete — and `_own_records_of` counts the
  copies of the lines of a response among its records; the item of `event-schema.md` › To be confirmed on the copy
  of "the agent that the record names" leaves.
- [ ] **Step 5: Run and see them pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 6: Checkpoint** (the page, the code, the tests, and the fixtures, with the Backlog task). The two flags of
  the page of 2026-12-17 (`api-request-route`; `promptSource` and `turnOrigin`) close at the landing, by a CLOSED line
  for each in `~/.claude/escalations.md`.


## Milestone 1 — P2.1: reports of a period, calendar time, token usage, list-price cost

Gate of this milestone: G3 at T1.15 (the owner approves the first expected text file of `report period` before the
other files copy its layout); G4 at T1.19 (the owner says whether to push the branch; the six jobs of the workflow
pass before the first task of M2). Tasks in order: T1.1, T1.2, T1.3, T1.4, T1.4a, T1.4b, T1.5, T1.6, T1.7, T1.7a
(the speed task of D11), T1.8, T1.9, T1.10, T1.11, T1.12, T1.13, T1.14, T1.15, T1.16, T1.17, T1.15a, T1.15b, T1.18,
T1.19.

### Task T1.1: `configuration` — a key the version does not know is left out, with a warning

**Spec:** `configuration.md` › Format ("From version 0.1.2"); `command-line.md` › Exit codes, › JSON documents
(`configuration_entry_unknown`); ADR 0030.
**Covers:** behaviours A2a-16, A2b-35, A2c-23; debt Q-43; criteria C6; depends on T0.0a, D12, D20; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/language.py`,
  `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/output.py`,
  `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/cli/entry_actions.py`,
  `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/setup_actions.py`
- Modify tests: `tests/test_configuration.py`, `tests/test_language.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `PersonConfiguration.warnings: tuple[dict, ...] = ()`, the last field (D12; a tuple, because the default
  of a NamedTuple is shared by every instance built without it): one value for each key left out, `{"code":
  "configuration_entry_unknown", "values": {"key": <key>, "file": <path of the file>, "line": <line>}}`, in the
  order of the file; `configured(outcome: Outcome, person: PersonConfiguration) -> Outcome` (`cli/output.py`): the
  outcome with the warnings of the person configuration before its own;
  `SetupResult.person: PersonConfiguration | None = None` (`setup.py`), its last field (D13): the person
  configuration that step 3 of setup read;
  `_leave_out_unnamed(data, text, path, named, entry_line=None) -> list[dict]` (`configuration/person.py`), which
  `_refuse_unnamed` becomes (Step 3): the warning values of the keys that `named` does not hold, each key deleted
  from `data`.
- Uses: `_refuse_unnamed`, `_entries`, `read_person_configuration` (`configuration/person.py`); `_header_lines`,
  `_key_line` (`configuration/values.py`); `Outcome` (`cli/output.py`); `SetupResult`, `run_setup` (`setup`);
  `WARNING_CODES`, `_TEXTS`, `message` (`language`).

- [ ] **Step 1: Write the failing tests**:

Seven tests of `tests/test_configuration.py` assert `ConfigurationUnreadable` for a key that the version does not
know. Each is rewritten as its warning counterpart, on the same text; the names after "becomes" are tests below:

- `test_a_top_level_first_day_of_week_is_unreadable` becomes `test_a_top_level_first_day_of_week_is_left_out`;
- `test_removed_phase_key_is_unreadable_with_line` becomes
  `test_an_entry_the_version_does_not_know_is_left_out_whole`;
- `test_a_single_value_behind_another_key_is_unreadable_at_its_key_line` becomes
  `test_a_single_value_is_left_out_at_its_key_line`;
- `test_a_mistyped_single_table_header_names_its_line` becomes
  `test_a_table_the_version_does_not_know_is_left_out_whole`;
- `test_a_report_key_the_format_does_not_name_is_unreadable_at_the_key_line` becomes
  `test_a_key_of_the_report_table_is_left_out_at_its_key_line`;
- `test_an_entry_key_the_format_does_not_name_is_unreadable_at_the_entry_line` becomes
  `test_a_key_inside_an_entry_is_left_out_and_the_rule_applies`, the first test below;
- `test_no_entry_reader_accepts_a_key_the_format_does_not_name` becomes
  `test_every_entry_reader_leaves_out_a_key_the_format_does_not_name`, the last test below.

```python
def test_a_key_inside_an_entry_is_left_out_and_the_rule_applies(self) -> None:
    # Q-43: a typo in an optional key of an identity rule warns; the rule applies without it
    text = ('[[identity_rule]]\n'
            'project = "project-a"\n'
            'repository = "example/project-a"\n'
            'brnach = "release-*"\n')
    with support.TemporaryFolder() as folder:
        path = folder / "configuration.toml"
        path.write_text(text, encoding="utf-8")
        person = configuration.read_person_configuration(folder)
    self.assertEqual(person.identity_rules, [configuration.IdentityRule(
        project="project-a", repository="example/project-a", folder=None, branch=None,
        first=None, last=None, line=1)])
    self.assertEqual(person.warnings, ({"code": "configuration_entry_unknown", "values": {
        "key": "brnach", "file": str(path), "line": 1}},))

def test_an_entry_the_version_does_not_know_is_left_out_whole(self) -> None:
    # [[hourly_rate]] of _REMOVED_PHASE -> one warning (key "hourly_rate", line 5);
    # the rest applies
def test_a_single_value_is_left_out_at_its_key_line(self) -> None:
    # 'nonsense = true' behind preferred_remotes -> warning at line 2; preferred_remotes applies
def test_a_key_of_the_report_table_is_left_out_at_its_key_line(self) -> None:
    # [report] with idle_gap and nonsense -> warning at line 7; idle_gap applies
def test_a_table_the_version_does_not_know_is_left_out_whole(self) -> None:
    # [reportx] at line 12 -> one warning at line 12; the keys inside it give none
def test_the_same_unknown_key_in_two_entries_warns_twice(self) -> None:
    # "brnach" in two identity rules -> two warnings, lines 1 and 5
def test_the_warnings_come_in_the_order_of_the_lines_of_the_file(self) -> None:
    # [report] with nonsense at line 2, an identity rule with brnach at line 4, [reportx] at
    # line 8, the entries of _MINIMAL after them -> the lines of the warnings are [2, 4, 8],
    # although the reader reads [report] last
def test_a_top_level_first_day_of_week_is_left_out(self) -> None:
    # first_day_of_week at the top level -> warning at line 1; no report takes it
def test_a_wrong_form_in_a_known_key_is_still_unreadable(self) -> None:
    # zone = "Europe/Nowhere", and an identity rule without a condition: ConfigurationUnreadable
def test_later_phase_entries_give_no_warning(self) -> None:
    # [[label_key]], [[cost_source]], [[price]], [[model_provider]], on _LATER_PHASES
    # -> person.warnings == ()
def test_every_entry_reader_leaves_out_a_key_the_format_does_not_name(self) -> None:
    # the six entries of the former test of that rule, each with a key "extra" that the
    # Keys column of configuration.md › Format does not name -> one warning (key "extra",
    # line 1) for each, and each entry reads back
```

In `tests/test_cli.py` (the helpers of `test_a_language_outside_the_languages_stops_with_the_unreadable_file`).
The key goes before the first header of the file, among the single values of the file: the file that setup writes
ends with its `[[day_start]]` entry (`writes.py` › `create_person_configuration`), so a line appended after it
would be a key inside that entry, warned at the line of the entry, not at its own line.

```python
def test_a_left_out_key_warns_in_text_and_json_and_keeps_the_exit_code(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        path = world.store / PERSON_FILE
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        first_header = next(i for i, line in enumerate(lines) if line.startswith("[["))
        lines.insert(first_header, "nonsense = true\n")   # a single value of the file
        path.write_text("".join(lines), encoding="utf-8")
        code, _shown, error = run_action(world, ["config", "show"])
        self.assertEqual((code, error.startswith("warning: ")), (0, True))
        code, shown, _error = run_action(world, ["config", "show", "--json"])
        self.assertEqual(code, 0)
        warning = json.loads(shown)["warnings"][0]
        self.assertEqual(warning["code"], "configuration_entry_unknown")
        self.assertEqual(warning["values"], {"key": "nonsense", "file": str(path),
                                             "line": first_header + 1})

# tests/test_cli.py: one command line by action, for the test that loops over them. Every action
# of `ACTIONS` is in the table but `version` (Step 3). `{uid}` and `{frozen_id}` name what
# `_world_of_every_action` wrote.
_CONFIGURED_LINES = (
    ("setup", ["setup", "--schedule", "no"]),
    ("schedule show", ["schedule", "show"]),
    ("schedule create", ["schedule", "create"]),
    ("schedule remove", ["schedule", "remove"]),
    ("ingest", ["ingest"]),
    ("machine label", ["machine", "label", "Laptop"]),
    ("config show", ["config", "show"]),
    ("config add", ["config", "add", "project", "--id", "project-b", "--name", "Project B"]),
    ("index rebuild", ["index", "rebuild"]),
    ("declared add annotation", ["declared", "add", "annotation", "--from", "2026-11-20T08:00",
                                 "--to", "2026-11-20T09:00", "--project", "project-a"]),
    ("declared add manual-entry", ["declared", "add", "manual-entry", "--from", "2026-11-20T10:00",
                                   "--to", "2026-11-20T11:00", "--mode", "additional",
                                   "--project", "project-a"]),
    ("declared list", ["declared", "list", "2026-11-20"]),
    ("declared retract", ["declared", "retract", "{uid}"]),
    ("timesheet confirm", ["timesheet", "confirm", "2026-11-20"]),
    ("timesheet retract", ["timesheet", "retract", "2026-11-20"]),
    ("purge", ["purge", "--writer-version-below", "0.2.0", "--reason", "forget", "--yes"]),
    ("timesheet show", ["timesheet", "show", "2026-11-20"]),
    ("report timesheet", ["report", "timesheet", "--from", "2026-11-20", "--to", "2026-11-24"]),
    ("report day", ["report", "day", "2026-11-20"]),
    ("sessions", ["sessions", "2026-11-20"]),
    ("frozen list", ["frozen", "list"]),
    ("frozen show", ["frozen", "show", "{frozen_id}"]),
    ("frozen remove", ["frozen", "remove", "{frozen_id}"]),
)

def _world_of_every_action(self, base: Path) -> tuple[World, Context, dict[str, str]]:
    """A set-up world on which each line of `_CONFIGURED_LINES` completes: its store holds one
    session, one annotation, one timesheet confirmation of 2026-11-20, and one frozen
    `report day`. The third value names the annotation and the frozen report."""
    world = build_world(base)
    logs = world.home / ".claude" / "projects"
    write_session(world, logs)
    set_up(world, world.store, recorded=str(world.store), logs=[logs])
    context = build_context(world, run=FakeRun())  # no scheduler program runs
    run_action(world, ["ingest"], context)
    run_action(world, ["config", "add", "project", "--id", "project-a", "--name", "Project A"],
               context)
    code, shown, error = run_action(world, ["declared", "add", "annotation", "--from",
                                            "2026-11-20T08:00", "--to", "2026-11-20T09:00",
                                            "--project", "project-a", "--json"], context)
    self.assertEqual(code, 0, error)
    uid = json.loads(shown)["event_uid"]
    code, shown, error = run_action(world, ["report", "day", "2026-11-20", "--freeze", "--json"],
                                    context)
    self.assertEqual(code, 0, error)
    targets = {"uid": uid, "frozen_id": json.loads(shown)["frozen_id"]}
    code, _, error = run_action(world, ["timesheet", "confirm", "2026-11-20"], context)
    self.assertEqual(code, 0, error)
    return world, context, targets

def test_every_action_warns_for_a_key_left_out_of_the_person_configuration(self) -> None:
    # Review Focus 4: each action of the table warns, in text and in JSON
    self.assertEqual({name for name, _line in _CONFIGURED_LINES}, set(ACTIONS) - {"version"})
    with support.TemporaryFolder() as base:
        for number, (name, line) in enumerate(_CONFIGURED_LINES):
            for as_json in (False, True):
                with self.subTest(action=name, json=as_json):
                    folder = base / f"{number}-{'json' if as_json else 'text'}"
                    folder.mkdir()
                    world, context, targets = self._world_of_every_action(folder)
                    path = world.store / PERSON_FILE
                    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
                    first_header = next(i for i, held in enumerate(lines)
                                        if held.startswith("[["))
                    lines.insert(first_header, "nonsense = true\n")   # a single value of the file
                    path.write_text("".join(lines), encoding="utf-8")
                    values = {"key": "nonsense", "file": str(path), "line": first_header + 1}
                    words = [part.format(**targets) for part in line]
                    code, shown, error = run_action(
                        world, [*words, *(["--json"] if as_json else [])], context)
                    self.assertEqual(code, 0, error)
                    # the warning of the person comes before the warnings of the action
                    self.assertTrue(error.startswith("warning: " + language.message(
                        "configuration_entry_unknown", values, "en") + "\n"), error)
                    if as_json:
                        self.assertEqual([one["values"] for one in json.loads(shown)["warnings"]
                                          if one["code"] == "configuration_entry_unknown"],
                                         [values])
                    if name == "report day" and as_json:
                        # the kept document of --freeze holds the warning, as --json does
                        code, shown, error = run_action(
                            world, [*words, "--freeze", "--json"], context)
                        self.assertEqual(code, 0, error)
                        frozen_id = json.loads(shown)["frozen_id"]
                        kept_path = next(world.store.rglob(f"{frozen_id}.json"))
                        kept = json.loads(kept_path.read_text(encoding="utf-8"))["document"]
                        self.assertIn(values, [one["values"] for one in kept["warnings"]])
```

- `tests/test_language.py`: `configuration_entry_unknown` in the hand list of
  `test_codes_are_the_table_of_the_spec`; `test_both_texts_name_the_same_values` checks that `key`, `file`, and
  `line` are in both texts.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Leave out and warn.** In `person.py`, `_refuse_unnamed` becomes `_leave_out_unnamed(data, text,
  path, named, entry_line=None) -> list[dict]`: each key of the level that `named` does not hold gives one warning
  value, with the line the reader names today — the first header of the entry for a key of the file, the line of the
  assignment for a single value or a key of `[report]`, the line of the entry for a key inside an entry — and the
  key is deleted from `data` before any reader runs (`configuration.md` › Format; ADR 0030).
  `_entries(data, text, path, name) -> tuple[list[tuple[int, dict[str, object]]], list[dict]]` returns its entries
  with the warnings of the keys it left out, and `_report_table(data, path, text) -> tuple[dict, list[dict]]` the
  table with its own, because each calls `_leave_out_unnamed` itself; `read_person_configuration` collects the
  values of the file, of `[report]`, and of each entry into `warnings`, and sorts them by `values["line"]`, a stable
  sort, so two keys of one entry keep the order of the entry. A wrong form in a known key and an entry
  without a key it needs still raise `ConfigurationUnreadable`; the entries of `_LATER_PHASE`, which have no
  reader, give no warning. In `language.py`, the code joins `WARNING_CODES` with
  its two texts in `_TEXTS`. In `cli/output.py`, `configured`; every action of `ACTIONS` but `version` returns
  `configured(Outcome(...), person)` with the person configuration that it read (Review Focus 4). The nine that
  read the file through `require_setup` and discard the person today keep it for that: `schedule show`,
  `schedule create`, `schedule remove`, `machine label`, `index rebuild`, `declared retract`, `purge`,
  `frozen list`, `frozen remove`. The six that write their lines themselves in text — the five reports,
  `timesheet confirm` — and `purge` when it asks the person call `configured` never, because a warning added at
  their return reaches no stream in text: they put the warnings of the person at the head of the list they write
  and keep in their outcome. Every JSON document that an action writes to a file before it returns holds the same
  warnings as its `--json`: the kept document of `--freeze` (`_report` here, and `report_period` in T1.17) is built
  from `kept = configured(Outcome(...), person)`, and the documents of `ingest` and of its detached copy in
  `last_detached.json` (T0.31) from `configured(<outcome>, person)`; no stream reads these outcomes, so the rule of
  the return above does not apply to them. `setup` reads the file inside `run_setup`, and each of the two branches
  of its step 3 reads it: the person configuration that the store folder holds, or the one that step 3 creates and
  reads again (`setup.py:211, 213-214`); `SetupResult` gives it to the action as `person`, and the action returns
  `configured(Outcome(...), result.person)`. On a first install the field holds the person configuration just
  created, whose file holds only the entries that step 3 wrote: it warns nothing, and `configured` adds nothing.
  The code joins no set of `INCOMPLETE_CODES`, so the exit code stays 0 (`command-line.md` › Exit codes). One test
  loops over `_CONFIGURED_LINES`, one command line by action, in text and in JSON; a task that adds an action to
  `ACTIONS` (T1.13, T2.4) adds its line to the table, so an action without the warning fails at once.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.2: `configuration` — the first day of the week, a report parameter

**Spec:** `configuration.md` › Format (`[report]` table, `first_day_of_week`), › Order; `command-line.md` › Form
(report parameters; the value of the first day of the week), › Frozen reports (`changed`); `metrics.md` ›
Reproducibility.
**Covers:** behaviours A2a-02, A2b-01, A2c-07; debt Q-44; criteria C9; depends on T0.23, T1.1, D18; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/configuration/forms.py`,
  `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`,
  `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/figures.py`,
  `src/ai_effort_ledger/language.py`
- Modify tests: `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports.py`, `tests/test_language.py`,
  `tests/fixtures/expected/en/config-show_annotations.json`, `tests/fixtures/expected/en/config-show_annotations.txt`,
  `tests/fixtures/expected/en/config-show_name_conflict.json`,
  `tests/fixtures/expected/en/config-show_name_conflict.txt`, `tests/fixtures/expected/en/help_timesheet-show.txt`,
  `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/en/help_sessions.txt`,
  `tests/fixtures/expected/en/help_report-timesheet.txt`, `tests/fixtures/expected/en/help_report-day.txt`,
  `tests/fixtures/expected/it/config-show_annotations.json`, `tests/fixtures/expected/it/config-show_annotations.txt`,
  `tests/fixtures/expected/it/config-show_name_conflict.json`,
  `tests/fixtures/expected/it/config-show_name_conflict.txt`, `tests/fixtures/expected/it/help_timesheet-show.txt`,
  `tests/fixtures/expected/it/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_sessions.txt`,
  `tests/fixtures/expected/it/help_report-timesheet.txt`, `tests/fixtures/expected/it/help_report-day.txt`, and each
  expected JSON file of `en/` and `it/` whose document holds `record` or the report parameters (Step 4)

**Interfaces:**
- Produces: `ReportParameters.first_day_of_week: int = 1` (the last field; D13): the ISO 8601 number of the day,
  1 (Monday) to 7 (Sunday); `parse_first_day_of_week(text: str) -> int` (`configuration/forms.py`, in `__all__`):
  the number of the name of a day in English or in Italian, in any case, with or without its accent; `ValueError`
  for any other text; the option `--first-day-of-week <week day>` on every action that takes the report parameters
  (`_report_parameters` of `cli/arguments.py`), with the help key `help_option_first_day_of_week`, the metavar key
  `metavar_week_day`, and `"week_day": "<week day>"` in `_PLACEHOLDERS` (`cli/arguments.py`), which `_metavar`
  reads for every command; `person.report["first_day_of_week"]`: the number, when the file gives the key.
- Uses: `resolve_parameters`, `_report_table` (`configuration/person.py`); `report_options`, `_REPORT_PARAMETERS`
  (`cli/figures.py`); `check_values`, `_report_parameters` (`cli/arguments.py`); `report_record` (`reports/record.py`);
  `differences` (`reports/frozen.py`), which holds the rule of D18 since T0.23.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_configuration.py
def test_first_day_of_week_reads_a_number_or_the_name_of_a_day(self) -> None:
    # Q-44: the accent and the case do not count
    cases = (("6", 6), ('"sabato"', 6), ('"Saturday"', 6), ('"lunedì"', 1),
             ('"lunedi"', 1), ('"Domenica"', 7))
    for written, number in cases:
        with self.subTest(written=written), support.TemporaryFolder() as folder:
            person = _person(folder, f"{_MINIMAL}\n[report]\nfirst_day_of_week = {written}\n")
            self.assertEqual(person.report["first_day_of_week"], number)

def test_a_first_day_of_week_outside_the_week_is_unreadable_at_its_key_line(self) -> None:
    # 0, 8, "mon", true -> ConfigurationUnreadable; values == {"path": ..., "line": 6}

def test_the_default_is_monday(self) -> None:
    # no key -> ReportParameters().first_day_of_week == 1
```

```python
# tests/test_cli.py, `report day` on a store whose [report] holds first_day_of_week = 6
def test_the_option_overrides_the_person_configuration(self) -> None:
    # --json: record.parameters.first_day_of_week is 6; with --first-day-of-week sunday it is 7
def test_a_first_day_of_week_that_is_no_day_is_a_wrong_value(self) -> None:
    # --first-day-of-week mon -> exit code 2; error code wrong_value;
    # values {"key": "--first-day-of-week", "value": "mon"}
```

```python
# tests/test_reports.py (FrozenReportTests)
def test_changed_compares_only_the_members_both_records_hold(self) -> None:
    """A regression test: it passes before the change of this task, because T0.23 wrote the
    rule. D18: the record of a frozen report of 0.1.1 holds no first day of the week and no
    price table; a record of now that holds them shows no row for them."""
    old = {"parameters": {"idle_gap": 600}, "identity_rules": [], "category_rules": [],
           "dated_facts": {"time_zones": [], "day_starts": []}}
    now = {"parameters": {"idle_gap": 300, "first_day_of_week": 1}, "identity_rules": [],
           "category_rules": [], "dated_facts": {"time_zones": [], "day_starts": []}}
    rows = reports.differences({"record": old}, {"record": now})[1]
    self.assertEqual(rows, [{"path": "parameters.idle_gap", "frozen": 600, "now": 300}])
```

- `tests/test_language.py`: the two new help keys are in `HELP_KEYS`; both languages hold their texts.
- `tests/test_configuration.py::test_later_phase_keys_are_accepted` gives the key a day that exists.
- `_PARAMETERS` of `tests/test_configuration.py` (and so `test_defaults` and `test_option_overrides_person`),
  `test_config_show_text_in_the_forms_of_the_tables` of `tests/test_cli.py`, and
  `test_record_holds_versions_parameters_rules_facts_segments` of `tests/test_reports.py` gain `first_day_of_week`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read, resolve, and record the day.** `forms.py`: `parse_first_day_of_week` folds the case and drops the
  combining marks of the text, then names one of the seven English and the seven Italian days (`command-line.md` ›
  Form). `person.py`: `_report_table` takes a TOML integer from 1 to 7 that is not a boolean or a string the function
  accepts, keeps the number, and stops at the line of the key for any other value (`configuration.md` › Format).
  `arguments.py`: the option joins `_report_parameters` with `values["first_day_of_week"] = ("--first-day-of-week",
  parse_first_day_of_week)`, as the durations join with `read_duration`, so `check_values` stops a text that names no
  day with `WrongValue`, and `timesheet show`, `timesheet confirm`, `sessions`, `report timesheet`, and `report day`
  take it; `cli/figures._REPORT_PARAMETERS` gains the name, so the option wins over the person configuration;
  `report_options` (`cli/figures.py`) turns the text of the option into its number with `parse_first_day_of_week`, as it
  turns the yes or no of `--headless-prompts`, so the record holds the number (`configuration.md` › Order; D18).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. Write again by hand, as T0.27
  Step 3 does: run the command on its fixture store in each language, read the output against the rule, then save it as
  the file of `en/` and `it/`, each expected JSON file whose document holds `record` or the report parameters (the
  member `first_day_of_week: 1`), the text and JSON files of `config show` (`config-show_annotations`,
  `config-show_name_conflict`), and the help files of `timesheet show`, `timesheet confirm`, `sessions`, `report
  timesheet`, and `report day`, in English and in Italian; read each written file against the rule before it replaces
  the old one.
- [ ] **Step 5: Checkpoint.**

### Task T1.3: `days` — a week from the first day of the week, a month, the ISO 8601 week

**Spec:** `command-line.md` › Form (a day; a month), › Commands (`report period`); `metrics.md` › Days and weeks.
**Covers:** behaviours A2a-01, A2b-02; debt —; criteria C2; depends on T1.2; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/days.py`, `src/ai_effort_ledger/configuration/forms.py`,
  `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/arguments.py`
- Modify tests: `tests/test_days.py`, `tests/test_configuration.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `week_of(day: date, first_day_of_week: int) -> tuple[date, date]` (`days`): the first and the last local
  day of the week that holds `day`; `month_days(year: int, month: int) -> tuple[date, date]` (`days`): the first and
  the last day of the month of the calendar; `iso_week(first: date, last: date, first_day_of_week: int) -> str |
  None` (`days`): the ISO 8601 week, such as `2026-W01`, when the first day of the week is Monday and the period
  runs from a Monday to the Sunday after, else None; `is_month(text: str) -> bool` (`configuration/forms.py`, in
  `__all__`); `read_month(text: str) -> tuple[int, int]` (`cli/arguments.py`): the year and the month, `ValueError`
  for any other text.
- Uses: `ReportParameters.first_day_of_week` (T1.2); `is_day` (`configuration/forms.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_days.py
def test_a_week_starts_on_the_first_day_of_the_week(self) -> None:
    # 2026-11-21 is a Saturday
    saturday = date(2026, 11, 21)
    self.assertEqual(days.week_of(saturday, 1), (date(2026, 11, 16), date(2026, 11, 22)))
    self.assertEqual(days.week_of(saturday, 7), (date(2026, 11, 15), date(2026, 11, 21)))
    self.assertEqual(days.week_of(saturday, 6), (date(2026, 11, 21), date(2026, 11, 27)))

def test_a_month_gives_its_days(self) -> None:
    self.assertEqual(days.month_days(2026, 2), (date(2026, 2, 1), date(2026, 2, 28)))
    self.assertEqual(days.month_days(2028, 2), (date(2028, 2, 1), date(2028, 2, 29)))
    self.assertEqual(days.month_days(2026, 12), (date(2026, 12, 1), date(2026, 12, 31)))

def test_the_iso_week_shows_for_one_whole_monday_week_only(self) -> None:
    # A2a-01: only when the first day of the week is Monday and the period is Monday to Sunday
    self.assertEqual(days.iso_week(date(2025, 12, 29), date(2026, 1, 4), 1), "2026-W01")
    self.assertEqual(days.iso_week(date(2027, 1, 4), date(2027, 1, 10), 1), "2027-W01")
    self.assertIsNone(days.iso_week(date(2025, 12, 29), date(2026, 1, 4), 7))
    self.assertIsNone(days.iso_week(date(2025, 12, 30), date(2026, 1, 5), 1))
    self.assertIsNone(days.iso_week(date(2025, 12, 29), date(2026, 1, 3), 1))
```

```python
# tests/test_cli.py
def test_a_month_value_is_a_year_and_a_month_of_the_calendar(self) -> None:
    self.assertEqual(read_month("2026-11"), (2026, 11))
    for wrong in ("2026-13", "2026-00", "26-11", "2026-1", "2026/11", "2026-11-01"):
        with self.subTest(wrong=wrong), self.assertRaises(ValueError):
            read_month(wrong)
```

- `tests/test_configuration.py`: `is_month` is true for `2026-11` and false for each wrong text above.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Count the days.** `days.py`: `week_of` steps back from `day` to the latest date whose ISO number
  is the first day of the week — the week of a Sunday with Sunday first starts on that day — and on six days;
  `month_days` takes the first day of the month and the day before the first day of the next; `iso_week` writes
  `date.isocalendar()` of `first` as `YYYY-Www` when the first day of the week is Monday, `first` is a Monday, and
  `last` is six days after `first`, and gives None otherwise (`metrics.md` › Days and weeks). `forms.py`: `is_month`
  accepts four digits, a hyphen, and a month from `01` to `12`; `arguments.py`: `read_month` over `is_month`
  (`command-line.md` › Form). `arguments.py` declares `report period` in T1.12, with `read_day` for `--week` and
  `read_month` for `--month`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.4: `configuration` — the readers of `[[price]]` and `[[model_provider]]`

**Spec:** `configuration.md` › Format (the two rows; the paragraph on dated values; the paragraph on
`dated_fact_conflict`); `command-line.md` › Form (a decimal; a currency), › Exit codes; `GLOSSARY.md` › Provider
identifier, Price table, Provider table, Row of the person.
**Covers:** behaviours A2a-11, A2a-12, A2a-13; debt —; criteria C6, C9; depends on T0.8, T1.1, D14, D15, D16; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`,
  `src/ai_effort_ledger/configuration/__init__.py`
- Modify tests: `tests/test_configuration.py`, `tests/test_events.py`, `tests/support.py`

**Interfaces:**
- Produces: `PriceRow(NamedTuple): provider: str, model: str, currency: str, first: date, input_length_above: int |
  None, tokens: dict[str, str], requests: dict[str, str], price_factors: dict[str, dict[str, str]], line: int` — `first`
  is the `from` key, a local date (D14); the prices are the decimal texts of the file: per million tokens, per request,
  and the multipliers; `ProviderRow(NamedTuple): model: str, provider: str, first: date, line: int`;
  `PersonConfiguration.prices: tuple[PriceRow, ...] = ()` and `PersonConfiguration.providers: tuple[ProviderRow, ...] =
  ()`, in this order at the end of the NamedTuple, after `warnings` (T1.1; D13); `is_currency(text: str) -> bool`,
  `is_decimal(text: str) -> bool`, and `is_whole_number(text: str) -> bool` (`configuration/forms.py`, in `__all__`):
  three capital letters; digits with a fractional part of any length; and digits alone, one or more.
- Uses: `_entries`, `_leave_out_unnamed` (T1.1), `_day`, `_text` (`configuration/person.py`);
  `dated_fact_conflict` (`configuration`; T0.8); the forms `events.CURRENCY_TEXT` and `events.DECIMAL_TEXT`, which
  `configuration` cannot import (its row of the Modules table): `forms.py` holds a copy, as `writes.py` copies
  `TOOL_CATEGORIES`, and a shared table of the tests pins that the copy and the original accept the same texts. The
  copy is verbatim, `[0-9]` and `[A-Z]`, never the `\d` that the other forms of `forms.py` write, which also matches
  the digits outside ASCII (`events.py` writes `[0-9]`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_configuration.py
def test_price_rows_read_with_their_tables(self) -> None:
    text = (
        "[[price]]\n"
        'provider = "provider-a.example"\n'
        'model = "model-a"\n'
        'currency = "USD"\n'
        "from = 2026-12-01\n"
        "input_length_above = 200000\n"
        'tokens = { input = "4", output = "20.123456789" }\n'
        'requests = { web_search = "0.01" }\n'
        'price_factors = { speed = { fast = "2", standard = "1" } }\n'
    )
    with support.TemporaryFolder() as folder:
        person = _person(folder, _MINIMAL + "\n" + text)
    self.assertEqual(person.prices, (configuration.PriceRow(
        provider="provider-a.example", model="model-a", currency="USD", first=date(2026, 12, 1),
        input_length_above=200000, tokens={"input": "4", "output": "20.123456789"},
        requests={"web_search": "0.01"},
        price_factors={"speed": {"fast": "2", "standard": "1"}}, line=5),))
    self.assertEqual(person.warnings, ())

def test_a_row_written_as_config_add_writes_it_reads_the_same(self) -> None:
    # from = "2026-12-01" and input_length_above = "200000" as basic strings -> the same row (C9)

def test_a_price_row_without_a_table_is_unreadable(self) -> None:
    # no tokens, requests, or price_factors -> ConfigurationUnreadable at the line of the entry

def test_a_price_row_with_a_value_of_a_wrong_form_is_unreadable(self) -> None:
    # D15, D16: currency "usd"; tokens = { input = 4 }; price_factors = { speed = "2" };
    # input_length_above = "200000.5"; requests = { web_search = "x" }; from = "2026-13-01";
    # model = "" -> ConfigurationUnreadable at the line of the entry, for each

def test_provider_rows_read(self) -> None:
    # [[model_provider]] with model "model-a", provider "provider-a.example", from 2026-12-01
    # -> PersonConfiguration.providers ==
    #    (ProviderRow("model-a", "provider-a.example", date(2026, 12, 1), 5),)

def test_two_rows_of_one_key_and_one_start_are_a_dated_fact_conflict(self) -> None:
    # A2a-13: two price rows of one provider, model, and input_length_above from one day
    # -> the two texts; a row with another input_length_above, or another day, is no
    # conflict; two provider rows of one model from one day are one too
```

- `tests/test_configuration.py`: `_LATER_PHASES` gives its `[[price]]` entry `from` and the three tables with
  values that `_price` reads, so that the two tests of the later phases, `test_later_phase_keys_are_accepted` and
  `test_later_phase_entries_give_no_warning` (T1.1), pass with the two readers and still hold no warning; the other
  entries of the text change nothing.

```python
# tests/support.py: two shared tables;
# tests/test_events.py and tests/test_configuration.py read them
CURRENCY_TEXTS = (("USD", True), ("EUR", True), ("usd", False), ("US", False), ("USDX", False))
DECIMAL_TEXTS = (("0", True), ("12.50", True), ("20.123456789", True), (".5", False),
                 ("1e3", False), ("\u0661\u0662", False))   # two Arabic-Indic digits
```

- `tests/test_events.py` and `tests/test_configuration.py`: each text of `CURRENCY_TEXTS` has one verdict in
  `events.CURRENCY_TEXT.fullmatch` and in `configuration.is_currency`; each text of `DECIMAL_TEXTS` has one verdict
  in `events.DECIMAL_TEXT.fullmatch` and in `configuration.is_decimal` (D15: one check for events, `config add`,
  and the reader); the last text holds digits outside ASCII, which no form accepts.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read the two rows.** `person.py`: `_ENTRY_KEYS` gains `price` (`provider`, `model`, `currency`,
  `from`, `input_length_above`, `tokens`, `requests`, `price_factors`) and `model_provider` (`model`, `provider`,
  `from`), and both leave `_LATER_PHASE` and join `_NAMED_KEYS`. `_price` reads `provider` and `model` as non-empty
  text, `currency` by `is_currency`, `from` as a local date, `input_length_above` as a TOML integer or a basic string
  of a whole number, by `is_whole_number` (None when absent), `tokens` and `requests` as inline tables from a text to
  decimal text, and `price_factors` as an inline table of inline tables of decimal text; an entry with none of the
  three tables is unreadable at its line (`configuration.md` › Format; D15, D16). The keys inside the three tables are
  names of token categories, request types, price factors, and their values: never unknown (ADR 0030). `_provider`
  reads `model`, `provider`, and `from`. `forms.py` makes `is_whole_number` here, beside the two copies of the forms
  of `events`: `config add price` (T3.1) checks `--input-length-above` with it, so the command and the reader accept
  the same texts. `dated_fact_conflict` (T0.8) takes the two lists with their keys, the price rows by
  `(provider, model, input_length_above, first)` and the provider rows by `(model, first)`; `cost` (T1.8) stops with
  `DatedFactConflict` on the first pair of one key, before any figure (`command-line.md` › Exit codes).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.4a: `configuration`, `cli` — the reader of `[[work_item_rule]]` and `config add work-item-rule`

**Spec:** `configuration.md` › Layers (the row of the person configuration), › Format (the row `[[work_item_rule]]`;
the first version of each entry), › Matching (a folder, a range of dates), › Writes; `command-line.md` › Configuration
entries (`work-item-rule`), › Commands (`config show`), › JSON documents (`config show`, `config add`);
`GLOSSARY.md` › Work-item rule; ADR 0033.
**Covers:** behaviours —; debt —; criteria C9, C10; depends on T0.7, T0.8, T0.27, T1.1, T1.4, D31; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/writes.py`,
  `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/store_actions.py`
- Modify tests: `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports_output.py`
- Create: `tests/fixtures/expected/en/config-add_work_item_rule.txt`,
  `tests/fixtures/expected/en/config-add_work_item_rule.json`,
  `tests/fixtures/expected/it/config-add_work_item_rule.txt`,
  `tests/fixtures/expected/it/config-add_work_item_rule.json`

**Interfaces:**
- Produces: `WorkItemRule(NamedTuple): work_item: str | None, repository: str | None, folder: str | None,
  branch: str | None, first: date | None, last: date | None, line: int` (`configuration/person.py`, in `__all__`)
  — the conditions of `IdentityRule` with the same names, so the matching of T1.4b takes both; `work_item` None gives
  the branch of the event; `PersonConfiguration.work_item_rules: tuple[WorkItemRule, ...] = ()` at the end of the
  NamedTuple, after `providers` (D13), in the order of the file; `ENTRY_KEYS["work_item_rule"] = ("work_item",
  "repository", "folder", "branch", "from", "to")` (the key it gives first, as `identity_rule` puts `project` first);
  `_CHECKS["work_item_rule"]`, the checks of `_CHECKS["identity_rule"]` with `work_item: _is_text` in place of
  `project`; `_REQUIRED["work_item_rule"] = ()`; `_CONDITION_ENTRIES = ("identity_rule", "work_item_rule")`
  (`cli/store_actions.py`), the entries that need at least one of `_CONDITIONS`.
- Uses: `_entries`, `_optional_text`, `_optional_day`, `_ENTRY_KEYS`, `_NAMED_KEYS`, `ConfigurationUnreadable`
  (`configuration/person.py`); `is_absolute_folder` and the refusal of a reversed range (T0.7); the read after each
  append (T0.8); `_OPTION_KEYS`, `_REQUIRED`, `_CONDITIONS`, `_values`, `_entries` (`cli/store_actions.py`);
  `_ENTRY_NAMES` (`cli/arguments.py`, which follows `ENTRY_KEYS`); the option `--work-item` of `config add`, which
  `arguments.py` on `HEAD` already declares; `_assert_config_add` (`tests/test_reports_output.py`, T0.27).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_configuration.py
_WORK_ITEM_RULES = _MINIMAL + """
[[work_item_rule]]
branch = "feat-*"

[[work_item_rule]]
repository = "example.org/team/product"
branch = "feat-sample"
work_item = "sample"
"""

def test_work_item_rules_read_in_the_order_of_the_file(self) -> None:
    with support.TemporaryFolder() as folder:
        person = _person(folder, _WORK_ITEM_RULES)
    self.assertEqual(person.work_item_rules, (
        configuration.WorkItemRule(None, None, None, "feat-*", None, None, line=5),
        configuration.WorkItemRule("sample", "example.org/team/product", None, "feat-sample",
                                   None, None, line=8)))
    self.assertEqual(person.warnings, ())
    with support.TemporaryFolder() as folder:
        self.assertEqual(_person(folder, _MINIMAL).work_item_rules, ())

def test_a_work_item_rule_without_a_condition_is_unreadable(self) -> None:
    # `work_item = "sample"` alone, and an empty entry -> ConfigurationUnreadable at line 5
    for text in ('[[work_item_rule]]\nwork_item = "sample"\n', "[[work_item_rule]]\n"):
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_bytes((_MINIMAL + "\n" + text).encode("utf-8"))
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 5})

def test_a_work_item_rule_with_a_value_of_a_wrong_form_is_unreadable(self) -> None:
    # as an identity rule (T0.7): work_item = ""; branch = ""; folder = "Work";
    # from = 2026-12-05 with to = 2026-12-01; from = "2026-13-01" -> unreadable at line 5
```

```python
# tests/test_cli.py, TestStoreActions
# test_config_add_each_entry gains the case
#   (["work-item-rule", "--branch", "feat-*"], {"entry": "work_item_rule", "branch": "feat-*"})
# and the person read at the end holds one WorkItemRule with work_item None;
# test_each_entry_that_config_add_writes_reads_back (T0.8) gains the case
#   (["work-item-rule", "--work-item", "sample", "--from", "today"], "work_item_rule")

def test_config_add_work_item_rule_needs_a_condition(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        before = (world.store / PERSON_FILE).read_bytes()
        code, shown, _ = run_action(world, ["config", "add", "work-item-rule", "--work-item",
                                            "sample", "--json"], build_context(world))
        self.assertEqual(code, 2)
        error = json.loads(shown)["error"]
        self.assertEqual(error["code"], "missing_argument")
        self.assertEqual(error["values"]["arguments"],
                         ["--repository | --folder | --branch | --from | --to"])
        self.assertEqual((world.store / PERSON_FILE).read_bytes(), before)

# config add work-item-rule --project alpha --branch x -> conflicting_arguments naming
#   work-item-rule and --project, exit 2 (a rule gives no project: the project of the event)
def test_config_add_work_item_rule_refuses_a_project(self) -> None:

# config show of a person with the two rules of _WORK_ITEM_RULES: two entries
#   {"entry": "work_item_rule", "branch": "feat-*", "layer": "person"} and the one with
#   its three keys, after the category rules; the text shows each with its keys
def test_config_show_lists_the_work_item_rules(self) -> None:
```

```python
    # tests/test_reports_output.py, StoreOutputTests (C10)
    def test_config_add_of_a_work_item_rule(self) -> None:
        self._assert_config_add("config-add_work_item_rule", "work_item_rule",
                                {"branch": "feat-*"}, "work-item-rule", "--branch", "feat-*")
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read the entry and write it** (`configuration.md` › Format, › Matching, › Writes; ADR 0033).
  `person.py`: `work_item_rule` joins `_NAMED_KEYS` (it is no entry of `_LATER_PHASE`: its first version is 0.1.2,
  and T4.1 records it in `FIRST_VERSIONS`); `_ENTRY_KEYS["work_item_rule"]` holds its six keys,
  so the rule of T1.1 leaves any other key of the entry out; `_work_item_rule(entry, path, line) -> WorkItemRule`
  reads the keys as `_identity_rule` reads them, `work_item` with `_optional_text`, and refuses an entry with none of
  the five conditions at its line, as `_identity_rule` does; the checks of T0.7 (an absolute folder, a range in
  order) apply to it as to an identity rule. On the command line: `ENTRY_KEYS`, `_CHECKS`, and `_REQUIRED` gain the
  entry; `_values` checks the conditions for each entry of `_CONDITION_ENTRIES`, so the missing argument names the
  five conditions as one argument, as for an identity rule; the choice `work-item-rule` of `config add` follows from
  `ENTRY_KEYS`; `config show` (`_entries`) lists each work-item rule after the category rules, with the keys it holds,
  `from` and `to` as days, and `layer` `person`. `config show` holds no `work_item_rule_conflict`: a rule conflict
  needs an event (`command-line.md` › Commands). The warning `machine_cannot_read_entry` of this entry comes with T4.2.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. Write the four files
  `config-add_work_item_rule` by hand, as T0.27 writes its twelve: invented names only, the twins of a language with
  the same values.
- [ ] **Step 5: Checkpoint.**

### Task T1.4b: `attribution`, `language` — the work item of a work-item rule; `work_item_rule_conflict`

**Spec:** `configuration.md` › Matching (the paragraph of the work-item rule; "Rule X is more specific than rule Y");
`metrics.md` › Attribution, › Calendar time; `command-line.md` › JSON documents (the row `work_item_rule_conflict`),
› Timesheet; `architecture.md` › Modules (`attribution`); `GLOSSARY.md` › Work-item rule; ADR 0033, ADR 0009.
**Covers:** behaviours —; debt —; criteria C5, C6; depends on T1.4a, D31, D34; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/attribution/rules.py`, `src/ai_effort_ledger/attribution/annotations.py`,
  `src/ai_effort_ledger/language.py`
- Modify tests: `tests/test_attribution.py`, `tests/test_language.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `work_item_of(repository: str | None, folder: str | None, branch: str | None, day: date, rules:
  Sequence[WorkItemRule]) -> tuple[str | None, dict | None]` (`attribution/rules.py`): the work item of the most
  specific matching rule — its `work_item`, or the branch, None when the event has none — and None with no matching
  rule; two matching rules of which neither is more specific give None and the error `{"code":
  "work_item_rule_conflict", "values": {"first": <text>, "second": <text>}}`, which `event_buckets` completes with
  `event`, the event key of one event that they match, as it completes `identity_rule_conflict`; the text of a rule
  is `line <n> (<work_item>)`, or `line <n>` for a rule without `work_item` (D34); `more_specific` and
  `_rule_matches` take an `IdentityRule` or a `WorkItemRule` (the same five conditions); `work_item_rule_conflict`
  joins `CONFIGURATION_ERROR_CODES` (`language.py`), with its texts in English and in Italian, which name `{first}`
  and `{second}`.
- Uses: `WorkItemRule`, `PersonConfiguration.work_item_rules` (T1.4a); `project_of`, `_standout`, `_conflict_pair`
  (`attribution/rules.py`); `_event_buckets`, `_apply_annotations`, `_carried` (`attribution/annotations.py`); the
  split of `CONFIGURATION_ERROR_CODES` in `attribute` (`attribution/split.py`), which puts the code into
  `configuration_errors`.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_attribution.py; `_person` gains `work_item_rules: list[WorkItemRule] | None = None`
def _item_rule(work_item: str | None = None, branch: str | None = None,
               repository: str | None = None, line: int = 4) -> WorkItemRule:
    return WorkItemRule(work_item, repository, None, branch, None, None, line)

class WorkItemRuleTests(unittest.TestCase):
    def test_a_rule_without_work_item_gives_the_branch(self) -> None:
        person = _person(work_item_rules=[_item_rule(branch="feat-*")])
        event = _event("2026-06-15T10:00:00.000Z", "uid-one", repo_hint=_REPO,
                       branch="feat-sample")
        buckets, errors = annotations.event_buckets([event], [], person,
                                                    support.scenario_days())
        self.assertEqual(buckets[events.event_key(event)], (_REPO, "feat-sample"))
        self.assertEqual(errors, [])

    def test_the_most_specific_rule_wins(self) -> None:
        # branch "feat-*" (line 4) and repository _REPO with branch "feat-sample" and
        # work_item "sample" (line 7) -> (_REPO, "sample"); a third rule of branch
        # "feat-sample" alone gives way to the second too

    def test_two_rules_neither_more_specific_are_a_conflict(self) -> None:
        left = _item_rule(branch="feat-*", line=4)
        right = _item_rule(repository=_REPO, line=7)
        event = _event("2026-06-15T10:00:00.000Z", "uid-one", repo_hint=_REPO,
                       branch="feat-sample")
        buckets, errors = annotations.event_buckets(
            [event], [], _person(work_item_rules=[left, right]), support.scenario_days())
        self.assertEqual(buckets[events.event_key(event)], (_REPO, None))
        self.assertEqual(errors, [{"code": "work_item_rule_conflict",
                                   "values": {"first": "line 4", "second": "line 7",
                                              "event": events.event_key(event).to_json()}}])

    def test_no_work_item_without_a_project_or_a_branch(self) -> None:
        # an event with no repository identity, no folder of a rule, and branch
        # "feat-sample" -> (None, None) and no warning; an event with a project and no
        # branch under the rule branch-less `from = 2026-06-01` -> (_REPO, None)

    def test_an_annotation_with_a_work_item_replaces_the_one_of_the_rule(self) -> None:
        # rule branch "feat-*"; a session annotation with work_item "invented-7"
        # -> (_REPO, "invented-7")

    def test_an_annotation_with_a_project_and_no_work_item_removes_it(self) -> None:
        # rule branch "feat-*"; a session annotation with project "acme/declared" alone
        # -> ("acme/declared", None)

    def test_an_annotation_with_labels_alone_keeps_it(self) -> None:
        # rule branch "feat-*"; an annotation built by hand with labels {"team": "a"} alone
        # (the command that writes one comes with T2.3) -> (_REPO, "feat-sample")
```

```python
# tests/test_cli.py: `timesheet show <day> --json` on a world whose session holds the branch
# "feat-sample" and whose person configuration holds [[work_item_rule]] branch = "feat-*"
# -> the proposal holds the human time of the session in the entry of its project and of the
# work item "feat-sample"; without the rule, in the entry of its project with no work item
def test_the_timesheet_proposal_takes_the_work_item_of_a_rule(self) -> None:
```

- `tests/test_language.py::test_codes_are_the_table_of_the_spec`: the new code joins the codes of Phase 2 of
  `command-line.md` › JSON documents, and both languages hold its text.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Give the work item** (`configuration.md` › Matching; `metrics.md` › Attribution; ADR 0033).
  `_event_buckets` calls `work_item_of` for each event of the sessions with the repository identity, folder, branch,
  and day that the event holds or takes from the previous event of its session (`_carried`), and keeps its work item
  only when `project_of` gives a project; a conflict of each pair of rules gives one error, completed with one event,
  as the identity conflicts are (the key of a pair also holds its code). The annotations then apply as on `HEAD`
  (`_apply_annotations`): a work item replaces the one of the rule, a project with no work item removes it, and an
  annotation that gives only labels leaves the bucket as it is. Declared events keep their own project and work item.
  The timesheet proposal and the work days of calendar time (T1.7) read the buckets, so they follow with no change;
  T1.19 computes the scenario by hand. The rules in the report record and in `changed` come with T1.16.
  The whole history of a work item that only a rule gives is T1.6's: `architecture.md` › Data flow makes
  `report period` select, at any instant, "the events of the sessions whose events a work-item rule gives that work
  item", and `event_buckets` attributes those events as it attributes the events of the period.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.5: `metrics` — token usage by model and by token category, for the person and for each bucket

**Spec:** `metrics.md` › Quantities (token usage; the paragraph on the sums of the parts); `architecture.md` ›
Modules (`metrics`, `attribution`); `event-schema.md` › Fields (`model`, `tokens`, `token_parts`).
**Covers:** behaviours A2a-04, A2b-52, A2c-03; debt —; criteria C2; depends on D13; marks —.

**Files:**
- Create: `src/ai_effort_ledger/metrics/usage.py`
- Modify: `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/attribution/split.py`
- Modify tests: `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_scenarios.py`

**Interfaces:**
- Produces: `token_usage(agent_outputs: Sequence[Event]) -> dict[str, dict[str, int]]` and
  `summed_token_usage(tables: Iterable[Mapping[str, Mapping[str, int]]]) -> dict[str, dict[str, int]]`
  (`metrics/usage.py`, in `__all__`): the measured token usage by model and by token category — model, then
  category, then the count — and the sum of such tables; `Attribution.outputs_in(window: Sequence[Span]) ->
  dict[Bucket, list[Event]]`: the agent outputs inside the window, by bucket; `Attribution.token_usage(window:
  Sequence[Span]) -> dict[Bucket, dict[str, dict[str, int]]]`: the measured token usage of each bucket inside
  the window, from `token_usage` on the outputs of `outputs_in`; `Attribution.__init__` gains `agent_outputs:
  Sequence[Event] = ()` as its last parameter (D13), the first that Phase 2 adds: `durations` (T2.7a),
  `declared_buckets` (T2.8), and `labels` (T2.18) follow it, in this order.
- Uses: `Event`, `event_key` (`events`); `Span`, `union`, `instant_ms` (`metrics`); `Bucket`
  (`attribution/annotations.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_metrics.py
def test_token_usage_sums_each_category_by_model(self) -> None:
    def output(model: str, tokens: dict[str, int]) -> events.Event:
        return {"kind": "agent_output", "model": model, "tokens": tokens}

    outputs = [output("model-a", {"input": 10, "output": 4}),
               output("model-a", {"input": 5, "output": 1}),
               output("model-b", {"input": 7})]
    self.assertEqual(metrics.token_usage(outputs),
                     {"model-a": {"input": 15, "output": 5}, "model-b": {"input": 7}})

def test_token_parts_are_not_categories(self) -> None:
    # A2b-52: an output with token_parts = {"output": {"thinking": 3}} counts its `tokens` only

def test_summed_token_usage_adds_the_tables(self) -> None:
    tables = [{"model-a": {"input": 2}}, {"model-a": {"input": 3, "output": 1}}]
    self.assertEqual(metrics.summed_token_usage(tables),
                     {"model-a": {"input": 5, "output": 1}})
```

```python
# tests/test_attribution.py
def test_token_usage_by_bucket_adds_up_to_the_person(self) -> None:
    # A2c-03, criterion 2: two sessions of two projects; three outputs inside the window and
    # one outside it. The tables of the buckets, summed with metrics.summed_token_usage,
    # equal metrics.token_usage(the three outputs); the output outside the window counts
    # nowhere; an output that an annotation gives to a work item counts in its bucket, in
    # its project, and in the person.
```

- `tests/test_scenarios.py::test_advisor_outputs_change_only_the_token_usage_by_model` reads
  `metrics.token_usage` on the agent outputs of the scenario; the helper `_usage_by_model` of the test is deleted.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Sum the outputs.** `metrics/usage.py`: `token_usage` sums the `tokens` of the agent outputs by
  `model` and by token category; `token_parts` are parts of a category, not categories (`event-schema.md` ›
  Fields). `attribution/split.py`: `attribute` gives `Attribution` the agent outputs among the session events;
  `token_usage(window)` takes each output whose instant is inside a span of the window, reads its bucket, and sums
  its table into the table of its bucket. Every output takes one bucket, so the tables of the buckets add up to
  the table of the person (`metrics.md` › Quantities). The declared part joins in T2.8.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.6: `selection` — the whole history of the work items that have an active day in the period

**Spec:** `architecture.md` › Data flow (the paragraph of a report: what `report period` alone also selects, at any
instant: the sessions that a session annotation names, the intervals of an interval annotation, and "the events of
the sessions whose events a work-item rule gives that work item", on `HEAD`), › Local index (no result
depends on the index); `metrics.md` › Calendar time, › Attribution (the identity that an event takes from the
previous event of its session); `configuration.md` › Matching (a branch in a rule is a pattern); `GLOSSARY.md` ›
Event of work, Active day, Timesheet confirmation, Work-item rule; ADR 0033; D35.
**Covers:** behaviours A2c-05; debt —; criteria C1, C5; depends on T0.13, T0.14, T0.16, T1.4a, T1.4b, D9, D10, D35;
marks —.

**Files:**
- Modify: `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`,
  `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/configuration/__init__.py`
- Modify tests: `tests/test_index.py`, `tests/test_selection.py`, `tests/test_configuration.py`

**Interfaces:**
- Produces: `LocalIndex.events_of_kinds(kinds: Sequence[str], *, purges: PurgeSet) -> list[Event]`: the events of
  these kinds at any instant that the purges leave, in the order of their timestamps; `LocalIndex.events_between(
  start: datetime, end: datetime, *, purges: PurgeSet) -> list[Event]`: the events whose `timestamp` is in
  `[start, end)`; `LocalIndex.intervals_between(start, end, *, purges, kinds: Sequence[str] = ("manual_entry",
  "annotation"))`; `History(NamedTuple)`: `annotations`, `session_events`, `carried`, `manual_entries`,
  `declared_usage`, and `confirmations`, each a `list[Event]`, `cancelled: set[EventKey]`, and `newer: bool`: the
  annotations (every live one of the store), the events of the sessions — those that a session annotation of one of
  the work items names and those that a work-item rule selects (Step 4) — and of the intervals of the interval
  annotations of the work items, the manual entries, and the declared usage are the live ones;
  `carried` holds the events before the intervals whose folder, branch, or repository identity an event of an
  interval takes (Step 3); and `confirmations` holds every confirmation of each day that a confirmation naming one
  of the work items covers, retracted or not, with or without the work item, for the chain of `replaces`;
  `newer` is true when a line of a newer schema version is among the rows that the history reads (Step 4);
  `select_history(index: LocalIndex, work_items: Sequence[str], person: PersonConfiguration, *, purges: PurgeSet)
  -> History`.
  For the sessions of a work-item rule (D35): `glob_pattern(pattern: str) -> str` (`configuration/values.py`, in
  `__all__`): the pattern as SQLite `GLOB` reads it — `*` stays the wildcard of both, and a `[` or a `?` of the
  pattern is a literal, written `[[]` and `[?]`; `_BRANCH = "json_extract(event, '$.branch')"` and
  `_LINES_BRANCH_INDEX` (`index.py`): `CREATE INDEX IF NOT EXISTS lines_branch ON lines(_BRANCH) WHERE state =
  'event'` at the update, as the two indexes of T0.13, with `INDEX_FORMAT` 1 (D10);
  `LocalIndex.sessions_of_branches(globs: Sequence[str]) -> set[tuple[str, str]]`: the sessions that hold an event
  whose own branch matches one of the patterns, whatever its agent tool, whatever the purges block, and whatever the
  other conditions of a rule; `LocalIndex.sessions_of_store() -> set[tuple[str, str]]`: every session that holds an
  event of a session (`session_id IS NOT NULL`).
- Uses: `_winning_events`, `session_events`, `confirmations_of` (`index`; T0.14); `_ensure_schema` (`index`; T0.13);
  `newer_in`, `newer_between` (`index`; T0.16); `LocalDays` (`days`); `pattern_matches` (`configuration`);
  `WorkItemRule`, `PersonConfiguration.work_item_rules` (T1.4a); `event_buckets` (T1.4b), in the test; `cancelled`
  (`selection`); `event_key`, `event_order` (`events`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_index.py
def test_events_of_kinds_at_any_instant(self) -> None:
    # manual entries and annotations on three days, one purged, one on a broken line
    # -> the live ones alone, in the order of their timestamps

def test_events_between_holds_its_start_and_leaves_its_end_out(self) -> None:
    # events at 10:00, 10:59:59.999, 11:00 -> events_between(10:00, 11:00) holds the first two

def test_intervals_between_takes_its_kinds(self) -> None:
    # D9: kinds ("manual_entry",) leaves the annotations out; the default is the Phase 1 pair

# beside TestKeyIndex (its _RecordingIndex); BRANCHES = ("feat-sample", "main", "fix-1")
class TestBranchIndex(unittest.TestCase):
    """The whole history of a work item finds the sessions of a work-item rule through the
    index on the branch (D35)."""

    def test_the_query_of_the_branches_reads_the_index_on_the_branch(self) -> None:
        with support.TemporaryFolder() as store_folder:
            # an invented manual entry, whole, beside the 30 sessions: it holds no session
            entry = events.encode_event({**_ledger_event(
                "2026-11-15T09:00:00.000Z", "uid-entry", start="2026-11-15T08:00:00.000Z",
                end="2026-11-15T08:30:00.000Z", manual_mode="additional"),
                "ingested_at": INGESTED})
            _write_segment(store_folder, b"".join(
                _line(f"2026-11-{day:02d}T10:00:00.000Z", f"uid-{day}", INGESTED,
                      tool="example_tool", session_id=f"s-{day}", kind="prompt",
                      branch=BRANCHES[day % 3])
                for day in range(1, 31)) + entry)
            index = _RecordingIndex(store_folder / "index.sqlite")
            index.update(store_folder)
            index.recorder.statements.clear()
            sessions = index.sessions_of_branches(["feat-*"])
            # the rows of EXPLAIN QUERY PLAN of each statement the index ran, as
            # TestPeriodIndexes reads them (T0.13)
            details = [" ".join(str(cell) for cell in row)
                     for statement, parameters in list(index.recorder.statements)
                     if statement.lstrip().upper().startswith("SELECT")
                     for row in index.recorder.execute(
                         "EXPLAIN QUERY PLAN " + statement, parameters).fetchall()]
            self.assertTrue(any("SEARCH" in detail and "lines_branch" in detail
                                for detail in details), details)
            self.assertFalse([detail for detail in details if "SCAN lines" in detail], details)
            self.assertEqual(sessions, {("example_tool", f"s-{day}")
                                        for day in range(1, 31) if day % 3 == 0})
            # a pattern that starts with `*` has no literal prefix: nothing is asserted on its plan
            # `*sample` matches feat-sample alone of the three branches: the same sessions
            self.assertEqual(index.sessions_of_branches(["*sample"]), sessions)
            self.assertEqual(index.sessions_of_store(),
                             {("example_tool", f"s-{day}") for day in range(1, 31)})
            index.close()

    def test_an_older_file_gains_the_index_on_the_branch(self) -> None:
        # as test_an_older_file_gains_the_index_on_the_key reads it: the index dropped by hand,
        # the next update reads no line, the index is back, the query gives the same sessions
```

```python
# tests/test_selection.py
def test_the_history_of_a_work_item_comes_from_the_whole_store(self) -> None:
    # C5, by hand: sessions on days one, two, and three. An interval annotation over days one
    # and two names work item "T-14"; a session annotation names it on session three; a manual
    # entry of day one holds it; a second manual entry holds it and is retracted; one event of
    # session two is purged; a fourth session has no annotation of T-14: a session annotation
    # with a project alone names it, and an interval annotation of the work item T-15 covers it.
    # -> history.session_events: every event of sessions one, two, and three, less the purged
    #    event, in the order of the stream; history.manual_entries: the first entry alone;
    #    history.annotations: the four annotations, every live one of the store; the fourth
    #    session gives no event.

def test_the_confirmations_and_the_declared_usage_of_the_work_item_join(self) -> None:
    # a confirmation of a day whose entries hold the work item, a later confirmation of that
    # day whose entries hold it not, a retracted confirmation of that day, a confirmation of
    # another day without it, and a declared usage that holds it -> history.confirmations
    # holds the three confirmations of the first day, retracted or not, and no other;
    # history.declared_usage holds the declared usage alone

def test_an_event_of_an_interval_takes_the_identity_in_effect_before_it(self) -> None:
    # a session whose events after its first hold no folder, branch, or repository identity
    # of their own; an interval annotation starts after the first event -> history.carried
    # holds that event alone; event_buckets on history.carried and the events of the
    # interval gives them the project that the whole session gives

# the tests of D35; `_person(rules)` is a PersonConfiguration with the time zone and the day
# start of support.scenario_days() and `work_item_rules=rules`, as the `_person` of
# tests/test_attribution.py builds one;
# `event_buckets` is `attribution.annotations.event_buckets`
_RULE = WorkItemRule(None, None, None, "feat-*", None, None, 4)

def test_the_whole_history_of_a_work_item_that_only_a_rule_gives(self) -> None:
    # D35, C5: sessions on the branch feat-sample on 2026-11-10, 12, and 14, each of two
    # events whose second holds no branch of its own, and a session on main on 2026-11-15.
    # The rule gives the work item feat-sample, whose active day is 2026-11-12, the day of
    # the report.
    # -> history.session_events holds the six events of the three sessions; the bucket
    #    (example.org/team/product, feat-sample) holds the day 2026-11-10, before the day
    #    of the report: the calendar time of the period starts there
    with support.TemporaryFolder() as store_folder:
        sessions = [event for day in (10, 12, 14) for event in (
            _event(f"2026-11-{day:02d}T10:00:00.000Z", f"uid-{day}-a", session_id=f"s-{day}",
                   repo_hint="example.org/team/product", branch="feat-sample"),
            _event(f"2026-11-{day:02d}T10:05:00.000Z", f"uid-{day}-b", session_id=f"s-{day}"))]
        sessions.append(_event("2026-11-15T10:00:00.000Z", "uid-15", session_id="s-15",
                               repo_hint="example.org/team/product", branch="main"))
        _write(store_folder, sessions)
        index = LocalIndex(store_folder / "index.sqlite")
        try:
            index.update(store_folder)
            history = select_history(index, ["feat-sample"], _person([_RULE]),
                                     purges=store.PurgeSet.from_events([]))
        finally:
            index.close()
    self.assertEqual({one["event_uid"] for one in history.session_events},
                     {f"uid-{day}-{part}" for day in (10, 12, 14) for part in "ab"})
    local = support.scenario_days()
    buckets, errors = event_buckets(history.session_events, [], _person([_RULE]), local)
    self.assertEqual(errors, [])
    days_of_item = {local.local_day(events.parse_instant(one["timestamp"]))
                    for one in history.session_events
                    if buckets[events.event_key(one)]
                    == ("example.org/team/product", "feat-sample")}
    self.assertEqual(days_of_item, {date(2026, 11, 10), date(2026, 11, 12), date(2026, 11, 14)})

def test_a_rule_with_a_work_item_selects_by_its_pattern(self) -> None:
    # WorkItemRule("sample", None, None, "feat-*", None, None, 7): for the work item "sample"
    # the three sessions of the branch, and not the session on main

def test_a_rule_without_a_work_item_selects_its_branch_alone(self) -> None:
    # _RULE: for "feat-sample" the sessions on feat-sample alone; a session on "feat-other",
    # which the pattern matches too, gives no event of the history

def test_a_rule_that_no_branch_narrows_selects_every_session(self) -> None:
    # a rule with work_item "sample", a repository, and no branch names every session, the
    # session on main too; a rule with work_item "sample" and the pattern "*-sample" gives
    # the three sessions

def test_newer_is_true_for_a_newer_line_that_the_history_reads(self) -> None:
    # T0.16, the report of 2026-11-12: the three sessions of the branch feat-sample, on
    # 2026-11-10, 12, and 14, alone give newer False. A manual entry of 2026-09-10 with a
    # newer schema version, far from the period and in no session that the history reads,
    # is a row of the read by kind -> newer True. A line of a newer schema version inside
    # the interval of an interval annotation of the work item feat-sample, from
    # 2026-11-02 to 2026-11-04, in no session that the history reads, is a row of the read
    # of the interval -> newer True
    newer = {"schema_version": events.SCHEMA_VERSION + 1}
    sessions = [_event(f"2026-11-{day:02d}T10:00:00.000Z", f"uid-{day}", session_id=f"s-{day}",
                       repo_hint="example.org/team/product", branch="feat-sample")
                for day in (10, 12, 14)]
    annotation = _declared("2026-11-01T09:00:00.000Z", "uid-interval", kind="annotation",
                           work_item="feat-sample", start="2026-11-02T10:00:00.000Z",
                           end="2026-11-04T10:00:00.000Z")
    inside = _event("2026-11-03T10:00:00.000Z", "uid-inside", session_id="s-other",
                    kind="invented_kind", **newer)
    entry = _declared("2026-09-10T09:00:00.000Z", "uid-entry", start="2026-09-10T08:00:00.000Z",
                      end="2026-09-10T08:30:00.000Z", manual_mode="additional", **newer)
    cases = {"alone": ([], False), "read by kind": ([entry], True),
             "read of the interval": ([annotation, inside], True)}
    for name, (added, expected) in cases.items():
        with self.subTest(name):
            with support.TemporaryFolder() as store_folder:
                _write(store_folder, sessions + added)
                index = LocalIndex(store_folder / "index.sqlite")
                try:
                    index.update(store_folder)
                    history = select_history(index, ["feat-sample"], _person([_RULE]),
                                             purges=store.PurgeSet.from_events([]))
                finally:
                    index.close()
            self.assertEqual(history.newer, expected)
```

```python
# tests/test_configuration.py
def test_a_pattern_and_its_glob_match_the_same_texts(self) -> None:
    # in SQLite, "? GLOB ?" with glob_pattern(pattern) agrees with pattern_matches on the
    # patterns "*", "feat-*", "feat-[x]*", "feat-?y*", "FEAT-*" and the texts "feat-x1",
    # "feat-[x]1", "feat-?y1", "feat-", "Feat-x1", and ""
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read by kind.** `index.py`: three thin queries over `_winning_events` — `events_of_kinds`,
  `events_between`, and the `kinds` of `intervals_between` — on the index of `kind` that T0.13 keeps; no new column and
  no new index format (D9). `selection.py`: `select_history` reads the annotations and the retractions by kind; the live
  session annotations whose `work_item` is one of `work_items` name the sessions (`annotates`), which give
  `session_events` through `index.session_events`, and the live interval annotations whose `work_item` is one of them
  give the events of their intervals through `index.events_between` (`architecture.md` › Data flow);
  `History.annotations` keeps every live annotation of the store, because `event_buckets` resolves an event with every
  annotation that covers it (`metrics.md` › Attribution); the manual entries, the declared usage, and the timesheet
  confirmations by kind are filtered in Python on their `work_item` — a confirmation on the work items of its `entries`,
  retracted or not; `confirmations` then holds every confirmation of the days that those confirmations name, through
  `index.confirmations_of` (T0.14), because the latest confirmation of a day gives the timesheet entries of the day
  whether or not it holds the work item (`GLOSSARY.md` › Timesheet confirmation); every other event that a retraction
  cancels is left out, and `cancelled` holds their keys (`architecture.md` › Data flow). An event of an interval that
  holds no folder, branch, or repository identity of its own takes those of the previous event of its session
  (`metrics.md` › Attribution), and that event can lie before the interval: for each session whose first event in the
  interval lacks one of the three, `select_history` reads the session through `index.session_events`, and `carried`
  holds, for each of the three that it lacks, the latest live event of the session before the start of the interval that
  holds it; `event_buckets` takes `carried` before the events (T1.13), and no figure counts a carried event as an event
  of work. Only `report period` calls it, with the work items of the active buckets of the period and of every
  work-item row of its document (T1.7, T1.13).
- [ ] **Step 4: Find the sessions of a work-item rule (D35, `DEFAULT`).** The table `lines` holds no column of the
  branch: an event holds it in its JSON, and only when it is its own; an event without its own branch takes that of the
  previous event of its session (`metrics.md` › Attribution). `index.py` creates the SQL index `lines_branch` on
  `_BRANCH`, partial on `state = 'event'`, as T0.13 creates its two (D10): `INDEX_FORMAT` stays 1; an index that the
  same version of the ledger built before gains it at its next update, which reads no line — SQLite builds it over the
  rows the table holds, once — and nothing in it stays empty until `index rebuild`, as the columns of T0.16 do in an
  older index (R1-F11): an index holds no row, and no result depends on it (`architecture.md` › Local index).
  `sessions_of_branches(globs)` runs one statement for each pattern, `SELECT DISTINCT tool, session_id FROM lines`
  `WHERE state = 'event' AND _BRANCH >= ? AND _BRANCH < ? AND _BRANCH GLOB ?`. The statement keeps `state = 'event'`,
  without which the partial index is not read. The literal prefix of the pattern, the part before its first `*`, `?`, or
  `[`, is asked as a range on the expression, and the pattern is the filter `GLOB ?` on the rows that the range gives; a
  pattern with no literal prefix runs without the two bounds of the range. The range is a SEARCH on `lines_branch` on
  every build of SQLite, and `GLOB ?` alone is one on the recent builds only; the plan names no minimum build, so the
  test asserts a SEARCH for a pattern with a prefix and nothing on the plan of a pattern that starts with `*`. No JSON
  is parsed in Python. `sessions_of_store()` runs `SELECT DISTINCT tool, session_id FROM lines WHERE state = 'event' AND
  session_id IS NOT NULL`: a declared event holds no session, and a pair `(None, None)` would bring every declared event
  of the store into `session_events`. In `selection.py`, `select_history` takes the person and, for each work item of
  the period, reads each rule that can give it. A rule with `work_item` equal to it gives its work item to every event
  its conditions match: its branch pattern selects, and with no branch condition it names every session of the store. A
  rule without `work_item` gives the branch itself: when its pattern matches the work item, the sessions that hold that
  branch alone are selected. The events of the sessions join `session_events`, at any instant, through
  `index.session_events`; the queries of the history share the rows they decoded inside one read transaction, as
  `sessions_and_events` does on `HEAD`. `History.newer` is true when one of the two questions of T0.16 (`newer_in`,
  `newer_between`) is true for a row that the history reads, as T2.14 does: `newer_in` with the identifiers of the
  sessions that it reads and `kinds=None`; `newer_in` with `sessions=None` and the kinds of each read by kind — the
  annotations and the retractions, then the manual entries, the declared usage, and the timesheet confirmations; and
  `newer_between` with the bounds of each interval that it reads and the names of the local days of that interval, from
  the local day of its start to the local day of its last instant before its end, because a line left out matches by its
  `day` too (T0.16); `select_history` builds the local days from the person, `days.LocalDays(person.time_zones,
  person.day_starts)`, as the actions do. A newer line among the rows that the history reads gives
  `newer_schema_version` once in the report (T0.16, T1.13). The selection over-selects on purpose, by session and by
  branch alone: attribution (`event_buckets`, T1.4b) gives each event its work item with the day and the other
  conditions of its rule, and an event that holds no branch of its own takes that of the event before it. Not chosen: a
  column of the branch, which stores what the event already holds and makes `INDEX_FORMAT` 2, so that every index is
  built again from its segments (`architecture.md` › Local index; D9 and D10 kept away from it); a scan that calls
  `json_extract` on every row of the store at each report. The benchmark guards it (criterion 1): the person
  configuration of the probe holds a work-item rule that selects every invented session for one work item (T1.7a), the
  widest selection; the time of `report period --month` on the store of one year is read by hand at T1.14 Step 5 and at
  G5 (T5.4): under 30 seconds.
- [ ] **Step 5: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 6: Checkpoint.**

### Task T1.7: `declared` — calendar time, active days, first and last day of each work item

**Spec:** `metrics.md` › Calendar time; `architecture.md` › Modules (`declared`); `GLOSSARY.md` › Calendar time,
Event of work, Active day.
**Covers:** behaviours A2a-03, A2c-04; debt —; criteria C5; depends on T1.6; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/declared.py`
- Modify tests: `tests/test_declared.py`, `tests/test_scenarios.py`

**Interfaces:**
- Produces: `CalendarTime(NamedTuple): first_day: date, last_day: date, active_days: int` and `EVENTS_OF_WORK:
  frozenset[str]` (`declared`, in `__all__`): the kinds of the events of a session that record work;
  `work_days(session_events: Sequence[Event], buckets: Mapping[EventKey, Bucket], local: LocalDays,
  headless_prompts: bool) -> dict[Bucket, set[date]]`: the local days that hold an event of work of each work item
  among the events of the sessions; `entry_work_days(manual_entries: Sequence[Event], confirmations: Sequence[Event],
  cancelled: set[EventKey], declared_usage: Sequence[Event], local: LocalDays) -> dict[Bucket, set[date]]`: the
  local days of the interval of each manual entry, the day of each timesheet entry of the latest confirmation of a
  day that is not retracted, and the days of the declared usage (T2.7); `calendar_time(days: Mapping[Bucket,
  Iterable[date]]) -> dict[Bucket, CalendarTime]`; `active_buckets(days_of_work: Mapping[Bucket, Iterable[date]],
  first: date, last: date) -> list[Bucket]`: the buckets with a work item that hold a day of work in `[first, last]`,
  in the order of `(project, work_item)`; the days of work of a period are `work_days` merged with `entry_work_days`.
- Uses: `human_signals` (`metrics`); `event_key`, `parse_instant` (`events`); `LocalDays` (`days`); `Bucket`;
  `latest_confirmation` (`declared`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_declared.py
def test_calendar_time_counts_the_days_from_the_first_to_the_last(self) -> None:
    days = {("project-a", "T-14"): {date(2026, 11, 20), date(2026, 11, 23)}}
    self.assertEqual(declared.calendar_time(days),
                     {("project-a", "T-14"): declared.CalendarTime(
                         date(2026, 11, 20), date(2026, 11, 23), 2)})

def test_work_days_come_from_the_events_of_work_alone(self) -> None:
    # A2c-04, C5, by hand: a prompt, a tool call, an agent output, a decision request, and a
    # decision on two local days; a notification and a session end give no day; a headless
    # prompt gives a day only when the report counts it as a human signal

def test_manual_entries_count_by_the_days_of_their_interval(self) -> None:
    # C5: an entry from 2026-11-20T23:00 to 2026-11-21T01:00 local gives the two days; a
    # retracted entry gives none; the timesheet entries of the latest confirmation of a
    # declared day give that day; the entries of a confirmation that a later one replaces
    # give none

def test_a_later_confirmation_without_the_work_item_gives_the_work_item_no_day(self) -> None:
    # two confirmations of one declared day, neither retracted: the earlier holds the work
    # item in its entries, the later holds it not -> entry_work_days gives the work item no
    # day for it; the bucket that an entry of the later confirmation names has that day

def test_the_active_buckets_hold_a_day_of_work_in_the_period(self) -> None:
    # GLOSSARY.md › Event of work: a work item whose only event of work in the period is a
    # lone tool call, and a work item that only a declared usage with a cost alone names (an
    # invented event built by hand), each give an active bucket; a span of human time that
    # starts the day before the period and crosses its first midnight with no event after
    # it gives its work item none; a bucket with no work item is never one; the buckets
    # come in the order of (project, work_item)
```

```python
# tests/test_scenarios.py
def test_calendar_time_across_a_change_of_time_zone(self) -> None:
    # C5: the person moves from Europe/Rome to America/New_York at 2026-11-20T20:00Z. Work
    # on 2026-11-18 and an event at 2026-11-21T03:30Z: that event is on 2026-11-21 in Rome
    # and on 2026-11-20 in New York, so the calendar time runs from 2026-11-18 to
    # 2026-11-20, three days, and four without the move.
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Count the local days.** `EVENTS_OF_WORK` names the kinds of a session that record work: a human
  signal, an agent output, a tool call, a tool result, a decision request, and a decision; a notification, a
  session start, and a session end record none (`GLOSSARY.md` › Event of work). `work_days` takes the human signals
  that `human_signals` counts — a headless prompt only when the report counts it — and the events of the other
  kinds, reads the bucket of each, and gives the local day of its instant. `entry_work_days` gives a manual entry
  every local day that its interval touches, a timesheet entry the day of the latest confirmation of its day that
  is not retracted — among every confirmation of the day that `History.confirmations` holds (T1.6), also the ones
  that do not hold the work item — and a declared usage the days of its interval or of its timestamp (`metrics.md`
  › Calendar time). `calendar_time` gives the first day, the last day, and the count of the days.
  `active_buckets` keeps each bucket with a work item that holds a day of `days_of_work` from `first` to `last`:
  an event of work, a manual entry, a timesheet entry, or a declared usage makes a day of work, and a span of time
  alone does not, so a span that crosses midnight from a day before the period makes no active bucket
  (`GLOSSARY.md` › Event of work, Active day; `metrics.md` › Calendar time).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.7a: `metrics` — the speed task: one order of the stream by report, no idle-gap figures in a period

The task that D11 adds to M1, before the cost tasks. Its number moves no other number.

**Spec:** `product.md` › Phase 2 (criterion 1); `architecture.md` › Tests (the benchmark); `command-line.md` ›
Reports (`report period` shows no human time at idle gaps); `metrics.md` › Uncertainty.
**Covers:** behaviours —; debt —; criteria C1; depends on T0.0a, T1.5, T1.6, T1.7, D11, D23, D37; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/metrics/human.py`, `src/ai_effort_ledger/metrics/agent.py`,
  `src/ai_effort_ledger/metrics/classes.py`, `src/ai_effort_ledger/attribution/annotations.py`,
  `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/declared.py`,
  `src/ai_effort_ledger/cli/figures.py`, `tests/benchmark.py`
- Modify: `docs/spec/product.md` (› Phase 2, criterion 1), `docs/spec/architecture.md` (› Tests): the sentences of
  D37 (Step 5a)
- Modify tests: `tests/test_declared.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `figures_of_days(context, store_folder, person, parameters, first, last, *, idle_gaps: bool = True)
  -> Figures` and `day_figures(day, attribution, stream, confirmations, cancelled, days, parameters, *, idle_gaps:
  bool = True) -> DayFigures`: with `idle_gaps=False` the timesheet of a measured day holds
  `human_time_at_idle_gaps = None`, as a declared day does; `compute_metrics(session_events, manual_entries,
  parameters, *, stream: Stream | None = None) -> Metrics`, `turns(events, stale_limit, *, stream: Stream | None
  = None) -> list[Turn]`, `attribute(session_events, annotations, manual_entries, metrics, person, days,
  confirmations=(), *, stream: Stream | None = None) -> Attribution`, and `event_buckets(session_events,
  annotations, person, days, *, stream: Stream | None = None)`: a `stream` given is already in the order of the
  stream, and the function orders the events of the sessions no more;
  `benchmark.prepare_store(root: Path, days: int, sessions: int, lines: int) -> PreparedStore`
  (`tests/benchmark.py`): everything that lies outside every time — the invented native logs of `days` days,
  the `Context`, the two configurations, and the store folder; `PreparedStore(NamedTuple): context: cli.Context,
  lines: int, first: datetime, last: datetime` holds the context, the count of the lines written (which `_probe`
  prints), and the first and the last instant of the logs; `prepare_store` builds the `Context` first and passes
  `context.now` to `write_native_logs(folder, days, sessions, lines, now)`, so one clock gives the instants of the
  logs and the days of the commands; the option `--days <n>` of the script gives `days`
  (30 by default, the store of today; D23: one builder, a size option), and a store of more than 30 days holds
  one work item annotated over its whole period by one interval annotation, written through `declared add
  annotation`; `_probe` calls it before the timed commands. Every store also holds one work-item rule, written
  through `config add work-item-rule`, with `branch = "main"`, the branch of every invented session; on a store of
  more than 30 days the rule takes also `work_item = <the annotated work item>`, because the annotation gives
  every event that work item and wins over a rule without `work_item`. So the whole history of a work item holds
  every session on every store, the widest selection (D35; T1.6).
- Uses: `Stream`, `stream_of` (`metrics`); `_context`, `_timed`, `write_native_logs` (`tests/benchmark.py`);
  `cli.main`, `declared_add_annotation` (T0.0a).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_declared.py
def test_day_figures_without_the_idle_gaps(self) -> None:
    # D11: idle_gaps=False -> timesheet.human_time_at_idle_gaps is None on a measured day;
    # every other figure equals the one of the call without the keyword
```

```python
# tests/test_cli.py
def test_the_figures_of_a_period_without_the_idle_gaps_equal_the_others(self) -> None:
    # two calls of figures_of_days on one store, with and without idle gaps: the same
    # figures, and human_time_at_idle_gaps None on every day without them
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Order once, and skip what a period does not show.** `figures_of_days` builds the stream of the
  session events once, before `compute_metrics`, and gives it to `compute_metrics`, `attribute`, and
  `event_buckets`; they and their helpers read `stream.events` and order the events of the sessions no more; a
  function called alone still orders what it receives, so the tests of the modules change nothing. `day_figures`
  computes the human time at idle gaps only when `idle_gaps` is true (`command-line.md` › Reports;
  `metrics.md` › Uncertainty). `tests/benchmark.py`: `_probe` builds its store through
  `prepare_store(root, days, sessions, lines)`, what it did itself before the timed commands, and times commands
  through `cli.main` only, as `architecture.md` › Tests says; it gains no line for the pipeline of
  `report period`, which has no command before T1.13. So the store of one year exists from this task. No test of
  the suite runs the probe or its builder; `tests/test_benchmark.py` (T5.4) runs the builders at a tiny size.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Measure by hand.** The measurement of this task — the one that times the pipeline outside
  `cli.main` — is a SCRATCH SCRIPT of the implementer, outside the repository, and it stays there: it imports
  the package and the builders of `tests/benchmark.py`, builds a store with `prepare_store`, runs the first
  ingestion through `cli.main`, and times the figures of one month through `figures_of_days(...,
  idle_gaps=False)`. Run it on the store of 30 days, then on the store of one year (`days = 365`), and read the
  time of the figures of the month. The budget is a ratio of the month time that the implementer measures at the
  start of the task on the store of one year: the two gains the measurement names — the idle-gap figures that
  `report period` does not show and the stream ordered again and again — bring it to about half, so that the
  month and the read of the outputs of a year stay under the 30 s of criterion 1 with the division still to come
  (D11; `product.md` › Phase 2). When the run shows less, order the next place the measurement names before the task
  closes. The seconds go to the report of the implementer, never to the repository; the dated note of the
  benchmark is T6.1.
- [ ] **Step 5a: Write the sentences of D37** in `product.md` › Phase 2 (criterion 1) and `architecture.md` › Tests,
  which list what the store of the benchmark holds and name no work-item rule: the store of one year holds also one
  work-item rule with the work item of the annotation that every session matches, so that the whole history of
  that work item holds every session, the widest selection (ADR 0033; D35). In criterion 1, after "one work item
  annotated over the whole year" comes "a work-item rule with that work item that every session matches"; in ›
  Tests, after "one annotation of a work item over the whole year" comes "a work-item rule with that work item that
  every session matches". The owner confirms D37 with the plan.
- [ ] **Step 6: Checkpoint.**

### Task T1.8: `cost` — the module, and the layered provider table

**Spec:** `metrics.md` › Cost (the provider of a model); `configuration.md` › Format (the provider table;
`dated_fact_conflict`); `architecture.md` › Modules, › Tests; `command-line.md` › JSON documents
(`model_without_provider`); ADR 0007.
**Covers:** behaviours A2a-05, A2b-38, A2c-01; debt —; criteria C6; depends on T0.8, T1.4, D14, D25; marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`, `tests/test_cost.py`
- Modify: `src/ai_effort_ledger/language.py`, `docs/spec/metrics.md` (the sentence of D14 in › Cost)
- Modify tests: `tests/test_language.py`

**Interfaces:**
- Produces: the package `cost`, between `declared` and `reports` in the build order; `cost/__init__.py` imports the
  four modules of its row on its first day — `Event` of `events`, `PersonConfiguration`, `PriceRow`, and
  `ProviderRow` of `configuration`, `LocalDays` of `days`, and `Bucket` of `declared`, which the figures by bucket
  of T1.10 read (D25) — so the static check accepts the row from this task on. `ProviderTable(person:
  PersonConfiguration, shipped: Sequence[ProviderRow] = ())` (`cost/tables.py`, in `__all__`) with
  `provider_of(self, model: str, day: date) -> str | None` and `models_without_provider(self, used: Mapping[str,
  Iterable[date]]) -> list[dict]`: for each model identifier that has no provider on a day of its use, one value
  `{"code": "model_without_provider", "values": {"model": <identifier>}}`, in the order of the identifiers as text.
- Uses: `ProviderRow` (`configuration`, T1.4); `dated_fact_conflict`, `DatedFactConflict` (`configuration`, T0.8);
  `Bucket` (`declared`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; a person configuration built by hand, invented
  identifiers; the shipped rows are invented too, A2c-10):

```python
def _person(providers: Sequence[configuration.ProviderRow]) -> configuration.PersonConfiguration:
    return configuration.PersonConfiguration(
        time_zones=[], day_starts=[], projects=[], work_items=[], identity_rules=[],
        category_rules=[], preferred_remotes=[], settle_time=14400, report={},
        providers=tuple(providers))

def test_the_provider_of_a_model_comes_from_its_exact_identifier(self) -> None:
    person = _person([configuration.ProviderRow("model-a", "provider-a.example",
                                                date(2026, 12, 1), 5)])
    shipped = (configuration.ProviderRow("model-a", "provider-b.example", date(2026, 1, 1), 0),)
    table = cost.ProviderTable(person, shipped)
    self.assertEqual(table.provider_of("model-a", date(2026, 6, 1)), "provider-b.example")
    self.assertEqual(table.provider_of("model-a", date(2026, 12, 1)), "provider-a.example")
    self.assertIsNone(table.provider_of("model-a", date(2025, 6, 1)))
    self.assertIsNone(table.provider_of("Model-A", date(2026, 6, 1)))
    self.assertIsNone(table.provider_of("model-b", date(2026, 6, 1)))

def test_a_model_served_by_two_providers_in_two_periods(self) -> None:
    # A2a-05: two rows of the person, from 2026-01-01 and from 2026-06-01 -> each on its days

def test_the_shipped_row_applies_again_outside_the_row_of_the_person(self) -> None:
    # a row of the person from 2026-06-01 over a shipped row from 2026-01-01 -> provider-b.example
    # in May

def test_each_model_identifier_in_use_with_no_provider_is_named_once(self) -> None:
    # A2b-38: model-b on two days without a provider, model-c on one day, model-a with one
    # -> two values, model-b and model-c

def test_two_provider_rows_of_one_model_from_one_day_stop(self) -> None:
    # A2a-13: DatedFactConflict; values {"first", "second"} name the two rows
```

- `tests/test_language.py`: `model_without_provider` in the hand list of `test_codes_are_the_table_of_the_spec`;
  both texts name `model`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Lay the two lists.** First the sentence of D14 in `metrics.md` › Cost, and it covers both tables:
  "the price table valid on its date" (the sentence that begins "List-price cost uses the token usage", and the
  sentence of the threshold of input length) is the price table valid on the local day of the output, and "The
  provider of a model comes from the provider table" means the provider table valid on that local day, as the
  `from` of a row is a local date and cost sources use the local day. Then: `cost/tables.py`: for each model
  identifier the table holds two dated lists, the rows of the person and the shipped rows, each in the order of its
  first day, a row valid from its first day to the day before the next one of its list; `provider_of` gives the
  provider of the row of the person valid on the day, else of the shipped row, else None, and compares the
  identifier in its exact form (`metrics.md` › Cost; `configuration.md` › Format). The constructor stops with
  `DatedFactConflict` on two rows of the person that share a model and a first day (T1.4).
  `models_without_provider` names each model identifier in use that has no provider on a day of its use
  (`command-line.md` › JSON documents). `language.py` holds the code and its two texts; the exit code 3 of the
  code joins in T1.10.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`, which from this task
  on reads the row of `cost` (`architecture.md` › Tests).
- [ ] **Step 5: Checkpoint.**

### Task T1.9: `cost` — the layered price table and the list-price cost of an agent output

**Spec:** `metrics.md` › Cost (the price table; the list-price cost; the threshold of input length); `configuration.md`
› Format (the row `[[price]]`; the layers of the price table); `GLOSSARY.md` › Price table, Price multiplier, Input
length; ADR 0028; `cost-precision-2026-11.md` › The JSON document.
**Covers:** behaviours A2a-06, A2a-07, A2a-08, A2c-08; debt Q-50, Q-52; criteria C5; depends on T1.8; marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/list_price.py`
- Modify: `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/language.py`
- Modify tests: `tests/test_cost.py`, `tests/test_language.py`

**Interfaces:**
- Produces (`cost/list_price.py`, in `__all__`): `PriceTable(person: PersonConfiguration, shipped: Sequence[PriceRow]
  = ())` with `row_of(self, provider: str, model: str, day: date, input_length: int) -> ValidRow | None`: the row
  valid on the day, after the layers and the threshold; `ValidRow(NamedTuple): currency: str, tokens:
  Mapping[str, str], requests: Mapping[str, str], price_factors: Mapping[str, Mapping[str, str]]`, the prices as
  the decimal texts of the rows; `input_length(output: Event) -> int`; `list_price_cost(output: Event, row:
  ValidRow) -> Priced(cost: Decimal | None, unpriced: tuple[str, ...])`, where `unpriced` names each token
  category, request type, and price-factor value that has no price, and is empty when the cost is known;
  `list_price_costs(agent_outputs: Sequence[Event], prices: PriceTable, providers: ProviderTable, local:
  LocalDays) -> OutputCosts(costs: dict[EventKey, OutputCost], warnings: list[dict])`, with
  `OutputCost(NamedTuple): model: str, currency: str | None, cost: Decimal | None` — no currency and no cost
  when no row applies to the output; `warnings` holds one value
  `{"code": "model_without_price", "values": {"model": <identifier>, "unpriced": [<names>]}}` for each model in
  use with an output whose cost is unknown for a missing price, and the values of `models_without_provider` (T1.8)
  on the local days of the outputs: both codes.
- Uses: `PriceRow`, `dated_fact_conflict` (`configuration`); `ProviderTable` (T1.8); `event_key`, `parse_instant`
  (`events`); `LocalDays.local_day` (`days`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; invented rows, A2c-10):

```python
def test_the_list_price_cost_of_an_output(self) -> None:
    # C5, by hand (A2a-07): tokens input 1,000,000 at "4" and output 500,000 at "20" give
    # 4 + 10; two price factors of multiplier "2" and "1" multiply the token prices: 28;
    # three web searches at "0.01" add 0.03, not multiplied. -> Decimal("28.03")
    row = cost.ValidRow("USD", {"input": "4", "output": "20"}, {"web_search": "0.01"},
                        {"speed": {"fast": "2", "standard": "1"},
                         "service_tier": {"standard": "1"}})
    output = {"kind": "agent_output", "model": "model-a", "event_uid": "uid-1",
              "timestamp": "2026-12-02T10:00:00.000Z",
              "tokens": {"input": 1000000, "output": 500000},
              "requests": {"web_search": 3},
              "price_factors": {"speed": "fast", "service_tier": "standard"}}
    self.assertEqual(cost.list_price_cost(output, row),
                     cost.Priced(Decimal("28.03"), ()))

def test_a_price_factor_of_empty_text_counts_as_absent(self) -> None:
def test_a_value_of_a_price_factor_without_a_multiplier_has_no_price(self) -> None:
    # ADR 0028: speed = "turbo" over a row that prices fast and standard -> cost None,
    # unpriced ("speed=turbo",); the multipliers of the other factors do not rescue it
def test_a_token_category_with_a_count_of_zero_needs_no_price(self) -> None:
    # Q-50: tokens {"input": 100, "output": 0} over a row that prices input -> a cost, no name
def test_a_category_with_a_count_above_zero_and_no_price_is_unknown(self) -> None:
    # A2a-09: tokens {"input": 100, "cache_read": 10} over the same row -> None, ("cache_read",)
def test_the_input_length_picks_the_row_with_the_highest_threshold(self) -> None:
    # A2a-08: input 150,000 + cache_read 60,000 + cache_write_5m 20,000 = 230,000; rows of the
    # person above 200,000 and above 100,000 -> the first; an input length of 200,000 takes the
    # row without a threshold, because "above" leaves the equal length out
def test_a_row_with_a_threshold_prices_alone(self) -> None:
    # the row above 200,000 prices input only; the output has output tokens -> None, although
    # the row without a threshold prices output
def test_the_row_of_the_person_wins_while_valid_in_the_currency_of_the_shipped_row(self) -> None:
    # A2a-06: the person prices output "22" from 2026-12-01 in USD over a shipped row of
    # input "4" and output "20": in December input "4" and output "22"; in November output "20"
def test_a_row_of_the_person_in_another_currency_replaces_the_shipped_row(self) -> None:
def test_each_model_with_something_unpriced_is_named_once_with_what_has_no_price(self) -> None:
    # Q-52: three outputs of model-a without the prices of output, cache_write_1h, and
    # cache_read -> one value: model "model-a", unpriced ["cache_read", "cache_write_1h",
    # "output"], in the order of the texts in Unicode code points
def test_an_output_before_the_first_shipped_day_has_no_price(self) -> None:
    # tokens {"input": 10, "output": 4} the day before the first shipped day -> a cost None
    # with no currency; model_without_price names unpriced ["input", "output"]
def test_an_output_without_a_provider_has_an_unknown_cost_and_both_warnings(self) -> None:
    # an output of a model with no provider -> no row applies: a cost None with no
    # currency; list_price_costs gives model_without_price for it, and the provider table
    # gives model_without_provider: the report holds both. An output with no usage, as the
    # outputs of Invented-Model in tests/support.py, gives unpriced []
```

- `tests/test_language.py`: `model_without_price` in the hand list; both texts name `model` and `unpriced`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Price the output**. `PriceTable` holds, for each provider, model, and threshold, two dated
  lists, the rows of the person and the shipped rows; a row is valid from its first day to the day before the next one
  of its list; when both are valid, a row of the person in the currency of the shipped row wins price by price and
  multiplier by multiplier, and a row in another currency replaces the whole row; outside its days the shipped row
  applies again (`configuration.md` › Format). `row_of` takes, of the valid rows whose threshold the input length is
  above, the one with the highest threshold, else the row without a threshold (`metrics.md` › Cost). `input_length` sums
  `input`, `cache_read`, and every category that starts with `cache_write` (`GLOSSARY.md` › Input length).
  `list_price_cost` sums the counts times the price per million, multiplies by the multipliers of the values of the
  price factors — an empty value is absent — and adds the counts times the price per request; the arithmetic is exact
  `Decimal`: the price per million is the price scaled by six places, never a division, under a precision that no
  product of a report reaches (`metrics.md` › Cost; `cost-precision-2026-11.md` › The JSON document). The constructor
  stops with `DatedFactConflict` on two rows of the person with one key and one first day (T1.4). `list_price_costs`
  reads the provider on the local day of each output (D14; T1.8), builds `used` — the local day of each output, by model
  — and calls `models_without_provider` with it (T1.8); it gives one `model_without_price` for each model with an
  unknown cost, and `OutputCosts.warnings` holds both codes. When no row applies to an output, `unpriced` names each
  token category and request type whose count is above 0 and each value of a price factor that the output holds, in the
  order of their texts; an output with no usage adds no name (`command-line.md` › JSON documents). A value of a price
  factor without a multiplier is named `<factor>=<value>`, as `speed=turbo` in the tests: `turbo` is an invented value,
  because the values of a price factor are an open set. The names in `unpriced` come in the order of their texts in
  Unicode code points, as the groups of a label key do (`command-line.md` › JSON documents): the order is stable on
  every machine and after a merge. A model with no provider has no valid price (`metrics.md` › Cost): its outputs give
  `model_without_price` too, beside `model_without_provider` (T1.8).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.10: `cost` — an unknown cost, the figures by model and currency, exit code 3

**Spec:** `metrics.md` › Cost (the last paragraph: a figure of cost); `command-line.md` › Output (costs), › Exit codes,
› Reports (the table of list-price cost), › JSON documents (`list_price_cost`, `list_price_totals`);
`architecture.md` › Modules (`reports` imports neither `metrics`, `attribution`, nor `cost`).
**Covers:** behaviours A2a-09, A2a-14, A2b-08, A2b-37, A2b-51; debt Q-48, Q-50, Q-52; criteria C2, C6; depends on
T1.9; marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/figures.py`
- Modify: `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cli/output.py`
- Modify tests: `tests/test_cost.py`, `tests/test_cli.py`

**Interfaces:**
- Produces (`cost/figures.py`, in `__all__`): `CostFigure(NamedTuple): model: str, currency: str | None, cost: Decimal |
  None`; `sum_of_costs(costs: Iterable[Decimal | None]) -> Decimal | None`: the sum of the known costs, None when that
  sum is 0 and one of them is unknown; `list_price_figures(costs: Mapping[EventKey, OutputCost], outputs_of: Mapping[K,
  Iterable[EventKey]]) -> dict[K, list[CostFigure]]`, generic in its key `K` (a `TypeVar`: a bucket in M1, a group of a
  label key from T2.19, so `cost` names no `Group`): for each key one row for each model and currency that its outputs
  name, in the order of the model and then of the currency as text, a row with no currency last;
  `totals_by_currency(figures: Iterable[CostFigure]) -> dict[str, Decimal | None]`: for each currency the sum, a row
  with no currency left out; `INCOMPLETE_CODES` (`cli/output.py`) gains `model_without_price` and
  `model_without_provider`.
- Uses: `OutputCost` (T1.9); `Bucket` (`declared`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; the tests of Q-50 and Q-52 are those of T1.9):

```python
def test_a_figure_sums_its_known_costs_and_is_unknown_when_they_total_zero(self) -> None:
    # Q-48, A2a-14
    self.assertEqual(cost.sum_of_costs([Decimal("4"), None]), Decimal("4"))
    self.assertIsNone(cost.sum_of_costs([None]))
    self.assertEqual(cost.sum_of_costs([Decimal("0")]), Decimal("0"))

def test_costs_in_different_currencies_never_combine(self) -> None:
    # A2a-14, C2: outputs of model-a in USD and of model-b in EUR -> two rows; the totals
    # hold one figure for USD and one for EUR, never one across currencies

def test_the_figures_of_the_buckets_add_up_to_the_person(self) -> None:
    # C2: an unknown part in one bucket and a known one in another -> the person holds the
    # known one: an unknown part takes no part in a sum

def test_the_rows_come_in_code_point_order_and_the_row_without_a_currency_last(self) -> None:
def test_an_output_without_a_row_is_a_row_with_no_currency_and_an_unknown_cost(self) -> None:
    # A2b-20: the JSON shows currency null and the cost null; no total holds it
```

```python
# tests/test_cli.py (the loop over INCOMPLETE_CODES covers the texts)
def test_the_two_cost_warnings_give_the_exit_code_3(self) -> None:
    # A2b-08: an outcome that holds model_without_price, and one that holds
    # model_without_provider, give exit code 3 through emit; one without them gives 0
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Sum the known parts.** `cost/figures.py`: a figure of a model and of a currency in a bucket sums
  the known costs of its outputs, and is unknown when that sum is 0 and one of them is unknown — a free model alone
  gives 0 (`metrics.md` › Cost; Q-48). The rows sort by the model and then by the currency as text, a row with no
  currency last (`command-line.md` › Reports). The totals sum by currency alone; a row with no currency is no
  total (`command-line.md` › JSON documents). `cli/output.py`: the two codes join `INCOMPLETE_CODES`, so a report
  that gives one of them completes with exit code 3 (`command-line.md` › Exit codes). `reports` imports no name of
  `cost`: `cli` hands the rows to the builder of the document (T1.14). The store of C6 that gives the codes through
  `report period` is T5.2.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.11: `cost` — the shipped rows of the two tables

**Spec:** `metrics.md` › Cost (a shipped row); `architecture.md` › Tests (a test gives invented shipped rows), ›
Release (step 2); `GLOSSARY.md` › Shipped row, Provider identifier; `model-cost-2026-11.md` › 2, › 3.
**Covers:** behaviours A2a-10, A2c-10; debt —; criteria C5; depends on T1.9; marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/shipped.py`
- Modify: `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`,
  `src/ai_effort_ledger/cost/list_price.py`
- Modify tests: `tests/test_cost.py`, `tests/test_privacy.py`

**Interfaces:**
- Produces: `SHIPPED_PRICE_ROWS: tuple[PriceRow, ...]` and `SHIPPED_PROVIDER_ROWS: tuple[ProviderRow, ...]`
  (`cost/shipped.py`, in `__all__`): shipped rows carry `line = 0` and are valid from their first day; they
  become the defaults of the `shipped` parameter of `PriceTable` and of `ProviderTable`.
- Uses: `PriceRow`, `ProviderRow` (`configuration`); `PriceTable` (T1.9), `ProviderTable` (T1.8).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`):

```python
def test_a_shipped_row_is_valid_from_its_day(self) -> None:
    # A2a-10: the first row of each shipped list gives None the day before its first day
    # and its prices on its first day
def test_the_shipped_rows_form_dated_lists_without_a_conflict(self) -> None:
    # no two shipped rows of one list share a key and a first day; every currency is three
    # capital letters; every provider identifier is a domain in lower case
def test_the_shipped_rows_give_the_multiplier_one_to_each_neutral_value(self) -> None:
    # D22: the Anthropic row prices inference_geo not_available too; each factor that has a
    # standard value gives it the multiplier "1"
```

```python
# tests/test_privacy.py
def test_no_expected_file_names_a_shipped_model(self) -> None:
    # A2c-10: the model identifiers of cost.SHIPPED_PROVIDER_ROWS appear in no file under
    # tests/fixtures/expected/
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Ship the rows.** `cost/shipped.py` holds the rows that `model-cost-2026-11.md` reads — Anthropic
  (§ 2) and the international platform of Z.ai (§ 3), in USD — each valid from the day on which the page of the
  provider was read for that note, or the earlier day that the page states; the provider identifiers are
  `anthropic.com` and `z.ai` (D22; `GLOSSARY.md` › Provider identifier). The Anthropic row prices `inference_geo`
  `not_available` too, and every shipped row gives the multiplier 1 to each value that does not change the price,
  such as `standard` (`metrics.md` › Cost). The two constants become the defaults of the two tables. Release step 2
  refreshes them from primary sources (T6.1, gate G6). No test and no expected file holds a price of a release:
  a test passes invented shipped rows, or invented models with rows of the person (`architecture.md` › Tests).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.12: `cli` — the command line of `report period`: its three forms, `--note`, the reversed period

**Spec:** `command-line.md` › Commands (`report period`; the paragraph on a reversed period), › Form (a day; a
month), › Exit codes (`missing_argument`, `conflicting_arguments`, `wrong_value`), › Frozen reports (`--freeze`,
`--note`).
**Covers:** behaviours A2b-18; debt —; criteria C2; depends on T1.3; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/report_actions.py`,
  `src/ai_effort_ledger/language.py`
- Modify tests: `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/test_language.py`
- Create: `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt`

**Interfaces:**
- Produces: the command line of `report period` — `declare(report_words, "period", "help_report_period", "report
  period")` in `build_arguments` — with `--from <day>` and `--to <day>` (`read_day`), `--week <day>` (`read_day`),
  `--month <month>` (`read_month`, T1.3), `--freeze`, `--note <text>`, and the report parameters; `_FROZEN_REPORTS`
  gains `"report period"`; `period_of(options: argparse.Namespace, local: days.LocalDays, now: datetime,
  first_day_of_week: int) -> tuple[date, date]` (`cli/report_actions.py`): the first and the last local day of the
  period; the help keys `help_report_period`, `help_option_week`, `help_option_month`, and `metavar_month`
  (`language.py`); `"month": "<month>"` in `_PLACEHOLDERS` (`cli/arguments.py`), which `_metavar` reads for every
  command.
- Uses: `week_of`, `month_days` (T1.3); `read_day`, `read_month`; `_day`, `WrongValue`, `MissingArgument`,
  `ConflictingArguments` (`cli`); `help_option_from_period`, `help_option_to_day` for `--from` and `--to`, as
  `report timesheet` reads them.
- `ACTIONS` gains `report period` in T1.13, with its document; `--by-label <label key>` joins its command line
  in T2.19.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py
def test_report_period_takes_one_of_its_three_forms(self) -> None:
    # no form -> missing_argument; --week with --month -> conflicting_arguments naming both;
    # --from without --to -> missing_argument naming "--to <day>"; each with exit code 2

def test_the_note_of_report_period_needs_its_freeze(self) -> None:
    # --note without --freeze -> missing_argument naming --freeze, as the other two reports

def test_period_of_reads_the_three_forms(self) -> None:
    # Etc/UTC, now 2026-11-24T12:00Z, Monday first: --from 2026-11-20 --to 2026-11-22 -> the
    # two days; --week 2026-11-21 -> (2026-11-16, 2026-11-22); --month 2026-02 ->
    # (2026-02-01, 2026-02-28); --week today -> (2026-11-23, 2026-11-29)

def test_a_first_day_after_the_last_is_a_wrong_value_naming_to(self) -> None:
    # report period --from 2026-11-22 --to 2026-11-20 -> WrongValue("--to", "2026-11-20")
```

- `tests/test_reports_output.py`: `HELP_COMMANDS` gains `"report-period": ("report", "period")`, and the count of the
  commands in its docstring becomes 25, with the group `declared add`; `tests/test_language.py`: the four new help keys.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Declare the command.** `arguments.py`: the command line takes its three forms — one and only one of
  `--from` with `--to`, `--week`, and `--month`: none is a missing argument, two are arguments that do not go
  together, `--from` without `--to` names `--to` — and `--freeze` with `--note`, as the two reports of Phase 1
  (`command-line.md` › Commands, › Exit codes). `report_actions.py`: `period_of` resolves the day words against
  the local days of the person, gives the week of `--week` from the first day of the week, the month of
  `--month`, and raises `WrongValue("--to", ...)` when the first day comes after the last
  (`command-line.md` › Commands, › Form). `language.py` holds the help of the command and of its two options and
  the metavar of the month, in both languages.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. Write the new
  `help_report-period.txt` by hand, as T0.27 Step 3 does: run the command on its fixture store in each language, read
  the output against the rule, then save it as the file of `en/` and `it/`, in English and in Italian, and read each
  written file against the help that `arguments.py` declares before it lands. `help_main.txt` lists the group `report`
  and no subcommand, so it does not change.
- [ ] **Step 5: Checkpoint.**

### Task T1.13: `reports` — the JSON document of `report period`

**Spec:** `command-line.md` › Reports (`report period`), › JSON documents (`report period`); `metrics.md` ›
Quantities, › Calendar time, › Agent time, › Days and weeks; `architecture.md` › Data flow, › Modules; ADR 0007.
**Covers:** behaviours A2b-19, A2b-22, A2b-29, A2c-06; debt Q-58; criteria C2, C5; depends on T0.20, T1.5, T1.7,
T1.7a, T1.12, D11, D26; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`,
  `src/ai_effort_ledger/cli/__init__.py` (`ACTIONS`), `src/ai_effort_ledger/reports/documents.py`,
  `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/declared.py`
- Modify tests: `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`
- Create: `tests/fixtures/expected/en/report-period_frozen_period.json`,
  `tests/fixtures/expected/en/report-period_manual_entries.json`,
  `tests/fixtures/expected/it/report-period_frozen_period.json`,
  `tests/fixtures/expected/it/report-period_manual_entries.json`

**Interfaces:**
- Produces: `PeriodFigures(NamedTuple)`: `figures: Figures` (the figures of the days of the period without idle-gap
  figures, T1.7a), `usage: dict[Bucket, dict[str, dict[str, int]]]` (the token usage by bucket),
  `unknown_invocation_share: float`, `history: History` (the history of the work items), and `calendar: dict[Bucket,
  CalendarTime]` (their calendar time), in this order; later tasks append their fields after these (D13), and T2.19
  makes `groups` the last; `report_period` passes `period.figures` to `report_warnings`, `report_names`, and `_record`;
  `figures_of_period(context, store_folder, person, parameters, first, last) -> PeriodFigures` (`cli/figures.py`), which
  T2.19 extends with `label_key: str | None = None`; `window_of_days(local: LocalDays, first: date, last: date) ->
  list[Span]` (`declared`): the spans of the local days of a period; `period_document(days: Sequence[DayFigures], names:
  Names, usage: Mapping[Bucket, Mapping[str, Mapping[str, int]]], calendar: Mapping[Bucket, CalendarTime],
  unknown_invocation_share: float, week: str | None) -> dict` (`reports/documents.py`, in `__all__`); the action
  `report_period(context, options) -> Outcome` (`cli/report_actions.py`), in `ACTIONS`.
- Uses: `figures_of_days`, `report_options`, `metrics_parameters`, `report_names`, `report_warnings`
  (`cli/figures.py`); `period_of`, `_record`, `_outcome` (`cli/report_actions.py`, T1.12); `token_usage` (T1.5);
  `select_history` (T1.6); `active_buckets`, `work_days`, `entry_work_days`, `calendar_time` (T1.7);
  `iso_week` (T1.3); `event_buckets`, `unknown_invocation_share`.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_the_parts_add_up_to_the_person_over_a_period(self) -> None:
    # C2, C5, by hand: a scenario of two days, two projects, one work item, and time with no
    # project. In the JSON document, for measured human time, human time with manual entries,
    # total human time, agent time, and the tokens of each model and category, the projects
    # (their work items included) and the unattributed bucket add up to the person, exactly.

def test_the_reports_of_two_periods_add_up_to_their_union(self) -> None:
    # C2: the period of day one and the period of day two, added, equal the period of both days
    # for every figure that adds up over periods

def test_agent_time_is_divided_among_the_buckets_of_each_day(self) -> None:
    # the agent time of each bucket of a day is the whole-second figure that `report day`
    # shows for it (T0.20), so that both rules above hold and a period of one day equals
    # `report day`

def test_the_week_shows_for_one_whole_monday_week_only(self) -> None:
    # A2b-22: --week of a Monday-first week -> "2026-W46" for 2026-11-09..2026-11-15;
    # Tuesday to Monday -> null; the same week with --first-day-of-week sunday -> null

def test_calendar_time_is_for_work_items_only(self) -> None:
    # A2b-19: the person and the projects hold no calendar_days, active_days, first_day, last_day

def test_every_work_item_row_of_the_document_has_its_calendar(self) -> None:
    # a session of work item T-14 from 23:30 of the day before the period to 00:30 of its
    # first day, with no event after midnight: T-14 is no active bucket, yet its line of the
    # timesheet of the first day makes a row of work_items, which holds its calendar time

def test_the_person_holds_the_share_of_unknown_invocation_of_the_period(self) -> None:
    # Q-58: one figure over the window of the period, not a sum or a mean of the days
```

```python
# tests/test_cli.py
def test_a_conflict_of_a_session_outside_the_period_does_not_stop_the_report(self) -> None:
    # a session of 2025 that the history of work item T-14 reads, whose events two identity
    # rules match with neither more specific; the period of 2026-11-20 holds T-14 and no
    # such event -> exit code 0, and no identity_rule_conflict in the document

def test_a_reversed_period_of_report_period_names_to(self) -> None:
    # report period --from 2026-11-22 --to 2026-11-20 -> exit code 2, code wrong_value,
    # values {"key": "--to", "value": "2026-11-20"}

def test_a_manual_entry_of_a_newer_schema_version_is_one_warning_in_the_json_document(
    self,
) -> None:
    # T0.16, T1.6: a manual entry of a newer schema version at any instant. The work item
    # feature-a has an active day in the period (its manual entry of 2026-11-20), so the
    # report reads its history, which reads the manual entries at any instant. The entry of
    # 2026-09-10, written by hand, is far from the period: the selection of the report does
    # not read it. Before it: exit code 0 and no warning of a newer schema version. After it:
    # the document holds newer_schema_version once, with no values, and the exit code is 3
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        run_action(world, ["config", "add", "project", "--id", "project-a",
                           "--name", "Project A"], context)
        run_action(world, ["config", "add", "work-item", "--project", "project-a",
                           "--id", "feature-a", "--name", "Feature A"], context)
        code, _, error = run_action(world, [
            "declared", "add", "manual-entry", "--from", "2026-11-20T08:00", "--to",
            "2026-11-20T09:00", "--mode", "additional", "--project", "project-a",
            "--work-item", "feature-a", "--json"], context)
        self.assertEqual(code, 0, error)
        report = ["report", "period", "--from", "2026-11-20", "--to", "2026-11-20", "--json"]
        code, shown, error = run_action(world, report, context)
        self.assertEqual(code, 0, error)
        self.assertEqual([one for one in json.loads(shown)["warnings"]
                          if one["code"] == "newer_schema_version"], [])
        machine = configuration.read_machine_configuration(world.machine).machine
        newer = events.ledger_event(
            "manual_entry", "human", machine, support.utc("2026-09-10T09:00"),
            {"manual_mode": "additional", "start": "2026-09-10T09:00:00.000Z",
             "end": "2026-09-10T10:00:00.000Z"})
        store.append_events(world.store, machine,
                            [{**newer, "schema_version": events.SCHEMA_VERSION + 1}], NOW)
        code, shown, error = run_action(world, report, context)
        self.assertEqual(code, 3, error)
        self.assertEqual([(one["code"], one["values"]) for one in json.loads(shown)["warnings"]
                          if one["code"] == "newer_schema_version"],
                         [("newer_schema_version", {})])
        # A second entry of a newer schema version, inside the period: the selection of the
        # report reads it, and the history reads it too. The document holds the warning once.
        inside = events.ledger_event(
            "manual_entry", "human", machine, support.utc("2026-11-20T10:00"),
            {"manual_mode": "additional", "start": "2026-11-20T10:00:00.000Z",
             "end": "2026-11-20T11:00:00.000Z"})
        store.append_events(world.store, machine,
                            [{**inside, "schema_version": events.SCHEMA_VERSION + 1}], NOW)
        code, shown, error = run_action(world, report, context)
        self.assertEqual(code, 3, error)
        self.assertEqual([(one["code"], one["values"]) for one in json.loads(shown)["warnings"]
                          if one["code"] == "newer_schema_version"],
                         [("newer_schema_version", {})])
```

- `tests/test_reports_output.py`: `report period --from 2026-11-20 --to 2026-11-21` on the store `frozen_period`
  and `report period --week 2026-11-20` on the store `manual_entries`, JSON only in this task
  (`kinds=("json",)`; the text is T1.15), in English and in Italian. No pair ran one mode alone on a shared store
  before, so the helpers change first: `_assert_pair` builds the world at the first mode or when `fresh` (`if
  position == 0 or fresh`, over `enumerate(kinds)`), compares the standard error of the two modes only when both
  ran, and returns the standard error of the text run when it ran, else that of the JSON run;
  `ReportOutputTests._assert_output` gains `kinds: Sequence[str] = ("txt", "json")` and passes it on. The help
  pairs (`("txt",)`) keep working.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Build the period.** `cli/figures.py`: `figures_of_period` runs the pipeline of D11 — the figures of the
  days without idle-gap figures, then, on the window of the period (`window_of_days`), the token usage by bucket
  (`Attribution.token_usage`) and the share of unknown invocation. It finds the days of work of the period:
  `work_days(selection.session_events, buckets, local, headless_prompts)` on the selection of the figures, whose
  `buckets` come from `event_buckets` on that selection (the same call that runs on the history below; `Attribution`
  gains no public map), merged with `entry_work_days(selection.manual_entries, selection.confirmations,
  selection.cancelled, (), local)`, whose declared usage is `()` in M1 and the declared usage of the selection from
  T2.8; then `active = active_buckets(days_of_work, first, last)` (T1.7). It reads the history of the work items of
  `active` and of every work-item row that `period_document` writes — the lines of the timesheets of the days and the
  rows of token usage, so that a span that crosses midnight from a day before the period still gets its calendar —
  (`select_history`, with the person and a second open of the index, already up to date), attributes the events of its
  sessions with `event_buckets` on `carried` and `session_events` of the history — `carried` first, and no carried event
  in a figure — and on the annotations of the history; the notices of these calls of `event_buckets`, on the selection
  and on the history, are dropped: the report warns for the events of its period, which the attribution of its days
  already gives (`command-line.md` › Reports). It gives the calendar time of each of these work items, so that
  `period_document` finds a calendar for each of its work-item rows (`architecture.md` › Data flow).
  `reports/documents.py`: `period_document` writes `from`, `to`, `week`
  (`iso_week`), `person`, `projects`, `work_items`, in the order of `command-line.md` › Reports, with the keys of its
  row of › JSON documents that M1 computes; a work item holds `project` first, before `work_item`, as T0.22 gives it to
  `report day`. The four human-time values are the lines and the totals of the timesheet of each day added over the days
  (`command-line.md` › Reports). Agent time is not divided again: the period takes, for each bucket of each day, the
  whole seconds that the division of T0.20 gives it in `report day` — the whole seconds of the agent time of the person
  of a day go to its buckets with `largest_remainder` (`metrics.md` › Attribution, › Declared values) — and adds the
  cells of the days, so that the parts add up to the person, the periods to their union, and a period of one day equals
  `report day` (`product.md` › Phase 2, criterion 2). The parallel ratio, the shares, and the share of unknown
  invocation come from the exact milliseconds of the whole window; blocked time and activity classes are the per-day
  figures of `report day` added over the days. In M1 `declared_agent_time` is 0 and the declared part of each `tokens`
  row is empty: T2.8 gives both their value. `cli/report_actions.py`: `report_period` reads the person configuration
  through `require_setup`, and its outcome holds the warnings of the person before its own (T1.1: `configured`; a report
  returns its outcome through `_outcome`, which writes its lines itself in text and takes the warnings of the person
  into the list it writes). `report_period` resolves the report parameters, then the period (`period_of`, which stops on
  a reversed period before any figure), computes, adds the warning `newer_schema_version` once, when the report does not
  hold it already and `newer` of the history is true — the selection of the report can hold the same warning (T0.16;
  T1.6) — and adds the record. `_CONFIGURED_LINES` (T1.1) gains the line of the new action: `("report period",
  ["report", "period", "--from", "2026-11-20", "--to", "2026-11-21"])`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.14: `cli` — `cost` runs for `report period` only: list-price cost by model and currency

**Spec:** `command-line.md` › Reports (the table of list-price cost), › JSON documents (`list_price_cost`,
`list_price_totals`; "Only `report period` computes cost"), › Output (costs); `architecture.md` › Modules (the
order of the data flow), › Data flow, › Tests; `metrics.md` › Cost.
**Covers:** behaviours A2b-20, A2b-43, A2c-02; debt —; criteria C1, C2; depends on T1.7a, T1.10, T1.11, T1.13;
marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`,
  `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/__init__.py`, `tests/benchmark.py`
- Modify tests: `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`, `tests/support.py`,
  `tests/fixtures/expected/en/report-period_frozen_period.json`,
  `tests/fixtures/expected/en/report-period_manual_entries.json`,
  `tests/fixtures/expected/it/report-period_frozen_period.json`,
  `tests/fixtures/expected/it/report-period_manual_entries.json`

**Interfaces:**
- Produces: `PeriodFigures` gains `list_price: dict[Bucket, list[CostFigure]]`, `list_price_totals: dict[str, Decimal |
  None]`, and `cost_warnings: list[dict]`, its last fields (D13); `period_document` gains, as its last two parameters,
  `list_price: Mapping[Bucket, Sequence[tuple[str, str | None, Decimal | None]]]` and `list_price_totals: Mapping[str,
  Decimal | None]` — `cli` turns each `CostFigure` into a tuple, because `reports` imports no name of `cost`; the key
  `list_price_cost` on each holder and the key `list_price_totals` at the top level of the document, beside `person`
  (`command-line.md` › JSON documents); `cost_text(value: Decimal | None) -> str | None` (`reports/documents.py`, in
  `__all__`): `format(value, "f")`, or None, the one writer of a cost in a JSON document — each `measured` and
  `declared` of `list_price_cost`, each value of `list_price_totals`, and the actual cost of M2 (T2.12 to T2.17) —,
  because `str(Decimal)` writes `4E-9`, which `events.DECIMAL_TEXT` refuses;
  `benchmark.write_phase_two_configuration(context: cli.Context, first: datetime, last: datetime) -> None`
  (`tests/benchmark.py`): writes, into the person configuration of the probe, one `[[model_provider]]` entry and one
  `[[price]]` entry for the model of the invented logs, with invented values and the provider `provider-a.example`,
  valid from the local day of `first`; the `tokens` table of the row prices the four token categories that the invented
  logs hold — `input`, `output`, `cache_read`, and `cache_write_5m`; `first` and `last` are the first and the last
  instant of the logs of the store, `prepared.first` and `prepared.last`; `_probe` calls it with
  `prepared.context` after `prepare_store` (T1.7a); `_commands(month: list[date], period: str)` gains its fifth
  command, `report period --month <period>`; `_period_month(today: date, days: int) -> str` (`tests/benchmark.py`):
  the `YYYY-MM` of the newest calendar month whose every day lies between the first day of the logs (`today - days`)
  and their last day (yesterday), and, when none does, the month of yesterday. So the store of one year, whose logs
  hold sessions on every day, times a whole month, and a small store, most days, a month that holds its sessions in
  part. `_probe`
  passes `_month(yesterday)`: the daily timesheet of one month, and the timesheet and the report of one day, end on the
  last day of the logs, not on `context.now.date()`, which the logs barely reach.
- Uses: `outputs_in` (T1.5); `ProviderTable` (T1.8); `list_price_costs`, `PriceTable` (T1.9); `list_price_figures`,
  `totals_by_currency` (T1.10); `prepare_store`, `PreparedStore` (T1.7a), `_context`, `_timed`, `_month`
  (`tests/benchmark.py`); `cli.main`.

- [ ] **Step 1: Write the failing tests** (T1.9; one test of `tests/test_cli.py`):

```python
# tests/test_reports.py
def test_the_list_price_cost_adds_up_like_the_tokens(self) -> None:
    # C2, by hand (A2b-20): three outputs of two models in one bucket and one output in
    # another; for each model and currency the projects, their work items, and the
    # unattributed bucket add up to the person, exactly; list_price_totals holds one
    # figure for each currency and none across currencies

def test_a_cost_is_decimal_text_without_an_exponent(self) -> None:
    # an invented price "0.004" per million on one token -> "0.000000004", which
    # events.DECIMAL_TEXT matches; str() of the same Decimal is "4E-9"
    self.assertEqual(reports.cost_text(Decimal("0.004") * 1 / 1000000), "0.000000004")
    self.assertIsNone(reports.cost_text(None))

def test_an_output_that_no_row_prices_is_a_row_with_no_currency(self) -> None:
    # JSON: {"model": "model-b", "currency": null, "measured": null, "declared": "0"}

def test_only_report_period_computes_cost(self) -> None:
    # A2c-02, A2b-43: the documents of report day, report timesheet, and timesheet show hold no
    # list_price_cost and never a warning of a cost code

def test_a_dated_fact_conflict_of_a_price_row_stops_the_report(self) -> None:
    # two [[price]] rows of one key and one first day -> exit code 1, dated_fact_conflict
```

```python
# tests/test_cli.py
def test_a_model_without_price_gives_the_exit_code_3_through_main(self) -> None:
    # A2b-08: a store with an output of a model that has a provider and no price -> the
    # command completes with exit code 3; warnings hold model_without_price

def test_a_model_with_no_provider_gives_the_exit_code_3_and_its_warning(self) -> None:
    # A2b-38: a store with an output of a model that no provider row names -> the command
    # completes with exit code 3; the warnings hold model_without_provider once, for the
    # model, and model_without_price once with unpriced []: the output has no usage
    with support.TemporaryFolder() as base:
        world = build_world(base)
        logs = world.home / ".claude" / "projects"
        support.write_session(logs, "session-one", [
            support.prompt_record("Invented prompt text.", PROMPT_AT, UUID_ONE),
            support.output_record("Invented answer.", "2026-11-20T09:20:00.000Z",
                                  "3f1c0000-0000-4000-8000-0000000000a2", "msg-invented-a1")],
            {}, world.home / "work")
        settle(sorted(logs.rglob("*.jsonl")))
        set_up(world, world.store, recorded=str(world.store), logs=[logs])
        context = build_context(world)
        run_action(world, ["ingest", "--json"], context)
        code, shown, error = run_action(world, ["report", "period", "--from", "2026-11-20",
                                                "--to", "2026-11-20", "--json"], context)
        self.assertEqual(code, 3, error)
        named = [one["values"]["model"] for one in json.loads(shown)["warnings"]
                 if one["code"] == "model_without_provider"]
        self.assertEqual(named, ["Invented-Model"])
        without_price = [one["values"] for one in json.loads(shown)["warnings"]
                         if one["code"] == "model_without_price"]
        self.assertEqual(without_price, [{"model": "Invented-Model", "unpriced": []}])
```

- `tests/test_reports_output.py`: the two JSON pairs of T1.13 are written again with the keys of the cost.
- `tests/support.py`: `INVENTED_COST_ROWS`, a constant of invented TOML text, holds one `[[model_provider]]` row and one
  `[[price]]` row for `Invented-Model` (A2c-10); the builder of the fixture stores appends it to the person
  configuration of every fixture store after the entries of `_person_entries` and before `_BUILDERS[name]` runs, so a
  report that a builder freezes holds them, because `append_entry` takes flat text values and knows no `price` before
  T3.1 (`writes.py`). Every store gets the rows, not one: `frozen_period` holds outputs of `Invented-Model` and exits 3
  without them, and T1.17 and T5.1 run `report period` on more stores; a frozen report of a store holds the rows in its
  record, which T1.16 writes again. A test that means exit 3 builds its own world (Step 1, T5.1).
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Price the period.** `cli/figures.py`: after the figures of the days, `figures_of_period` builds the two
  tables from the person configuration — a `DatedFactConflict` stops the command with exit code 1 before a line is
  written —, takes the agent outputs inside the window by bucket (`outputs_in`), prices them (`list_price_costs`), and
  gives the rows by bucket and the totals by currency (`architecture.md` › Data flow: `cost` for `report period` only).
  `figures_of_period` carries the warnings of `list_price_costs` — `model_without_provider` and `model_without_price`
  (T1.9) — into `cost_warnings`; they follow those of the report, so that only `report period` gives them
  (`command-line.md` › JSON documents). `reports/documents.py`: each holder holds `list_price_cost`, a row for each
  model and currency with `measured` and `declared` as decimal text through `cost_text`, or null, and a text output
  shows a cost through `format_cost` (T1.15); the document holds `list_price_totals` at its top level, beside `person`
  (`command-line.md` › JSON documents, › Output; D26). The outputs of a billing period, which M2 adds, will come from
  one light read of their cost fields, never from day figures (D11; T2.14). `tests/benchmark.py`: `_probe` calls
  `write_phase_two_configuration(prepared.context, prepared.first, prepared.last)` after `prepare_store` (T1.7a); the
  two entries go into the person configuration of the probe as text, after the entries that
  `create_person_configuration` wrote, because `config add price` and `config add model-provider` come in T3.1 and T3.2;
  `_commands` gains `report period --month <period>` of `_period_month` through `cli.main`, so that the command
  completes and the run times the period with its cost (`architecture.md` › Tests).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Measure by hand.** Run `python -I tests/benchmark.py` on the default store, then with
  `--days 365`: the store of one year holds the interval annotation over its whole period and the work-item rule
  of the annotated work item (T1.7a), so its month runs the path of the calendar time on every session, through
  the index on the branch (T1.6). Read the time of `report period --month` with its cost on both stores, and
  write the seconds next to the budget of criterion 1: the month of the store of one year under 30 seconds, the
  subscription still to come (`product.md` › Phase 2; D11: the benchmark by hand after the cost tasks). A month
  of 30 seconds or more goes into the report and to the owner at the next G4, the one of T1.19, who chooses to
  go on to G5 (T5.4) or to take the fallback of D11 now. The seconds go to the report of the implementer, never
  to the repository; the dated note of the benchmark is T6.1. The run of criterion 1 with the subscription is
  T5.4.
- [ ] **Step 6: Checkpoint.**

### Task T1.15: `reports`, `language` — the text of `report period`: the summary, the tables, the method

**Spec:** `command-line.md` › Output ("A report for a person (Phase 2), the output of `report timesheet`, `report day`,
`report period`, `timesheet show`, and `frozen show`, has three parts, in this order"; "a figure that they name and the
document does not hold is added to the document"), › Reports (the paragraph on the text of `report period`; "The summary
of `report period` (Phase 2) gives the period and, for the person, each figure that the report computes for the person,
as its tables show it"), › Exit codes (the warnings that leave a figure incomplete), › JSON documents (`report period`;
the tables of the codes); `GLOSSARY.md` › Summary, › Method (the Italian terms of the titles); `metrics.md` ›
Uncertainty; `product.md` › Phase 2 (Problem: the work that leaves no native log).
**Covers:** behaviours A2b-07, A2b-24, A2b-45; debt —; criteria C2; depends on T0.24, T1.14, D39; marks [gate] G3.

**Files:**
- Modify: `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/language.py`,
  `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/store/segments.py`,
  `src/ai_effort_ledger/store/__init__.py`
- Create: `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`,
  `tests/fixtures/expected/en/report-period_frozen_period.txt`,
  `tests/fixtures/expected/en/report-period_manual_entries.txt`,
  `tests/fixtures/expected/it/report-period_frozen_period.txt`,
  `tests/fixtures/expected/it/report-period_manual_entries.txt`
- Modify tests: `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`, `tests/test_store.py`

**Interfaces:**
- Produces: `_period(document: dict, language: str) -> list[list[str]]` (`reports/text.py`), which `_sections` calls
  when the document holds `list_price_totals` — a key that only the document of `report period` holds — before it tests
  `days` and `person` (D26): the three parts in order — `_summary(document, language) -> list[list[str]]`, one section
  for each family, and `_method(document, language) -> list[list[str]]`; `SUMMARY_CODES` (`reports/text.py`): the codes
  of the warnings that the summary names, those that leave a figure incomplete, unknown, or provisional
  (`command-line.md` › Exit codes) — `lost_events`, `broken_line`, `newer_schema_version`, `held_back_events`,
  `native_log_gone`, `session_copies_differ`, `model_without_price`, `model_without_provider`,
  `output_without_cost_source`, `billing_period_mixed_currency`, `imported_cost_unknown`, and `billing_period_open`;
  `format_cost(value: str | None, language: str) -> str` (`reports/text.py`, in `__all__`): two decimals rounded half
  up, a point in English and a comma in Italian, `unknown` / `non noto` for null; the label keys of the seven
  families, of their columns, and of the three columns of the quantities with declared values (`measured`,
  `with_declared`, `declared`); the labels `summary` (Summary / Riepilogo), `method` (Method / Metodo), and
  `machines_read` (Machines read / Macchine lette); the notes of the method in `NOTE_KEYS`, each in the words of
  `GLOSSARY.md`: `method_human_time` (the measured human time, the human time with manual entries, the declared
  value, the total human time), `method_agent_time`, `method_parallel_ratio`, `method_blocked_time`,
  `method_activity_classes` (the five classes, each under its name of today), `method_calendar_time` (the calendar
  days, the active days, the first and the last day), `method_token_usage`, `method_list_price_cost`,
  `method_shares` (the shares on an inferred repository identity and the share of human signals of unknown
  invocation), `method_not_added` (human time and agent time are different quantities), `method_idle_gap` (the
  sensitivity of the human time to the idle gap: a report of a day shows the human time at the idle gaps of 5, 10,
  and 15 minutes and at the idle gap in use, and a report of a period shows no such figure), `method_native_log`
  (work without a native log is not in the report), and `method_not_claimed` (what the report does not claim);
  `segment_machine(segment: str) -> str` (`store/segments.py`, in `__all__`): the machine identifier of a segment,
  the second part of its name; and `_outcome` (`cli/report_actions.py`) draws the text from the JSON document of
  the command, as `json_document` composes it, so that the summary reads `warnings` and `configuration_errors`
  with their `message`, and gives `render` the machine labels of the machines of the segments of the record
  (`machine_labels`; a label that cannot be read gives its warning to the lists of the outcome), as `declared
  list` does. No key is added to a JSON document: the summary and the method name `from`, `to`, `week`, the figures
  of `person`, `warnings`, and `configuration_errors`, which the document holds, and the machines of the segments of
  `record`, each name holding its machine as its second part. The text of the other commands does not change in this
  task: their sections read neither key.
- Uses: `_table`, `_duration`, `_project_cell`, `_shown`, `_decimal` (T0.24) (`reports/text.py`); `label`, `note`
  (`language`); `machine_labels` (`store`); `json_document` (`cli/output.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_a_cost_shows_two_decimals_rounded_half_up(self) -> None:
    # A2b-07
    self.assertEqual(reports.format_cost("28.035", "en"), "28.04")
    self.assertEqual(reports.format_cost("28.034999", "en"), "28.03")
    self.assertEqual(reports.format_cost("1234.5", "it"), "1234,50")
    self.assertEqual(reports.format_cost(None, "en"), "unknown")
    self.assertEqual(reports.format_cost(None, "it"), "non noto")

def test_the_text_of_a_period_has_three_parts_in_order(self) -> None:
    # A2b-24: render(period document, "en") == _expected("period-en"); the summary, then one
    # table for each family — effort, activity classes, calendar time, token usage,
    # list-price cost, and the shares —, then the method; the titles Summary and Method come
    # once each; in each table the person, the projects, the work items with their project,
    # and the unattributed bucket last; rows of one kind in code-point order of their keys,
    # an absent key last

def test_the_summary_gives_the_period_and_each_figure_of_the_person_as_its_tables_do(self) -> None:
    # the first and the last day, the ISO week when the document holds one, then each figure
    # of `person` in the order of the tables with the value of its table: H:MM, two decimals,
    # `unknown`; human time and agent time on separate lines; no figure in hours alone

def test_the_summary_names_what_leaves_a_figure_incomplete_unknown_or_provisional(self) -> None:
    # a document with model_without_price, billing_period_open, output_without_cost_source,
    # held_back_events, unknown_tool_name, and ambiguous_session_folder in `warnings`, and
    # identity_rule_conflict in `configuration_errors`: one line each, the `message` of the
    # document, for the first four and the error; none for the last two

def test_three_columns_derive_the_third_from_the_two_of_json(self) -> None:
    # agent time 3:00 with declared 0:30 shows measured 2:30; a token row with measured
    # 1,000 and declared 200 shows 1,200 in the column with the declared values

def test_a_cost_left_unknown_shows_unknown_never_zero(self) -> None:
def test_the_person_row_of_the_list_price_cost_holds_one_total_for_each_currency(self) -> None:

def test_the_method_reads_the_machines_of_the_segments_of_the_record(self) -> None:
    # a record whose segments are segments/machine-one/2026-11.jsonl and
    # segments/machine-two/2026-11.jsonl, with machine_labels {"machine-one": "Office"}: one
    # line "Machines read  Office, machine-two" — each machine once, in the order of the
    # names, the label when the caller gives one and the identifier otherwise

def test_the_method_holds_its_notes_and_its_lines_in_order(self) -> None:
    # each note of the method once, in the order of the tables, then the sentence that human
    # time and agent time are different quantities, the one on the idle gap, the line of the
    # machines read, the one on the work without a native log, and what the report does not
    # claim; in Italian each is the Italian text of its key

def test_the_italian_text_uses_the_terms_of_the_glossary(self) -> None:
    # render(period document, "it") == _expected("period-it")
```

```python
# tests/test_store.py
def test_the_machine_of_a_segment_is_the_second_part_of_its_name(self) -> None:
    self.assertEqual(store.segment_machine("segments/machine-one/2026-11.jsonl"), "machine-one")
```

- `tests/test_reports_output.py`: the text files of the two pairs of T1.13 (`kinds=("txt", "json")`): the English
  `report-period_frozen_period.txt` is written in Step 7 and the others in Step 8, so these tests fail until then.
- `tests/test_language.py`: every new label key and note key holds both texts, and every code of `SUMMARY_CODES`
  has a text.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Lay out the tables.** `_period` writes the summary (Step 4), then a table for each family of
  `command-line.md` › Reports — effort (human time in four columns, agent time in three, the parallel ratio, blocked
  time), activity classes, calendar time (work items only), token usage (a row for each model, a column for each
  token category), list-price cost (a row for each model and currency, the totals of each currency on the row of the
  person), and the shares with the share of unknown invocation on the row of the person —, then the method (Step 4).
  The table of actual cost joins in T2.17. Each table runs the person, the projects, the work items with their
  project, the unattributed bucket last; the rows of one kind follow the order of the lists of the JSON document.
  A duration is `H:MM`; a cost goes through `format_cost` (`command-line.md` › Output). Shares and the parallel
  ratio go through `_decimal(value, language)` (T0.24): two decimals with a point in English and a comma in
  Italian, as `command-line.md` › Output says.
- [ ] **Step 4: The summary and the method.** `cli/report_actions.py`: `_outcome` builds the outcome first; in text
  it prints `render` of `json_document(outcome, options.action, options.language)` — the document that `--json`
  writes — with the labels of the machines of the segments of `figures.selection.segments`, which
  `store.segment_machine` names and `machine_labels` reads; the warnings of a label join the lists before their
  lines are written. `reports/text.py`: `_summary` writes the title `Summary`, the first and the last day with the
  ISO week when the document holds one, then each figure of `person` as a figure line `<label>  <value>` in the
  order of the tables — the four human times, the three agent times, the parallel ratio, the blocked time, the
  five activity classes, the tokens of each model and token category, the list-price cost of each model and
  currency and the total of each currency, and the shares — in the forms of the tables (`command-line.md` ›
  Output), then one line for each configuration error and for each warning whose code is in `SUMMARY_CODES`, its
  `message`; it never gives one figure in hours and never adds human time and agent time (`GLOSSARY.md` ›
  Summary). `_method` writes the title `Method`, each note in the order of the tables, `method_not_added`,
  `method_idle_gap`, the figure line `Machines read` with each machine of `record["segments"]` once — the label
  when `machine_labels` holds one, the identifier otherwise —, `method_native_log`, and `method_not_claimed`
  (`command-line.md` › Output; `GLOSSARY.md` › Method). The notes are written in the words of `GLOSSARY.md`.
- [ ] **Step 5: Write the English text; see the tests pass.** Write `tests/fixtures/text/period-en.txt` by hand,
  from the definition of the period document and the layout of Steps 3 and 4: it is the first text of `report
  period`, and its layout is the one the owner approves. Run the tests of the task that read the English text and
  see them pass. The full suite waits for Step 8: it holds text files that the gate holds back.
- [ ] **Step 6: Three fresh readers (R3).** Give the first text to three fresh subagents, one by profile — the
  person who uses the ledger, a supervisor, a manager —, each in a new session that reads neither `GLOSSARY.md`
  nor a page of `docs/spec/` nor any other file of the repository: each gets one file, the copy of
  `tests/fixtures/text/period-en.txt` under `X\reports\` (`X` is the folder `exec\` of the workspace of the
  execution; a record of the workspace, never tracked), no store and no native log, and the six questions in the
  words of the report of the other agent — How much human time was declared? How much agent time ran in parallel?
  Can human and agent time be added? Why not? Which figures are measured, declared, unknown or provisional? How
  much time is unattributed? What work might be missing from this report? —, and answers from the text alone,
  quoting the words that each answer rests on and writing "the text does not say" where it does not. Before they
  run, write the key: the right answer of each question from the document of the fixture. The key, the answers of
  the three readers, and the verdict on each go into `X\reports\issue4-readers-period-en.md`, a record of the
  workspace, never tracked. A wrong answer changes the text — a label, the order of the summary, or a sentence of
  the method —, never a figure; the three readers read the changed text again, and the step ends when each answer
  is right or when only a change against the specifications would make it right: that answer stays in the file
  with the two texts, and goes to the owner at G3. The master launches the three readers, never the writer of the
  task: each on a light model, with the one file and no tool that reads the repository.
- [ ] **Step 7: Gate G3.** Write `report-period_frozen_period.txt` in English by hand, as T0.27 Step 3 does: run the
  command on its fixture store in English, read the output against the rule of the three parts, then save it as the
  file of `en/`, on the layout of `period-en.txt`, and give it with `period-en.txt` and the file of the readers to
  the owner. The owner approves the layout, or names what changes; the other text files of `report period` (English
  and Italian) copy the approved layout only after the approval. Stop here until the owner answers.
- [ ] **Step 8: Write the other text files, then the full suite.** After the approval: write
  `tests/fixtures/text/period-it.txt` by hand and, as T0.27 Step 3 does, the other text files of the two pairs of T1.13:
  run the command on its fixture store in each language, read the output against the rule of the three parts, then save
  it as the file of `en/` and `it/`, in English and in Italian, each on the approved layout and each read against the
  rule before it lands; then run the full suite and `python -I tests/style.py`.
- [ ] **Step 9: Checkpoint.**

### Task T1.16: `reports` — the record holds the first day of the week, the price and provider rows, the work-item rules

**Spec:** `metrics.md` › Reproducibility; `architecture.md` › Report record; `command-line.md` › Frozen reports
(`changed`; "`changed` compares only the members that both report records hold"), › JSON documents (`changed`);
ADR 0033 (Consequences: a frozen report shows a rule that changed).
**Covers:** behaviours A2a-15; debt —; criteria —; depends on T1.4b, T1.14, D18, D31; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/record.py`, `src/ai_effort_ledger/reports/frozen.py`,
  `src/ai_effort_ledger/cli/report_actions.py`
- Modify tests: `tests/test_reports.py`, `tests/test_frozen_files.py`, `tests/fixtures/expected/en/`,
  `tests/fixtures/expected/it/`

**Interfaces:**
- Produces: `report_record(parameters, person, selection, configuration_errors, ledger, tzdata) -> dict` writes
  `dated_facts.prices` — each row of the person as `provider`, `model`, `currency`, `from`, `input_length_above`
  (null when absent), `tokens`, `requests`, `price_factors` — and `dated_facts.providers` — each row as `model`,
  `provider`, `from`, in the order of the file; `_DATED_PARTS` (`reports/frozen.py`) gains `prices` and
  `providers`, and `_RECORD_KINDS` their kinds, so that `changed` compares them. The first day of the week is in
  `parameters` since T1.2. The cost sources join `dated_facts` in T2.10. It also writes `work_item_rules`, after
  `category_rules`: each work-item rule of the person as `work_item`, `repository`, `folder`, `branch`, `from`,
  `to`, with a null for each key the rule does not hold, as `_identity_rule` writes an identity rule, in the order of
  the file; `_work_item_rule(rule: WorkItemRule) -> dict` (`reports/record.py`); `_RULE_PARTS` gains
  `work_item_rules`, and `_RECORD_KINDS` its kind `_list`; `_RECORD_KEYS` does not, because a record of 0.1.1 holds
  no such member.
- Uses: `PriceRow`, `ProviderRow` (T1.4); `WorkItemRule`, `PersonConfiguration.work_item_rules` (T1.4a);
  `_record_changes`, `_list_changes` (`reports/frozen.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_the_record_holds_the_rows_of_the_person(self) -> None:
    # A2a-15: a person with one [[price]] row and one [[model_provider]] row -> the record
    # holds both under dated_facts, with the from of each row as YYYY-MM-DD and the prices
    # as the decimal texts of the file; a person with none holds two empty lists

def test_a_changed_price_row_is_a_row_of_changed(self) -> None:
    # the frozen record holds tokens {"output": "20"}, the record of now {"output": "22"}
    # -> one row: path "dated_facts.prices[0]", the frozen row and the row of now

def test_the_record_holds_the_work_item_rules(self) -> None:
    # ADR 0033: a person with the rules branch "feat-*" and branch "feat-sample" with
    # work_item "sample" -> record["work_item_rules"] == [{"work_item": None, "repository":
    # None, "folder": None, "branch": "feat-*", "from": None, "to": None}, {... "sample" ...}]

def test_a_changed_work_item_rule_is_a_row_of_changed(self) -> None:
    # the frozen record holds the rule branch "feat-*", the record of now branch "fix-*"
    # -> one row: path "work_item_rules[0]", the frozen rule and the rule of now; a rule
    # added since the freeze is a row too, as a new identity rule is

def test_a_record_of_0_1_1_shows_no_change_for_the_members_it_does_not_hold(self) -> None:
    """A regression test: it passes before the change of this task, because T0.23 wrote the
    rule. D18: the record of a frozen report that 0.1.1 wrote holds no first day of the
    week, no `prices`, no `providers`, and no `work_item_rules`; a record of now that holds
    them, with any value, shows no row of `changed` for them, and still one row for a
    changed idle gap."""
    old = {"ledger": "0.1.1", "parameters": {"idle_gap": 600},
           "identity_rules": [], "category_rules": [],
           "dated_facts": {"time_zones": [], "day_starts": []}}
    now = {"ledger": "0.1.2", "parameters": {"idle_gap": 300, "first_day_of_week": 7},
           "identity_rules": [], "category_rules": [],
           "work_item_rules": [{"work_item": None, "branch": "feat-*"}],
           "dated_facts": {"time_zones": [], "day_starts": [],
                           "prices": [{"provider": "provider-a.example"}], "providers": []}}
    rows = reports.differences({"record": old}, {"record": now})[1]
    self.assertEqual(sorted(row["path"] for row in rows), ["ledger", "parameters.idle_gap"])
```

  The two records differ in `ledger`, so `changed` holds the row of `ledger` too (T0.23); the member that the
  record of now alone holds gives no row.

```python
# tests/test_frozen_files.py
def test_a_frozen_report_of_0_1_1_compares_with_a_report_of_now(self) -> None:
    # a frozen `report day` file whose record is written as 0.1.1 writes it (no
    # first_day_of_week, no prices, no providers); `frozen show` of it on a store whose
    # person holds a price row gives changed == [the row of "ledger"] alone: the two
    # records differ in the ledger, and in nothing else
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Record the rows.** `record.py` writes the two lists under `dated_facts`, the dated facts of the report
  (`metrics.md` › Reproducibility; `architecture.md` › Report record); every report that holds a record writes them, as
  it writes the first day of the week. `frozen.py`: `_DATED_PARTS` and `_RECORD_KINDS` gain the two parts, and
  `_record_changes` compares a part only when both records hold it (D18, written in T0.23; `command-line.md` › Frozen
  reports). The reader of frozen files keeps reading a record without these members. The work-item rules are rules, not
  dated facts: `record.py` writes them as the member `work_item_rules` beside `identity_rules` and `category_rules`, and
  `_RULE_PARTS` gains it, so a frozen report shows a rule that changed in `changed` (`architecture.md` › Report record;
  ADR 0033); a record without the member compares as above. One rule holds for the three members, as for
  `first_day_of_week` (T0.23): a member of the record — a parameter, or a part such as `prices`, `providers`, or
  `work_item_rules` — that one record alone holds gives no row of `changed`, and a rule or a dated fact that one list
  alone holds at a position still gives its row. `_RECORD_KEYS` and the checks of a shipped record are left alone for
  these members, because a record of 0.1.1 does not hold them.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. Write again by hand, as T0.27
  Step 3 does: run the command on its fixture store in each language, read the output against the rule, then save it as
  the file of `en/` and `it/`, each expected JSON file whose document holds `record`, in English and in Italian: each
  record now holds the rows of `INVENTED_COST_ROWS` (T1.14) under `dated_facts`; read each written file against the
  rule before it replaces the old one.
- [ ] **Step 5: Checkpoint.**

### Task T1.17: `reports` — `report period --freeze`, `frozen list` and `frozen show` of a period

**Spec:** `command-line.md` › Frozen reports (the frozen `report period`; the last two sentences: what 0.1.0 and 0.1.1
read as one), › JSON documents (`report period --freeze`, `frozen list`, `frozen show`); `architecture.md` › Report
record.
**Covers:** behaviours A2b-27, A2b-28, A2b-30; debt —; criteria C10; depends on T1.16; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/reports/__init__.py`,
  `src/ai_effort_ledger/cli/report_actions.py`
- Modify tests: `tests/test_frozen_files.py`, `tests/test_reports.py`, `tests/test_cli.py`,
  `tests/test_reports_output.py`, `tests/support.py`
- Create: `tests/fixtures/expected/en/frozen-list_frozen_period_report.txt`,
  `tests/fixtures/expected/en/frozen-list_frozen_period_report.json`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`,
  `tests/fixtures/expected/it/frozen-list_frozen_period_report.txt`,
  `tests/fixtures/expected/it/frozen-list_frozen_period_report.json`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.json`

**Interfaces:**
- Produces: `FROZEN_ACTIONS = ("report timesheet", "report day", "report period")`; `_ALWAYS_WRITTEN["report
  period"]`: `from`, `to`, `week`, `person`, `projects`, `work_items`, `list_price_totals`, and `record` with
  `_RECORD_KEYS`; `_NEVER_WRITTEN["report period"] = ("day", "days")`; `report_period_of(document: dict) ->
  tuple[date, date] | None` (`reports/frozen.py`, in `__all__`): the `from` and the `to` of a frozen `report
  period`, else None; `frozen_list` gives `from` and `to` of a period; `latest_frozen_period(frozen:
  Sequence[dict], first: date, last: date) -> dict | None`: the document of the latest frozen `report period` of
  exactly that first and last day; `frozen_show` (`cli/report_actions.py`) computes the report of now of a frozen
  `report period` on its `from` and `to`; the store builder `_build_frozen_period_report` in `tests/support.py`,
  with its name `frozen_period_report` in `FIXTURE_NAMES` and in the four tables that the tests read by that name:
  `FIXTURE_PERIODS` and `FIXTURE_SESSIONS` (`tests/support.py`), `STORE_EVENTS` and `STORE_STATES`
  (`tests/test_reports_output.py`).
- Uses: `_freeze`, `_frozen_document`, `_record`, `_outcome` (`cli/report_actions.py`); `figures_of_period`,
  `period_document` (T1.13, T1.14); `freeze`, `read_frozen`, `_is_frozen_document` (`reports/frozen.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_frozen_files.py
def test_the_document_of_report_period_is_read_by_a_version_that_does_not_know_it(self) -> None:
    """A2b-28, C10: 0.1.0 and 0.1.1 know no `report period`, so they read its document as
    the document of a command they do not know: every key whose name they know has the kind
    they give it, and the document holds neither `differences` nor `changed`."""
    document = self._period_document()          # a frozen `report period` of the store
    self.assertTrue(frozen._is_frozen_document({**document, "command": "report someday"}))
    for kept in ("differences", "changed"):
        self.assertNotIn(kept, document)

def test_a_frozen_report_period_without_a_key_it_always_writes_is_refused(self) -> None:
    # each key of _ALWAYS_WRITTEN["report period"] removed in turn -> FrozenReportUnreadable;
    # the test reads the tuple, so a key that a later task adds to it (actual_cost_totals,
    # T2.17) is removed in turn too; a frozen report period that holds `days` or `day` is
    # refused too, and so is one whose `from` is not the text of a day
```

```python
# tests/test_cli.py
def test_report_period_freeze_keeps_its_document(self) -> None:
    # A2b-27: report period --from D1 --to D2 --freeze --note "invented note" -> frozen_id in
    # the document; the file holds the JSON document without differences and changed
def test_frozen_list_shows_the_period_of_a_frozen_report_period(self) -> None:
    # A2b-30: the row holds report "report period", from D1 and to D2
def test_frozen_show_recomputes_the_period_on_its_from_and_to(self) -> None:
    # A2b-27: frozen show <id> -> frozen, differences, and changed; the report of now covers
    # the from and the to of the frozen document, whatever the period of today
def test_a_report_of_another_action_does_not_compare_with_a_frozen_period(self) -> None:
    # report timesheet and report day over D1..D2 show no differences against it
def test_a_period_compares_only_with_the_latest_frozen_period_of_the_same_days(self) -> None:
    # a frozen report period of D1..D2 and one of D1..D3: report period D1..D2 compares with
    # the first only; a later frozen report period of D1..D2 wins over the earlier
```

- `tests/test_reports_output.py`: the store `frozen_period_report` (a `report period` frozen on D1..D2 and a
  later event of day D2) gives the four files of `frozen list` and of `frozen show <id>`, in English and in
  Italian; the identifier comes from `fixture_uids`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Keep and read the period.** `frozen.py`: the command joins `FROZEN_ACTIONS`, with the keys it always
  writes and the two keys of days it never writes; the rule "at least one day" of the commands of days becomes, for
  `report period`, a `from` that does not come after its `to`; `frozen_list` and `latest_frozen_period` read the period
  of the document; `latest_frozen_by_day` reads no `report period`, because it holds no day (`command-line.md` › Frozen
  reports). The kinds of the keys that 0.1.0 and 0.1.1 know stay as they are, so those versions read the frozen `report
  period` as one (› Frozen reports, last sentence). `_DOCUMENT_KINDS` gains the kinds of the keys of a `report period`
  that a consumer reads: `from` and `to` texts of a day, `week` a text or null, `list_price_totals` an object from a
  text to a decimal text or null, and the rows of `tokens` and `list_price_cost` with their locators as texts or null,
  so that a frozen file whose `from` is not a day stops as `FrozenReportUnreadable`, not in `date.fromisoformat`
  (`reports/frozen.py` reads every key it uses through its kind). These keys are new with `report period`: no record or
  document of 0.1.1 holds them, and `_RECORD_KEYS` and the checks of a shipped record do not change.
  `report_actions.py`: `report_period` with `--freeze` keeps its JSON document through `_freeze`, as `_report` does,
  from `kept = configured(Outcome(...), person)`, so the file holds the warnings of `--json` (T1.1); `frozen_show`
  builds the report of now with `report_period_of` and the parameters, rules, and dated facts of now, then the rows of
  `changed`. The figure rows of a period are T1.18; the grouping by `label_key` of a frozen `report period` is T2.19.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.15a: `reports`, `language` — the summary and the method on the reports of a day

**Spec:** `command-line.md` › Output ("A report for a person (Phase 2), the output of `report timesheet`, `report day`,
`report period`, `timesheet show`, and `frozen show`, has three parts, in this order"; "a figure that they name and the
document does not hold is added to the document"), › Reports ("The summary of `report timesheet` (Phase 2) gives the
period, the number of its measured days and of its declared days, and the human time of the period";
"The summary of `report day` (Phase 2) gives the day, its state, the total human time of the person, the measured human
time with manual entries, the agent time of the day with its parallel ratio, and the blocked time"; "The summary of
`timesheet show <day>` (Phase 2) gives the day, the state of the day, the total human time of the day, and the sum of
the proposed values"), › Frozen reports ("The summary of `frozen show` (Phase 2) is that of the frozen
report, beside its differences against a report of now"), › JSON documents (`report timesheet`, `report day`,
`timesheet show`, `frozen show`); `metrics.md` › Declared values, › Uncertainty; `GLOSSARY.md` › Summary, › Method.
**Covers:** behaviours —; debt —; criteria P1-9 (kept); depends on T0.20, T0.21, T0.22, T0.23, T0.24, T0.28, T1.15,
T1.17, D39; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/documents.py`,
  `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/language.py`
- Modify: `docs/spec/command-line.md` (› JSON documents): the row `report timesheet` gains the six keys of its
  summary, each with its meaning (Step 4)
- Modify tests: `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_frozen_files.py`,
  `tests/test_language.py`, `tests/fixtures/text/day-en.txt`, `tests/fixtures/text/timesheet-en.txt`,
  `tests/fixtures/text/timesheet_day-en.txt`, `tests/fixtures/text/timesheet-it.txt`, and the expected files of
  `report timesheet` (with and without `--freeze`), `report day` (with and without `--freeze`), `timesheet show`, and
  `frozen show`, text and JSON, of `tests/fixtures/expected/{en,it}/`

**Interfaces:**
- Produces: `_parts(document: dict, language: str, machine_labels: Mapping[str, str]) -> tuple[list[list[str]],
  list[list[str]], list[list[str]]]` (`reports/text.py`): the summary, the tables, and the method of the document of
  any command of the four, in the dispatch of `_sections` — `days`, `person`, `context`, and `list_price_totals` —,
  which `_sections` now joins; `_frozen` interleaves them for `frozen show`: the title line, the summary of the frozen
  report, its tables, the tables of `differences` and `changed`, then its method and last the note
  `method_frozen_differences`; `_summary` and `_method` read the shape of the document as `_sections` does; the
  document of `report timesheet` gains, at its top level, `measured_days` and `declared_days` (whole numbers) and the
  human time of the period under the four keys of a holder of `report period` — `total`, `measured`,
  `with_manual_entries`, `declared`, in whole seconds, as the days add up —, which `timesheet_document` writes
  (`reports/documents.py`) and `_DOCUMENT_KINDS` reads (`reports/frozen.py`; not `_ALWAYS_WRITTEN`, because a frozen
  report of an earlier version holds none of them); the other three commands add no key — their summaries name `day`,
  `state`, `total`, `proposed_total`, and the figures of `person`, which their documents hold —; the notes
  `method_proposed_value` (the proposal of a measured day
  at the timesheet granularity of the person), `method_presence_span`, and `method_frozen_differences` (what
  `frozen show` compares: the figures kept at the freeze with those of the report of now on the same days, under the
  report parameters, the rules, and the dated facts of now), in `NOTE_KEYS`.
- Uses: `_summary`, `_method`, `_period`, `_table`, `_duration`, `_decimal` (T1.15, T0.24) (`reports/text.py`);
  `_day_report`, `_timesheet`, `_day_sections`, `_frozen`, `_frozen_sections` (`reports/text.py`); `segment_machine`
  (`store`); `label`, `note` (`language`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_the_text_of_a_timesheet_has_three_parts_in_order(self) -> None:
    # render(timesheet document, "en") == _expected("timesheet-en"): the summary — the first
    # and the last day, the counts of measured days and of declared days, the four human
    # times of the period —, the sections of each day and those against the frozen reports,
    # the method

def test_the_summary_of_report_day_gives_the_day_and_the_figures_of_the_person(self) -> None:
    # a measured day: the human time as the total and as the human time with manual entries,
    # the agent time with its parallel ratio, the blocked time; a declared day: the declared
    # total beside the human time with manual entries

def test_the_summary_of_timesheet_show_gives_the_total_and_the_proposed_total(self) -> None:
    # the day, the state of the day, the total human time of the day, the sum of the proposed
    # values: day, state, total, proposed_total

def test_the_summary_of_frozen_show_is_that_of_the_frozen_report(self) -> None:
    # the title line, the summary of the kept document, its tables, the tables of
    # differences and changed, then the method of the frozen document and the note on the
    # differences last

def test_the_document_of_report_timesheet_holds_the_figures_of_its_summary(self) -> None:
    # two measured days and one declared day: measured_days 2, declared_days 1, and the four
    # human times of the period added over the days as `report period` adds them

def test_the_method_of_a_day_report_holds_its_notes_and_the_machines_read(self) -> None:
    # the notes in the order of the tables; on `timesheet show` the proposal and the presence
    # span; the idle gap, the machines read, the native log, and what the report does not claim
```

```python
# tests/test_frozen_files.py
def test_a_frozen_timesheet_without_the_figures_of_its_summary_is_read(self) -> None:
    # a file of `report timesheet` that holds none of the six keys reads as one
```

- `tests/test_reports_output.py`: every expected text file of `report timesheet` (also `report-timesheet-freeze`),
  `report day` (also `report-day-freeze`), `timesheet show`, and `frozen show` is written again with the summary and the
  method; the JSON files of `report timesheet` with the six keys.
- `tests/test_language.py`: every new note key holds both texts.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Hold the figures of the summary.** `reports/documents.py`: `timesheet_document` writes `measured_days`
  and `declared_days` — the days of `days` by their `state` — and the human time of the period under `total`,
  `measured`, `with_manual_entries`, and `declared`: each the sum over the days of its value, the human time with
  manual entries being `with_manual_entries_total` on a declared day and `total` on a measured day, as `report period`
  adds them (`command-line.md` › Reports; `metrics.md` › Declared values). `reports/frozen.py`: `_DOCUMENT_KINDS`
  reads the six keys — two whole numbers and four durations —, so that a frozen file that holds them is checked and one
  of an earlier version, which holds none, is read as before.
- [ ] **Step 4: The row of the specification.** `command-line.md` › JSON documents: the row `report timesheet` gains
  the six keys, each with its meaning as the other rows of the table give theirs — `measured_days` and `declared_days`
  (the days of `days` by their `state`, whole numbers), and `total`, `measured`, `with_manual_entries`, and `declared`
  (the human time of the period in whole seconds, each the sum over the days of its value: the total human time, the
  measured human time, the measured human time with manual entries, which is `with_manual_entries_total` on a declared
  day and `total` on a measured day, and the declared value of the declared days, as `report period` adds them).
- [ ] **Step 5: The three parts on each command.** `reports/text.py`: `_parts` gives the summary, the tables, and the
  method of a document by its shape, and `_sections` joins them; the tables are those of today, the tables against the
  frozen reports included. The summary: `report timesheet` — the first and the last day, the counts of measured days
  and of declared days, the four human times of the period; `report day` — the day and its state, the total human time
  of the person (`declared` on a declared day, `human_time` on a measured day), the human time with manual entries
  (`human_time`), the agent time with its parallel ratio, the blocked time; `timesheet show` — the day and the state
  of the day, the total human time of the day (`total`), the sum of the proposed values (`proposed_total`); then, on
  each, the warnings and the errors as in T1.15
  (`command-line.md` › Reports). The method: the notes of T1.15 in the order of the tables — on `timesheet show`
  `method_proposed_value` and `method_presence_span` after the agent time —, then `method_shares`, `method_not_added`,
  `method_idle_gap`, the line `Machines read` of the segments of the record, `method_native_log`, and
  `method_not_claimed`. `frozen show`: `_frozen` gives the title line, the summary of the frozen document, its tables,
  the tables of `differences` and `changed`, then its method with `method_frozen_differences` last; its coverage is
  that of the frozen record (`command-line.md` › Frozen reports).
- [ ] **Step 6: Write the expected files again, and read them against the rule.** Write again by hand, as T0.27 Step 3
  does: run each command on its fixture store in each language, read the output against the rule of the three parts,
  then save it as the file of `en/` and `it/` — every expected text file of the four commands, and the JSON files of
  `report timesheet`. The implementer reads each file against the rule before it lands: the summary first — no one
  figure in hours, no sum of human time and agent time, one line for each warning and each configuration error that
  leaves a figure incomplete, unknown, or provisional —, the tables, the method last with its notes in order, its
  machines read, its sentence on the native log, and what the report does not claim. A file that breaks the rule is a
  fault of the text of its command, not of the file: the code is corrected and the file is written again by the same
  rule, then read again; a file that breaks the rule never lands. The reviewer of the task reads the files again
  against the rule before the task is accepted.
- [ ] **Step 7: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 8: Checkpoint.**

### Task T1.15b: `reports`, `cli`, `language` — `--format markdown` and `html`: three renderings of one document

**Spec:** `command-line.md` › Form ("`report timesheet`, `report day`, `report period`, and `frozen show` take
`--format text|markdown|html` (Phase 2)"; "`--format` with `--json` stops the command with arguments that do not go
together, the exit code for wrong use"; "an output format (Phase 2) is `text`, `markdown`, or `html`"), › Output ("In
the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts of
the document, and the command writes none of them on standard error"; "in `text` the warnings and the configuration
errors go to standard error, as the first bullet says, and the notes stay in the text"), › Commands (the four rows
with `--format`), › Exit codes (`conflicting_arguments`; `wrong_value`); `GLOSSARY.md` › Output format;
`architecture.md` › Modules (the row `reports`).
**Covers:** behaviours —; debt —; criteria P1-9 (kept); depends on T1.15, T1.15a, T1.17, D40; marks —.

**Files:**
- Create: `src/ai_effort_ledger/reports/markdown.py`, `src/ai_effort_ledger/reports/html.py`
- Modify: `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/report_actions.py`,
  `src/ai_effort_ledger/language.py`, `docs/spec/architecture.md`
- Modify tests: `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`, `tests/test_language.py`,
  `tests/fixtures/expected/{en,it}/help_report-timesheet.txt`, `tests/fixtures/expected/{en,it}/help_report-day.txt`,
  `tests/fixtures/expected/{en,it}/help_report-period.txt`, `tests/fixtures/expected/{en,it}/help_frozen-show.txt`
- Create: `tests/fixtures/expected/{en,it}/report-timesheet_measured_day.md`,
  `tests/fixtures/expected/{en,it}/report-timesheet_measured_day.html`,
  `tests/fixtures/expected/{en,it}/report-day_measured_day.md`,
  `tests/fixtures/expected/{en,it}/report-day_measured_day.html`,
  `tests/fixtures/expected/{en,it}/report-period_frozen_period.md`,
  `tests/fixtures/expected/{en,it}/report-period_frozen_period.html`,
  `tests/fixtures/expected/{en,it}/frozen-show_frozen_period_report.md`,
  `tests/fixtures/expected/{en,it}/frozen-show_frozen_period_report.html`

**Interfaces:**
- Produces: `--format` (`cli/arguments.py`) on the four readers — `report timesheet`, `report day`, `report period`,
  `frozen show` —: the choices of `OUTPUT_FORMATS = ("text", "markdown", "html")`, a default that the parser leaves
  out, and the help `help_option_format` (`HELP_KEYS`); `check_values` stops a line that gives both `--format` and
  `--json` on one of the four with `ConflictingArguments`, whose `arguments` are `["--format", "--json"]`, as it stops
  `--note` without `--freeze`; a value outside the three stops with `WrongValue`, which names `--format`, as the
  choices of `--headless-prompts` do; `Title(text: str)`, `Table(title: str | None, columns: tuple[str, ...], rows:
  tuple[tuple[str, ...], ...], numeric: tuple[bool, ...])`, and `Lines(lines: tuple[str, ...])` (`reports/text.py`, in
  `__all__`): what `_sections` gives today as lines, as values — a title line, a table with its title, a group of
  figure lines, or a note of one line —, `numeric` saying by column whether the text aligns it right, by the rule of
  `_table`; `sections(document: dict, language: str, machine_labels: Mapping[str, str]) -> list[Title | Table |
  Lines]` (`reports/text.py`, in `__all__`): the one source of the three renderings; `render(document: dict, language:
  str, machine_labels: Mapping[str, str] = {}) -> str` in `reports/markdown.py` and in `reports/html.py`;
  `render(document: dict, language: str, output_format: str = "text", machine_labels: Mapping[str, str] | None =
  None) -> str` (`reports/__init__.py`): the one entry, which gives the rendering of the format — that of `text.py`
  for `text`, as today —; `_outcome` passes `getattr(options, "format", "text")` and, in `markdown` and `html`, writes
  nothing on the standard error: there the summary holds every warning and every configuration error, those of
  `SUMMARY_CODES` and the errors first, then the others (`command-line.md` › Output).
- Uses: `_summary`, `_method`, `_parts`, `_period` (T1.15, T1.15a) (`reports/text.py`); `check_values` and the
  readers of the four commands (`cli/arguments.py`); `json_document` (`cli/output.py`); `label`, `note`, `help_text`
  (`language`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_the_sections_are_the_one_source_of_the_three_renderings(self) -> None:
    # for a document of each of the four commands: the cells of each table of the Markdown
    # and of the HTML — read with html.parser — equal those of the text table, title by
    # title and row by row; the lines of a Lines are the same three times

def test_markdown_and_html_hold_every_warning_and_error_in_the_summary(self) -> None:
    # a document with a warning of SUMMARY_CODES and one other: the summary of the Markdown
    # and of the HTML holds both, the first before the other; the text holds the first alone

def test_the_html_works_offline_and_escapes_the_names_of_the_person(self) -> None:
    # no "http:", "https:", "<script", "<link", "<img"; a project named <Alpha & Co> shows
    # escaped

def test_the_html_names_the_language_of_the_output(self) -> None:
    # <html lang="it"> and the Italian titles in Italian; lang="en" in English

def test_text_is_the_format_in_use_when_the_option_is_absent(self) -> None:
    # render(document, "en", "text") == render(document, "en"): the text of today
```

```python
# tests/test_cli.py
def test_format_with_json_stops_with_the_exit_code_for_wrong_use(self) -> None:
    # on each of the four commands: --format html --json -> exit code 2,
    # conflicting_arguments, values {"command": <the command>, "arguments": ["--format",
    # "--json"]}

def test_an_output_format_out_of_the_three_stops_with_wrong_value(self) -> None:
    # --format pdf -> exit code 2, wrong_value, {"key": "--format", "value": "pdf"}

def test_markdown_and_html_write_nothing_on_the_standard_error(self) -> None:
    # a world whose report warns: --format markdown -> the standard error is empty and the
    # document holds the sentence of the warning; without --format the line is on the
    # standard error
```

```python
# tests/test_reports_output.py
def test_report_timesheet_in_markdown_and_html(self) -> None:
    self._assert_output("report-timesheet_measured_day", "measured_day",
                        "report", "timesheet", "--from", support.FIXTURE_DAY_ONE.isoformat(),
                        "--to", support.FIXTURE_DAY_ONE.isoformat(), kinds=("md", "html"))

def test_report_day_in_markdown_and_html(self) -> None:
def test_report_period_in_markdown_and_html(self) -> None:
def test_frozen_show_in_markdown_and_html(self) -> None:
```

- `_assert_pair` gains the kinds `md` and `html` — `--format markdown` and `--format html`, the expected files `.md`
  and `.html`, and a standard error that is empty in both —, and builds the world at its first kind. The four files of
  the help gain `--format`, in English and in Italian.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The option.** `cli/arguments.py`: `--format` on the four readers, with the choices of
  `OUTPUT_FORMATS` and no value when the line gives none, so that the placeholder of the usage reads
  `text|markdown|html`; `check_values` stops `--format` given with `--json`; a value outside the three stops through
  the choices as `wrong_value` (`command-line.md` › Exit codes). `language.py`: `help_option_format` in both
  languages. The four help files are written again as the help files of T0.0a were.
- [ ] **Step 4: The sections as values.** `reports/text.py`: `sections` gives `Title`, `Table`, and `Lines` for the
  document of every command that the text draws, and `render` of the text draws them as today — the same lines, so
  no expected text file of T1.15 and T1.15a changes; a test runs the texts of the four commands on the fixture stores
  before and after the change and compares them.
- [ ] **Step 5: The two renderings.** `reports/markdown.py`: a title of level 1 — the command and its period or its
  day —; a `Title` a heading of level 2; a `Lines` one paragraph by line; a `Table` a table of GitHub Flavored
  Markdown — the labels, a row of `---` with `:---` on the left and `---:` on a numeric column, one row by entry —,
  a `|` in a cell as `\|`; UTF-8 and one line at the end. `reports/html.py`: one page — `<!DOCTYPE html>`, `<html
  lang="en">` or `lang="it"`, `<meta charset="utf-8">`, a `<title>`, one `<style>` whose rules serve the screen and
  the print, `<h1>` for the title of the document, `<h2>` for a `Title`, `<table>` for a `Table` with `<th>` for the
  labels and a class `number` on a numeric column, `<p>` for a `Lines` —, every text through `html.escape`, no
  `<script>`, no `<link>`, no `<img>`, and no address: the page works offline, and a browser prints it to PDF
  (`command-line.md` › Output). `reports/__init__.py`: `render` gives the rendering of the format;
  `cli/report_actions.py`: `_outcome` passes the format and, in `markdown` and `html`, writes no line on the
  standard error and gives the summary every warning and every configuration error.
- [ ] **Step 6: One sentence in the specification.** `architecture.md` › Modules: the row `reports` says that the
  sections of the document are the one source of its text, of its Markdown, and of its HTML (`markdown.py`,
  `html.py`), beside the JSON document (D40).
- [ ] **Step 7: Write the sixteen expected files by hand**, as T0.27 Step 3 does, each read against the rule of the
  three parts before it lands: by document — `report-timesheet_measured_day`, `report-day_measured_day`,
  `report-period_frozen_period` and `frozen-show_frozen_period_report`, each the command on its fixture store —, by
  format — `.md` and `.html` —, and by language — `en` and `it` —, under `tests/fixtures/expected/`: four documents,
  two formats, two languages.
- [ ] **Step 8: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 9: Checkpoint.**

### Task T1.18: `reports` — the differences of a period against its latest frozen `report period`

**Spec:** `command-line.md` › Reports (the paragraph on the differences: "in `report period`, for the totals of the
period"), › Frozen reports, › JSON documents (`frozen show`: the rows of a `report period`, which holds no `day`).
**Covers:** behaviours A2b-26; debt Q-59; criteria —; depends on T1.15, T1.17; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`
- Modify tests: `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.json`
- Create: `tests/fixtures/expected/en/report-period_frozen_period_report.txt`,
  `tests/fixtures/expected/en/report-period_frozen_period_report.json`,
  `tests/fixtures/expected/it/report-period_frozen_period_report.txt`,
  `tests/fixtures/expected/it/report-period_frozen_period_report.json`

**Interfaces:**
- Produces: `differences(frozen, current)` gives, for two documents of `report period`, the rows of the period:
  each figure of `person`, of each project (`project`), and of each work item (`project`, `work_item`) with no
  `day`; each element of `tokens` located by `model`, each element of `list_price_cost` by `model` and
  `currency`; `week` and `list_price_totals` with their figure and values alone; `_period_figures(document: dict)
  -> dict[tuple, tuple[dict, Any]]` (`reports/frozen.py`), the counterpart of `_figures_of` for a period; the
  text of `differences` gains the columns `model` and `currency`, shown only when a row holds them, with their
  labels in both languages. `cost_source` joins the locators in T2.17, and `text` in T2.19.
- Uses: `latest_frozen_period`, `report_period_of` (T1.17); `_figure_row`, `_record_changes`
  (`reports/frozen.py`); `_frozen_sections`, `_value_cell`, `_DURATIONS` (`reports/text.py`); `format_cost` (T1.15).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_reports.py
def test_the_differences_of_a_period_hold_no_day(self) -> None:
    frozen = {"command": "report period", "from": "2026-11-20", "to": "2026-11-21",
              "week": None, "list_price_totals": {"USD": "1.50"},
              "person": {"total": 3600, "tokens": [
                  {"model": "model-a", "measured": {"input": 10}, "declared": {}}]},
              "projects": [], "work_items": [], "record": _record()}
    now = {**frozen, "list_price_totals": {"USD": "1.80"},
           "person": {"total": 4200, "tokens": [
               {"model": "model-a", "measured": {"input": 12}, "declared": {}}]}}
    rows, changed = reports.differences(frozen, now)
    self.assertEqual(rows, [
        {"figure": "total", "frozen": 3600, "now": 4200},
        {"model": "model-a", "figure": "tokens",
         "frozen": {"model": "model-a", "measured": {"input": 10}, "declared": {}},
         "now": {"model": "model-a", "measured": {"input": 12}, "declared": {}}},
        {"figure": "list_price_totals", "frozen": {"USD": "1.50"}, "now": {"USD": "1.80"}}])
    self.assertEqual(changed, [])

def test_a_row_of_list_price_cost_is_located_by_model_and_currency(self) -> None:
def test_a_work_item_of_a_period_is_located_by_its_project_and_its_identifier(self) -> None:
def test_a_figure_that_one_period_document_alone_holds_is_a_difference(self) -> None:
    # a model that the report of now holds and the frozen one does not -> a row with "now" only

def test_the_text_of_a_period_difference_shows_costs_and_durations_in_their_forms(self) -> None:
    # invented: list_price_totals {"USD": "1.50"} -> {"USD": "1.80"} shows 1.50 and 1.80 in
    # English, 1,50 and 1,80 in Italian; declared_agent_time 0 -> 3600 shows 0:00 and 1:00;
    # the model and the currency of a row of list_price_cost stay text
```

```python
# tests/test_cli.py
def test_report_period_shows_the_differences_against_its_frozen_period(self) -> None:
    # A2b-26: freeze D1..D2, add a manual entry of D2, report period D1..D2 -> differences
    # and changed in the JSON document and in the text, after the tables of the families and
    # before the method; a second report period D1..D2 --freeze -> its file holds no
    # differences and no changed, and frozen list reads both files (exit code 0)
def test_a_period_that_no_frozen_period_holds_shows_no_differences(self) -> None:
    # D1..D3 against a frozen D1..D2 -> no key differences, no key changed
```

- `tests/test_reports_output.py`: `report period --from D1 --to D2` and `frozen show <id>` on the store
  `frozen_period_report` (T1.17), text and JSON, in English and in Italian (Q-59).
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Compare the totals of the period.** `frozen.py`: `differences` takes, for two documents of `report
  period`, the figures of `_period_figures` in place of the days; the rows follow the walk order of `_period_figures` —
  `person`, then `projects`, then `work_items`, then `week` and `list_price_totals`, an order of the walk and not of the
  keys of the document —, then the figures that only the document of now holds (`command-line.md` › JSON documents,
  `frozen show`). `report_actions.py`: `report_period` computes `differences` and `changed` against
  `latest_frozen_period` of its own first and last day before its own freeze, so they never compare with its own file,
  and joins them to its outcome only, never to the kept document, as `_report` does: `_NEVER_KEPT` refuses a frozen file
  that holds them (`command-line.md` › Frozen reports). `text.py`: the table of the differences shows the columns of the
  keys that its rows hold; `declared_agent_time` joins `_DURATIONS`; a leaf of `list_price_totals`, and a leaf
  `measured` or `declared` of `list_price_cost`, shows through `format_cost` (T1.15) in the language of the output, so
  `_value_cell` takes the leaf name and the language; the model and the currency stay text (`command-line.md` › Output).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T1.19: `tests` — the scenarios of P2.1, computed by hand

**Spec:** `architecture.md` › Tests (scenario tests; invented shipped rows); `product.md` › Phase 2 (criterion 5);
`metrics.md` › Calendar time, › Cost, › Attribution; `configuration.md` › Format (the layers of the price table),
› Matching (the work-item rule); ADR 0033.
**Covers:** behaviours —; debt —; criteria C5; depends on T1.4b, T1.18; marks [gate] G4.

**Files:**
- Modify tests: `tests/test_scenarios.py`

**Interfaces:**
- Produces: no name of the package; the scenarios run on the core, through `support.scenario`, `attribute`, the
  functions of `declared` (T1.7), and `cost` with invented shipped rows passed to `PriceTable` and `ProviderTable`
  (`architecture.md` › Tests: no expected value holds a price of a release).
- Uses: `support.scenario`, `support.scenario_days`; `WorkItemRule` (T1.4a); `annotations.event_buckets` with
  the work-item rules (T1.4b); `metrics.token_usage` (T1.5); `declared.work_days`,
  `declared.calendar_time` (T1.7); `cost.PriceTable`, `cost.ProviderTable`, `cost.list_price_costs`,
  `cost.list_price_figures` (T1.8–T1.10).

- [ ] **Step 1: Write the failing tests**, each value computed by hand in its docstring:

```python
class PriceFactors(unittest.TestCase):
    """One output of model-a with input 2,000, output 1,000, cache_read 10,000 tokens and
    speed `fast`; the row prices input "3", output "15", cache_read "0.3" per million and
    speed fast "6", standard "1": (6,000 + 15,000 + 3,000) / 1,000,000 x 6 = 0.144."""

    def test_the_multiplier_of_a_value_multiplies_every_token_price(self) -> None:
        costs = _priced([_agent_output("2026-11-20T10:00", input=2000, output=1000,
                                 cache_read=10000, speed="fast")], _ROWS_WITH_SPEED)
        self.assertEqual(costs, [Decimal("0.144")])


class ThresholdRow(unittest.TestCase):
    """Rows of model-a: without a threshold input "3", output "15"; above 200,000 input
    "6", output "22.5", cache_read "0.6". An output of input 150,000, cache_read 60,000,
    output 2,000 has an input length of 210,000: (150,000 x 6 + 2,000 x 22.5 + 60,000 x
    0.6) / 1,000,000 = 0.981. An output of input 200,000 and output 1,000 is not above the
    threshold: (200,000 x 3 + 1,000 x 15) / 1,000,000 = 0.615."""

    def test_the_output_above_the_threshold_takes_the_row_with_the_threshold(self) -> None:
    def test_an_output_at_the_threshold_takes_the_row_without_one(self) -> None:


def _row(model: str, currency: str, first: date, tokens: dict[str, str],
         line: int = 0) -> PriceRow:
    """An invented price row of provider-a.example with no threshold, request, or factor."""
    return PriceRow("provider-a.example", model, currency, first, None, tokens, {}, {}, line)


_PROVIDERS = (ProviderRow("model-a", "provider-a.example", date(2026, 1, 1), 0),
              ProviderRow("model-b", "provider-a.example", date(2026, 1, 1), 0))
_SHIPPED = (_row("model-a", "USD", date(2026, 11, 1), {"input": "3", "output": "15"}),)
_ROWS_OF_THE_PERSON = (_row("model-a", "USD", date(2026, 11, 20), {"output": "12"}, 5),
                       _row("model-a", "EUR", date(2026, 11, 22), {"input": "2"}, 9))
_TWO_CURRENCIES = (_row("model-a", "USD", date(2026, 1, 1), {"input": "3"}),
                   _row("model-b", "EUR", date(2026, 1, 1), {"input": "2"}))


def _costs(outputs: Sequence[Event], shipped: Sequence[PriceRow],
           person_rows: Sequence[PriceRow] = ()) -> cost.OutputCosts:
    """The list-price costs of the outputs over the invented shipped rows and the rows of
    the person, on the local days of UTC."""
    person = _person()._replace(prices=tuple(person_rows))
    return cost.list_price_costs(outputs, cost.PriceTable(person, shipped),
                                 cost.ProviderTable(person, _PROVIDERS),
                                 support.scenario_days())


def _sums(outputs: dict[Bucket, list[Event]]) -> dict[tuple[str, str | None], Decimal]:
    """The list-price cost of each model and currency added over the buckets: the figure
    of the person that the parts give, priced on _TWO_CURRENCIES."""
    given = _costs([one for held in outputs.values() for one in held], _TWO_CURRENCIES)
    rows = cost.list_price_figures(given.costs, {
        bucket: [events.event_key(one) for one in held] for bucket, held in outputs.items()})
    sums: dict[tuple[str, str | None], Decimal] = {}
    for figure in (one for figures in rows.values() for one in figures):
        key = (figure.model, figure.currency)
        sums[key] = sums.get(key, Decimal("0")) + figure.cost
    return sums


class RowOfThePersonBetweenItsDates(unittest.TestCase):
    """A shipped row of model-a from 2026-11-01, USD: input "3", output "15". A row of the
    person from 2026-11-20, USD: output "12". An output of 1,000,000 input and 1,000,000
    output tokens costs 3 + 15 = 18 on 2026-11-19 and 3 + 12 = 15 on 2026-11-21; a second
    row of the person from 2026-11-22 in EUR, input "2" alone, replaces the whole shipped
    row, so the output of 2026-11-23 has no price for output: unknown, model_without_price
    names output."""

    def test_the_row_of_the_person_wins_between_its_dates(self) -> None:
        outputs = [_agent_output(f"2026-11-{day}T10:00", input=1000000, output=1000000)
                   for day in (19, 21, 23)]
        given = _costs(outputs, _SHIPPED, _ROWS_OF_THE_PERSON)
        self.assertEqual([given.costs[events.event_key(one)].cost for one in outputs],
                         [Decimal("18"), Decimal("15"), None])
        self.assertEqual(given.warnings, [{"code": "model_without_price", "values": {
            "model": "model-a", "unpriced": ["output"]}}])


class CalendarTimeAndActiveDays(unittest.TestCase):
    """Work item T-14 of project-a; the local days are those of UTC (support.scenario_days).
    An interval annotation of T-14, written at 2026-11-17T09:00Z, from 2026-11-18T09:00Z to
    2026-11-20T12:00Z. Two sessions, each with a prompt at 10:00 and one at 10:05: on
    2026-11-18 and on 2026-11-20, the events of work that the annotation gives T-14; no event
    on 2026-11-19, which the interval holds: an annotation records no work. A manual entry of
    T-14 on 2026-11-24 from 09:00 to 10:00; no work on 2026-11-21, 22, 23. Calendar time
    2026-11-18 to 2026-11-24: 7 days; active days 3. A report of 2026-11-18 to 2026-11-20
    shows the same three figures, because they cover the whole history; a later manual entry
    of T-14 on 2026-11-26 from 09:00 to 10:00 extends the calendar time to 9 days and the
    active days to 4."""

    def test_calendar_time_and_active_days_cover_the_whole_history(self) -> None:
        self.assertEqual(_calendar_of_t14([_ENTRY_24]), declared.CalendarTime(
            date(2026, 11, 18), date(2026, 11, 24), 3))
        self.assertEqual(_calendar_of_t14([_ENTRY_24, _ENTRY_26]), declared.CalendarTime(
            date(2026, 11, 18), date(2026, 11, 26), 4))


_NOTE_T14 = _note(_at(17, 9, 0), "note-t14", project="project-a", work_item="T-14",
                  start=_at(18, 9, 0), end=_at(20, 12, 0))
_ENTRY_24 = _entry(_at(24, 9, 0), _at(24, 10, 0), "entry-24", "additional", _at(24, 18, 0),
                   project="project-a", work_item="T-14")
_ENTRY_26 = _entry(_at(26, 9, 0), _at(26, 10, 0), "entry-26", "additional", _at(26, 18, 0),
                   project="project-a", work_item="T-14")


def _calendar_of_t14(entries: list[Event]) -> declared.CalendarTime:
    """The calendar time of T-14: the sessions of 2026-11-18 and 2026-11-20, _NOTE_T14, and
    the manual entries given."""
    sessions = [[_prompt(_at(day, 10, 0)), _prompt(_at(day, 10, 5))] for day in (18, 20)]
    read, _, local = support.scenario(sessions, [_NOTE_T14], entries)
    session_events = [event for event in read if event["source"] != "ledger"]
    buckets, _ = annotations.event_buckets(session_events, [_NOTE_T14], _person(), local)
    days_of = declared.work_days(session_events, buckets, local, False)
    for bucket, more in declared.entry_work_days(entries, [], set(), [], local).items():
        days_of.setdefault(bucket, set()).update(more)
    return declared.calendar_time(days_of)[("project-a", "T-14")]


class WorkItemFromTheBranch(unittest.TestCase):
    """Criterion 5, ADR 0033. The rule `branch = "feat-*"`, with no work item. Sessions of
    the repository example.org/team/product on the branch feat-sample: on 2026-11-18 from
    10:00 to 10:30 and on 2026-11-20 from 10:00 to 10:30 and from 14:00 to 14:30; one
    session on the branch main on 2026-11-19. An interval annotation of 2026-11-20 from
    10:00 to 11:00 gives the work item T-14 and no project, so it wins over the rule there.
    Work item feat-sample: events of work on 2026-11-18 and 2026-11-20 (the session of
    14:00); calendar time 2026-11-18 to 2026-11-20, 3 days; active days 2. Work item T-14:
    2026-11-20 alone, 1 day, 1 active day. The session on main gives no work item: its time
    stays in the part of the project with no work item. Each work item belongs to the
    project example.org/team/product."""

    def test_the_rule_gives_the_branch_and_the_annotation_wins(self) -> None:
    def test_calendar_time_and_active_days_of_the_two_work_items(self) -> None:


class TokensAndCostAddUpOverTheBuckets(unittest.TestCase):
    """Two projects and the unattributed bucket, outputs of two models in two currencies:
    for each model and currency the parts add up to the person, and the period of two days
    is the sum of its two days (criterion 2). The rows price input per million: model-a "3"
    USD, model-b "2" EUR. On 2026-11-20: project-a, model-a 1,000,000 (3 USD); project-b,
    model-b 1,000,000 (2 EUR). On 2026-11-21: the unattributed bucket, model-a 2,000,000
    (6 USD); project-a, model-b 500,000 (1 EUR). The person: model-a 3,000,000 tokens and
    3 + 6 = 9 USD, model-b 1,500,000 tokens and 2 + 1 = 3 EUR."""

    def test_each_model_and_currency_adds_up_over_the_buckets_and_the_days(self) -> None:
        day_one = {("project-a", None): [_agent_output("2026-11-20T10:00", input=1000000)],
                   ("project-b", None): [_agent_output("2026-11-20T11:00", model="model-b",
                                                 input=1000000)]}
        day_two = {declared.UNATTRIBUTED: [_agent_output("2026-11-21T10:00", input=2000000)],
                   ("project-a", None): [_agent_output("2026-11-21T11:00", model="model-b",
                                                 input=500000)]}
        both = {bucket: day_one.get(bucket, []) + day_two.get(bucket, [])
                for bucket in {**day_one, **day_two}}
        self.assertEqual(_sums(day_one), {("model-a", "USD"): Decimal("3"),
                                          ("model-b", "EUR"): Decimal("2")})
        self.assertEqual(_sums(day_two), {("model-a", "USD"): Decimal("6"),
                                          ("model-b", "EUR"): Decimal("1")})
        self.assertEqual(_sums(both), {("model-a", "USD"): Decimal("9"),
                                       ("model-b", "EUR"): Decimal("3")})
        self.assertEqual(
            metrics.summed_token_usage(metrics.token_usage(held) for held in both.values()),
            {"model-a": {"input": 3000000}, "model-b": {"input": 1500000}})
```

- `_agent_output(instant, model="model-a", **tokens_and_factors)` and `_priced` are the helpers of `PriceFactors`: an
  invented agent output with an event key of its own, and its costs in order. The names that the block uses come
  from `cost` (T1.8–T1.10), `metrics` (T1.5), `declared` (T1.7), `PriceRow`, `ProviderRow` (T1.4), and `Bucket`,
  `annotations` (`attribution`).

- The change of time zone inside the period is the scenario of T1.7
  (`test_calendar_time_across_a_change_of_time_zone`); this task keeps it and adds none of the same kind.
- `WorkItemFromTheBranch` computes over 2026-11-18 to 2026-11-20, which holds every event of the scenario; the test
  of a first session before the period is in T1.6 (`test_the_whole_history_of_a_work_item_that_only_a_rule_gives`).
- [ ] **Step 2: Run and see it fail** — or, where a rule already holds, see each value pass for the reason in its
  docstring, by reading the code it runs.
- [ ] **Step 3: Correct the code that a scenario contradicts**, in the task of its rule, with the sentence of
  `metrics.md` or `configuration.md` that the scenario computes; a scenario that contradicts the spec itself is a
  divergence to flag, not to resolve (CLAUDE.md › Documents).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.** Gate G4 (end of Milestone 1): the owner says whether to push the branch; after a push,
  the six jobs of the workflow pass on GitHub before the first task of M2 starts. Stop here until the owner answers.


## Milestone 2 — P2.2: declared usage, actual cost and the division of a subscription, labels

Gates: G4 — the owner says whether to push the branch after the milestone; the six jobs of the workflow pass before
the next task.

### Task T2.1: `events`, `index` — schema version 3: the kind `declared_usage`

**Spec:** `event-schema.md` › Kinds (the row `declared_usage`), › Fields (the rows `schema_version`, `duration`, `cost`,
`currency`), › Encoding ("`3` for declared usage and for a manual entry without an interval"), › Keys and invariants
(the bullet that begins "A declared usage (Phase 2) holds at least one of", and the bullet of the companion fields);
`architecture.md` › Local index; ADR 0023, ADR 0035.
**Covers:** behaviours A2b-49, A2b-50, A2c-19; debt Q-53 (the half of the reader); criteria C6; depends on T0.2, T0.16,
D10, D17, D38; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/events.py`, `tests/test_events.py`
- Modify: `src/ai_effort_ledger/index.py`, `tests/test_index.py`

**Interfaces:**
- Produces: `SCHEMA_VERSION = 3`; `NEEDS_COMPANION: dict[str, dict[str, str]]`, by kind, the field and the field it
  needs: `{"declared_usage": {"tokens": "model", "cost": "currency", "currency": "cost", "start": "end",
  "end": "start"}}`; `drop_unpaired_fields(event: Event) -> Event` (a copy without the fields whose companion the
  event does not hold); `decode_line` runs it on `known` (T0.16), so a field without its companion is in neither
  `Decoded.event` nor `Decoded.known`.
- Uses: `lowest_version(kind: str, fields: Iterable[str]) -> int` (T0.2 gives `1`, and `2` with `token_parts`; this task
  adds the branch that gives `3`); `Decoded.known` (T0.16); `ledger_event`; `writer_version` (`events`);
  `_ensure_schema` and `_wipe` of `index`, which write the writer version into `meta` from this task on; in the tests
  `sample_event` and `NEWER` of `tests/test_events.py`, and `_ledger_event`, `MACHINE`, `NOVEMBER`, and `INGESTED` of
  `tests/test_index.py`.

- [ ] **Step 1: Write the failing tests**:

```python
MACHINE = "0d5b3f52-9d8a-4c1e-b6e7-2a4f8e1d3c90"
"""The machine of `sample_event`."""

def test_declared_usage_takes_the_lowest_version_3(self):
    usage = events.ledger_event("declared_usage", "human", MACHINE,
                                support.utc("2026-12-01T09:00"),
                                {"tool": "claude-code", "duration": 1800})
    self.assertEqual(usage["schema_version"], 3)

def test_version_3_reads_a_declared_usage(self):
    decoded = events.decode_line(events.encode_event(sample_event(
        schema_version=3, source="ledger", kind="declared_usage", actor="human",
        project="project-a", work_item="work-item-a", duration=3600, model="model-a",
        tokens={"input": 10}, cost="12.50", currency="EUR")))
    self.assertEqual(decoded.state, "event")
    self.assertFalse(decoded.newer)
    self.assertEqual((decoded.event["duration"], decoded.event["cost"]), (3600, "12.50"))

def test_an_unknown_kind_of_version_3_is_broken(self):
    self._broken_of(schema_version=3, kind="future_kind")

def test_reader_ignores_a_field_held_without_its_companion(self):
    usage = {"schema_version": 3, "source": "ledger", "kind": "declared_usage", "actor": "human",
             "tool": "claude-code", "project": "project-a"}

    def read(**fields: Any) -> events.Event:
        return events.decode_line(
            events.encode_event(sample_event(**{**usage, **fields}))).event

    self.assertNotIn("tokens", read(duration=60, tokens={"input": 10}))
    self.assertIn("model", read(duration=60, model="model-a"))
    self.assertNotIn("cost", read(duration=60, cost="1.50"))
    self.assertNotIn("currency", read(duration=60, currency="EUR"))
    self.assertNotIn("start", read(start="2026-12-01T08:00:00.000Z"))
    self.assertNotIn("end", read(end="2026-12-01T09:00:00.000Z"))
    both = read(start="2026-12-01T08:00:00.000Z", end="2026-12-01T09:00:00.000Z")
    self.assertEqual((both["start"], both["end"]),
                     ("2026-12-01T08:00:00.000Z", "2026-12-01T09:00:00.000Z"))

# an annotation of version 1 with `start` alone keeps it
def test_companion_rule_leaves_the_phase_1_kinds_alone(self):

# `test_schema_version_2_is_written_and_version_1_is_read` (`tests/test_events.py:134`),
# renamed: `SCHEMA_VERSION == 3`, and a `sample_event` of version 1 and one of version 2 each
# decode as ("event", False) unchanged
def test_schema_version_3_is_known_and_versions_1_and_2_are_read(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Make the ledger know version 3** (`event-schema.md` › Encoding, › Keys and invariants). `SCHEMA_VERSION
  = 3`; its docstring names what version 3 adds: declared usage, and the manual entry without an interval, whose
  branch of `lowest_version` T2.4a writes. The branch `3` of `lowest_version` covers `declared_usage` (D38). The
  reader knows the kind and its fields since Phase 1, so `KINDS`, `FIELDS`, `FIXED_VALUES`, and `ENCODINGS` change
  nothing. `NEEDS_COMPANION` holds the five pairs of the kind, as the page names them. After the line has passed the
  checks of the encoding, `decode_line` runs `drop_unpaired_fields` on `known` (T0.16: the event of a line in state
  `event`, and the field `known` of a left-out line, whose `event` stays `None`): for the kind of the event, each
  field of `NEEDS_COMPANION` whose companion is absent goes (D17); the rule holds for this kind only, as the page
  says. Beyond `REQUIRED_FIELDS` and the encoding table, the reader checks no field that a kind needs: "at least one
  of" is a check of the command that writes (T2.4).
- [ ] **Step 4: Build the local index again on another version of the ledger** (`architecture.md` › Local index; D10).
  An index keeps the reading of the reader that wrote it: a line of a newer schema version with a value that the reader
  does not know is a left-out row with no key, and one whose kind and values it knows is a kept event with `newer`
  set; a kept event or the `known` of a left-out row (T0.16) holds only the fields that the reader knew, so the index
  that an earlier version of the ledger wrote reads a declared usage of version 3 as a newer line and keeps its
  `newer_schema_version` warning after the upgrade. Write the failing test first (`tests/test_index.py`, class
  `TestUpdate`, beside `test_other_format_rebuilds`):

```python
def test_another_version_of_the_ledger_builds_the_index_again(self):
    with support.TemporaryFolder() as store_folder:
        index = LocalIndex(store_folder / "index.sqlite")
        usage = _ledger_event("2026-11-30T10:00:00.000Z", "usage-uid", kind="declared_usage",
                              duration=3600, currency="EUR", cost="12.50")
        store.append_events(store_folder, MACHINE, [usage], NOVEMBER)
        index.update(store_folder)
        # the index as an earlier version of the ledger left it: the declared usage of
        # version 3 is a kept event whose line is newer, because the reader of that version
        # knows its kind and its fields and not its version (T0.16)
        tamper = sqlite3.connect(store_folder / "index.sqlite")
        tamper.execute("UPDATE meta SET writer_version = '0.0.0'")
        tamper.execute("UPDATE lines SET newer = 1")
        tamper.commit()
        tamper.close()
        purges = store.PurgeSet.from_events([])
        self.assertTrue(index.has_newer())
        second = index.update(store_folder)
        self.assertEqual(second.lines_read, 1)
        self.assertFalse(second.newer)
        self.assertFalse(index.has_newer())
        self.assertEqual(index.ledger_event_by_uid("usage-uid", purges=purges),
                         {**usage, "ingested_at": INGESTED})
        # the index as 0.1.1 left it: `meta` has no column `writer_version`
        tamper = sqlite3.connect(store_folder / "index.sqlite")
        tamper.execute("DROP TABLE meta")
        tamper.execute("CREATE TABLE meta (format INTEGER NOT NULL)")
        tamper.execute("INSERT INTO meta (format) VALUES (?)", (INDEX_FORMAT,))
        tamper.commit()
        tamper.close()
        third = index.update(store_folder)
        self.assertEqual(third.lines_read, 1)
        self.assertEqual(index.ledger_event_by_uid("usage-uid", purges=purges),
                         {**usage, "ingested_at": INGESTED})
        index.close()
```

  Run and see it fail. Then `src/ai_effort_ledger/index.py`: the table `meta` gains `writer_version`, the writer version
  of the ledger that wrote the index (`events.writer_version()`), written at each build (the row that `_ensure_schema`
  inserts and the row that `_wipe` writes); `_ensure_schema` gives True — the wipe and the build again that exist — when
  the `format` of `meta` differs from `INDEX_FORMAT`, as today, when the column is missing, or when its value differs
  from the writer version of the running ledger; the docstrings of `_ensure_schema` and `_wipe` follow. One mechanism:
  `_ensure_schema` reads the columns of `meta` by `PRAGMA table_info(meta)` and gives True when `writer_version` is
  missing; its `CREATE TABLE IF NOT EXISTS meta` holds both columns; `_wipe` drops `meta` and creates it with both
  columns before its `INSERT`. "Differs", not "is lower": the index of a later ledger is then built again under an
  earlier ledger that knows the column. A build again of the whole index, not a new reading of the rows `newer = 1`
  alone: this task changes the reading of rows `newer = 0` too (`drop_unpaired_fields` on `declared_usage`), the build
  again covers the case from version 1 to 2 and the change of row of T0.16, it uses a path that exists, and it costs one
  build again by change of version. The trigger is the writer version of the index, not the schema version alone
  (`architecture.md` › Local index): a release that changes the reader and keeps its schema version builds the index
  again too, as T0.1 tightens the reader while no task before this one raises the schema version. `INDEX_FORMAT` stays 1
  (D10): between two tasks of one version, where the writer version does not change, it stays the trigger for a change
  of the tables. `architecture.md` › Local index needs no edit: its sentence is on `HEAD`.
- [ ] **Step 5: Run and see it pass**, then the full suite and `python -I tests/style.py`. The tests of a newer version
  take `NEWER = SCHEMA_VERSION + 1` (`tests/test_events.py:12`; `tests/test_index.py:323,339` and
  `tests/test_selection.py:315,328` build theirs the same way), so they move with the constant and need no edit. The
  one exception is `test_schema_version_2_is_written_and_version_1_is_read` (`tests/test_events.py:134`), which pins
  `SCHEMA_VERSION == 2`: it becomes `test_schema_version_3_is_known_and_versions_1_and_2_are_read` (Step 1). The
  test of the writer rule that T0.2 wrote, `test_lowest_version_follows_the_fields`, pins
  `declared_usage` at `1` in M0; this task flips that line to `3`.
- [ ] **Step 6: Checkpoint.**

### Task T2.2: `configuration`, `cli` — the reader of `[[label_key]]` and `config add label-key`

**Spec:** `configuration.md` › Format (the row `[[label_key]]`), › Writes; `command-line.md` › Configuration entries
(`label-key`), › Form (a label); `metrics.md` › Attribution (Labels: the allow-list).
**Covers:** behaviours A2a-27, A2c-20 (the part `config add label-key`); debt Q-45 (the part `config add label-key`);
criteria C9; depends on T1.1, T1.4a; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`,
  `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/__init__.py`,
  `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_configuration.py`, `tests/test_cli.py`,
  `tests/fixtures/expected/en/help_config-add.txt`,
  `tests/fixtures/expected/it/help_config-add.txt`

**Interfaces:**
- Produces: `PersonConfiguration.label_keys: tuple[str, ...] = ()` at the end, after `work_item_rules` (T1.4a; D13)
  (the allow-list of label keys, in the order of the file; a tuple, as `warnings` is, because a default is shared);
  `is_label_key(text: str) -> bool` in `configuration/forms.py` (a non-empty text that holds no `=`): one check for
  the reader, `config add label-key`, and the `--label` values of T2.3; `ENTRY_KEYS["label_key"] = ("key",)`;
  `_CHECKS["label_key"] = {"key": is_label_key}`; the option `--key <label key>` of `config add`; the help key
  `help_option_key`.
- Uses: from T1.1, the reader rule of `configuration_entry_unknown` (a key inside an entry that the entry does not take
  is left out whole) and `PersonConfiguration.warnings`; `_entries`, `_text`, `ConfigurationUnreadable`, `_LATER_PHASE`,
  `_ENTRY_KEYS` (`configuration/person.py`); `append_entry`, `basic_string`, `WrongValue` (`configuration/writes.py`);
  `_OPTION_KEYS`, `_REQUIRED`, `_values`, `_entries` (`cli/store_actions.py`); `_ENTRY_NAMES`, `declare`, `help_text`,
  `HELP_KEYS` (`cli/arguments.py`, `language.py`).

- [ ] **Step 1: Write the failing tests**:

```python
_LABELS = _MINIMAL + """
[[label_key]]
key = "team"

[[label_key]]
key = "feature"
"""

def test_label_keys_are_the_allow_list_in_the_order_of_the_file(self) -> None:
    with support.TemporaryFolder() as folder:
        self.assertEqual(_person(folder, _LABELS).label_keys, ("team", "feature"))
    with support.TemporaryFolder() as folder:
        self.assertEqual(_person(folder, _MINIMAL).label_keys, ())

def test_label_key_of_another_form_is_unreadable(self) -> None:
    # `key = "a=b"` and a [[label_key]] without `key`: unreadable at the line of the entry (line 5)
    for text in ('[[label_key]]\nkey = "a=b"\n', "[[label_key]]\n"):
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_MINIMAL + "\n" + text, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 5})
    # one check for the command line too
    self.assertTrue(configuration.is_label_key("team"))
    self.assertFalse(configuration.is_label_key("team=x") or configuration.is_label_key(""))
```

In `tests/test_cli.py::TestStoreActions.test_config_add_each_entry`: the case
`(["label-key", "--key", "team"], {"entry": "label_key", "key": "team"})` joins `cases`, and the person read at the end
holds `person.label_keys == ("team",)`. New tests beside it:

```python
def test_config_add_label_key_with_an_equals_sign_exits_2(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        before = (world.store / PERSON_FILE).read_bytes()
        code, shown, _ = run_action(world, ["config", "add", "label-key", "--key", "team=x",
                                            "--json"], build_context(world))
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(shown)["error"]["values"], {"key": "--key", "value": "team=x"})
        self.assertEqual((world.store / PERSON_FILE).read_bytes(), before)   # nothing was appended

def test_config_show_lists_the_label_keys(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        for key in ("team", "feature"):
            code, _, error = run_action(world, ["config", "add", "label-key", "--key", key,
                                                "--json"], build_context(world))
            self.assertEqual(code, 0, error)
        code, shown, error = run_action(world, ["config", "show", "--json"],
                                        build_context(world))
        self.assertEqual(code, 0, error)
        # after the work-item rules (T1.4a), where its row stands in configuration.md ›
        # Format; in the order of the file
        self.assertEqual(json.loads(shown)["entries"][-2:],
                         [{"entry": "label_key", "key": "team", "layer": "person"},
                          {"entry": "label_key", "key": "feature", "layer": "person"}])
        code, shown, error = run_action(world, ["config", "show"], build_context(world))
        self.assertEqual(code, 0, error)
        self.assertIn("\nlabel_key key=team person\n", shown)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read the entry and write it** (`configuration.md` › Format, › Writes). The entry `label_key` leaves
  `_LATER_PHASE` and joins `_NAMED_KEYS` (the reader still accepts the key of the file), and gets its reader:
  `_ENTRY_KEYS["label_key"] = frozenset({"key"})`, so the rule of T1.1 leaves any other key of the entry out;
  `_label_key(entry, path, line) -> str` reads `key` with `_text` and refuses a text that holds `=` with
  `ConfigurationUnreadable` at the line of the entry; `PersonConfiguration` gains `label_keys` at its end, after
  `work_item_rules`, `()` by default (D13). On the command line: `ENTRY_KEYS["label_key"] = ("key",)`,
  `_CHECKS["label_key"]` holds `is_label_key`, `arguments.py` declares `--key` for `config add` (no reader: the text
  stays as typed), `store_actions.py` adds `"key"` to `_OPTION_KEYS` and `"label_key": ("key",)` to `_REQUIRED`. The
  choices of the entry and the document of `config add` follow from `ENTRY_KEYS`. `config show` (`_entries`) lists each
  label key after the work-item rules (T1.4a), where its row stands in `configuration.md` › Format, with `key` and
  `layer` `person`. The spec names no check of a duplicate label key, so the command appends it and the allow-list holds
  it twice.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The two expected files
  `help_config-add.txt` gain the line of `--key`.
- [ ] **Step 5: Checkpoint.**

### Task T2.3: `cli`, `events` — `--label` on `declared add annotation` and `manual-entry`, checked at the write

**Spec:** `command-line.md` › Form (a label; the split of `<left>=<right>` at its first `=`; a key given twice),
› Commands (`declared add annotation`, `declared add manual-entry`), › Exit codes; `event-schema.md` › Fields
(`labels`), › Encoding (`labels` does not raise the version); `metrics.md` › Attribution (Labels: checked when a person
writes the label).
**Covers:** behaviours A2a-24 (the half of the write), A2b-04, A2b-12, A2b-13, A2b-48; debt Q-45; criteria C4; depends
on T2.2, T0.0a, T0.2; D30 (a key given twice; closes R3-F09); marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/entry_actions.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_cli.py`,
  `tests/fixtures/expected/en/help_declared-add-annotation.txt`,
  `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`,
  `tests/fixtures/expected/it/help_declared-add-annotation.txt`,
  `tests/fixtures/expected/it/help_declared-add-manual-entry.txt` (the files of T0.0a)
- No change in `src/ai_effort_ledger/events.py`: `labels` is in `FIELDS` and in `ENCODINGS` since Phase 1.

**Interfaces:**
- Produces: `read_label(text: str) -> tuple[str, str]` in `cli/arguments.py`: the label key and the text, split at the
  first `=`; `ValueError` when the value holds no `=`, when its key is empty, or when its text is empty.
  `_labels(given: Sequence[str] | None, person: PersonConfiguration) -> dict[str, str]` in `cli/entry_actions.py`:
  `given` holds the values of `--label` as typed (`check_values` runs the reader and keeps the text); `_labels` calls
  `read_label` on each and gives the object `labels` of the event, or `WrongValue("--label", value)` for a key outside
  the allow-list, and for the second value of a key given twice (D30), with `value` the label as typed. The option
  `--label <label>`, repeatable, on `declared add annotation` and on `declared add manual-entry`; the help key
  `help_option_label`.
- Uses: `PersonConfiguration.label_keys` (T2.2); `check_values`, `declare` (`cli/arguments.py`);
  `declared_add_annotation`, `declared_add_manual_entry` (T0.0a), `_annotation_fields`, `MissingArgument`,
  `WrongValue` (`cli/entry_actions.py`); `ledger_event` and
  `lowest_version` (T0.2); in the tests `_world_with_session`, `build_context`, `run_action`, `stored_events`.

- [ ] **Step 1: Write the failing tests**:

```python
def test_label_splits_at_its_first_equals(self):          # tests/test_cli.py, TestArguments
    self.assertEqual(read_label("team=a=b"), ("team", "a=b"))
    for wrong in ("team", "team=", "=text"):              # no `=`, empty text, empty key
        with self.assertRaises(ValueError):
            read_label(wrong)

def test_annotation_takes_labels_checked_against_the_allow_list(self):   # TestEntryActions
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        run_action(world, ["ingest", "--json"], context)
        run_action(world, ["config", "add", "label-key", "--key", "team"], context)
        words = ["declared", "add", "annotation", "--session", "session-one"]
        code, shown, error = run_action(world, [
            *words, "--label", "team=Invented text=x", "--json"], context)
        self.assertEqual(code, 0, error)                  # `--label` alone is enough
        annotation = [one for one in stored_events(world) if one["kind"] == "annotation"][0]
        self.assertEqual(annotation["labels"], {"team": "Invented text=x"})
        self.assertEqual(annotation["schema_version"], 1)
        self.assertNotIn("project", annotation)
        # one key given twice stops (D30): the option and the second value, and no event
        code, shown, _ = run_action(world, [*words, "--label", "team=Invented",
                                            "--label", "team=Other", "--json"], context)
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(shown)["error"]["code"], "wrong_value")
        self.assertEqual(json.loads(shown)["error"]["values"],
                         {"key": "--label", "value": "team=Other"})
        self.assertEqual(len([one for one in stored_events(world)
                              if one["kind"] == "annotation"]), 1)
        # a key outside the allow-list, an empty text, no `=`
        for wrong in ("other=text", "team=", "team"):
            code, shown, _ = run_action(world, [*words, "--label", wrong, "--json"], context)
            self.assertEqual(code, 2, wrong)
            self.assertEqual(json.loads(shown)["error"]["values"]["key"], "--label", wrong)
        code, _, _ = run_action(world, [*words, "--json"], context)
        self.assertEqual(code, 2)                         # still one of the three at least

# the same world; `labels` on the manual entry, and its key given twice stops as above
def test_manual_entry_takes_labels_and_stays_at_version_1(self):
# no `--label`: the event holds no `labels`
def test_annotation_without_a_label_keeps_no_labels_field(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Take the labels on the command line** (`command-line.md` › Form, › Commands). In `arguments.py`,
  `declared add annotation` and `declared add manual-entry` declare `--label` with `action="append"`,
  `default=argparse.SUPPRESS`, and `values["label"] = ("--label", read_label)`, so `check_values` stops a wrong form
  with `wrong_value` naming `--label`. `read_label` splits at the first `=` (`str.partition`): PLAN-5 — `--set` keeps
  its split at the last `=`, because its left part is free text and the right part a duration. In `entry_actions.py`,
  `declared_add_annotation` needs one of `--project`, `--work-item`, and `--label` (`MissingArgument` names the three);
  `_labels` checks each key against `person.label_keys` at write time, stops at the second value of a key given twice
  (`WrongValue("--label", ...)`, before the store changes; D30, `command-line.md` › Form), and gives the field `labels`
  of the annotation and of the manual entry; without the option the event holds no `labels`. The version stays 1:
  `lowest_version` (T0.2) raises it for `token_parts` and `declared_usage` only.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The four expected files of
  the help of the two commands gain the line of `--label`; the two tests of an annotation without a project or a work
  item, `tests/test_cli.py:884` (`test_annotate_without_project_or_work_item`) and `:3203`
  (`test_annotate_without_project_or_work_item_exits_2`) on `HEAD`, by their names after T0.0a, take `--label` in the
  arguments and in the message.
- [ ] **Step 5: Checkpoint.**

### Task T2.4: `cli`, `events`, `language` — `declared add usage` writes declared usage

**Spec:** `command-line.md` › Commands (`declared add usage`, the paragraphs after the table), › Form (a decimal, a
currency, the token usage of declared usage, a key given twice), › Exit codes, › JSON documents (`event_uid`); ADR 0032
(the kind `usage` under `declared add`); `event-schema.md` › Fields (`tool`,
`model`, `tokens`, `duration`, `cost` and `currency`, `project`), › Encoding (the currency), › Keys and invariants (what
a declared usage holds); `metrics.md` › Declared values (declared usage).
**Covers:** behaviours A2b-03, A2b-05, A2b-14, A2b-46; debt Q-53 (the half `declared add usage`); criteria C5; depends
on T2.1, T2.3, T0.0a, T0.13a, T1.4, D15, D28 (the grammar), D30 (a key given twice; closes R3-F09); marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/arguments.py`,
  `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/language.py`,
  `tests/test_cli.py`, `tests/test_events.py`, `tests/test_language.py`, `tests/test_reports_output.py`
- Create: `tests/fixtures/expected/en/help_declared-add-usage.txt`,
  `tests/fixtures/expected/it/help_declared-add-usage.txt`
- Modify: `tests/fixtures/expected/{en,it}/help_declared-add.txt` (T0.0a), which gains the kind `usage`

**Interfaces:**
- Produces: `declared_add_usage(context: Context, options: argparse.Namespace) -> Outcome` in `cli/entry_actions.py`,
  and `ACTIONS["declared add usage"]`; `_usage_fields(local: days.LocalDays, options: argparse.Namespace, project: str |
  None, work_item: str | None) -> dict` (the fields of the event, checked); `_day_interval(local: days.LocalDays, day:
  date) -> tuple[datetime, datetime]` (from the start of the local day to the start of the next one); in
  `cli/arguments.py` the declaration of the kind `usage` under the group `declared add` that T0.0a creates, and
  the readers `read_cost(text: str) -> str` (a decimal text with at most six decimals; the text stays as typed),
  `read_currency(text: str) -> str`, `read_token_usage(text: str) -> tuple[str, int]` (`<token category>=<whole
  number>`, split at its last `=`: the category on the left is free text); `is_currency(text: str) -> bool` in
  `events.py`, which `ENCODINGS["currency"]` uses (D15: one check for events and for the command line); the help key
  `help_declared_add_usage`, and `help_option_<name>` for each new option.
- Uses: `ledger_event`, `lowest_version` (T0.2); `_project`, `_repository_identities` (T0.13a), `_work_item`,
  `_instant`, `_labels`, `_outcome`, `MissingArgument`, `WrongValue` (`cli/entry_actions.py`, T2.3); `read_instant`,
  `read_day`, `read_duration`, `check_values`, `declare`, `ConflictingArguments` (`cli/arguments.py`); `_check_shape` of
  `declared_add_annotation` (`cli/entry_actions.py`: the code of the stop of an interval given with one end only);
  `LocalDays.day_parts`; the group `declared add` and its help key `help_declared_add` (T0.0a); `configured`
  (`cli/output.py`, T1.1).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py, TestArguments
def test_cost_currency_and_token_usage_read_in_their_forms(self):
    self.assertEqual(read_cost("12.5"), "12.5")
    self.assertEqual(read_currency("EUR"), "EUR")
    self.assertEqual(read_token_usage("cache_read=4096"), ("cache_read", 4096))
    for reader, wrong in ((read_cost, "1.1234567"), (read_cost, "12,50"), (read_currency, "eur"),
                          (read_currency, "EURO"), (read_token_usage, "input=1.5"),
                          # seven decimals, a comma, lower case, four letters
                          (read_token_usage, "input")):
        with self.assertRaises(ValueError):
            reader(wrong)

def test_declared_add_usage_writes_it_with_an_interval(self):          # TestEntryActions
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        code, shown, error = run_action(world, [
            "declared", "add", "usage", "--project", "example-product", "--work-item", "feature-a",
            "--tool", "claude-code", "--from", "2026-11-20T08:00", "--to", "2026-11-20T12:00",
            "--duration", "1h30min", "--model", "model-a", "--tokens", "input=1200",
            "--tokens", "output=300", "--cost", "1.50", "--currency", "EUR", "--json"], context)
        self.assertEqual(code, 0, error)
        usage = [one for one in stored_events(world) if one["kind"] == "declared_usage"][0]
        self.assertEqual(json.loads(shown)["event_uid"], usage["event_uid"])
        self.assertEqual((usage["schema_version"], usage["actor"], usage["source"]),
                         (3, "human", "ledger"))
        self.assertEqual((usage["start"], usage["end"]),
                         ("2026-11-20T08:00:00.000Z", "2026-11-20T12:00:00.000Z"))
        self.assertEqual(usage["duration"], 5400)
        self.assertEqual(usage["tokens"], {"input": 1200, "output": 300})
        self.assertEqual((usage["cost"], usage["currency"]), ("1.50", "EUR"))
        self.assertEqual((usage["project"], usage["work_item"], usage["tool"]),
                         ("example-product", "feature-a", "claude-code"))
        self.assertEqual(usage["timestamp"], "2026-11-24T12:00:00.000Z")   # the instant of writing

def test_declared_add_usage_with_a_day_and_without_an_interval(self):
    # `--day`: `start` at the start of the local day and `end` at the start of the next one
    ...
# with neither: the event holds no `start` and no `end`, and the usage belongs to the local day
# of its `timestamp` (the day of writing)
def test_declared_add_usage_without_an_interval_and_without_a_day(self):
# `--project -`: no `project`; `--work-item` with it: exit 2
def test_declared_add_usage_for_the_unattributed_bucket(self):
# each line below: exit 2, no event in the store
def test_declared_add_usage_refuses_what_the_spec_refuses(self):
    #   --tokens without --model; --cost without --currency; --currency without --cost
    #   --cost 1.1234567 -> names --cost; --currency eur -> names --currency
    #   none of --duration, --tokens, --cost -> missing_argument
    #   --from 2026-11-20T08:00 without --to -> missing_argument naming --to
    #   --to 2026-11-20T12:00 without --from -> missing_argument naming --from
    #   --from with --to and --day -> conflicting_arguments naming --day, --from, and --to
    #   --from 2026-11-20T12:00 --to 2026-11-20T08:00 -> wrong_value naming --to
    #   --tokens input=100 --tokens input=200 -> wrong_value, values
    #     {"key": "--tokens", "value": "input=200"} (D30: one token category given twice)
```

In `tests/test_events.py`: `test_currency_has_one_check` — `is_currency("EUR")` is true; `"eur"`, `"EURO"`, and `"E1R"`
are false; a line with `currency: "eur"` is broken (`_broken_of`). D15 asks for one check, and `is_currency` exists
twice: `events.is_currency` (this task) and `configuration.is_currency` (T1.4; `configuration` cannot import
`events`). So the test also reads the shared table `support.CURRENCY_TEXTS` (T1.4) and holds that each text has one
verdict in the two, as the test of `TOOL_CATEGORIES` holds the copy equal to the original
(`configuration/writes.py:22`).

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the command** (`command-line.md` › Commands, › Form). `arguments.py` declares the kind `usage`
  under `declared add` (T0.0a), in the order of `command-line.md` › Commands (after `manual-entry`): `--project` and
  `--tool` required; `--work-item`; `--from` and `--to` (`read_instant`) or `--day` (`read_day`): each optional, the day
  and the interval not together; `--duration` (`read_duration`); `--model`; `--tokens`, repeatable (`read_token_usage`);
  `--cost` and `--currency`; `--label`, repeatable (T2.3); `--note`. `declared_add_usage` takes the lock as
  `declared add manual-entry` does and writes `declared_usage` with `ledger_event`: `tool`; `project` unless it is `-`;
  `work_item` (with `--project -`, `MissingArgument` names `--project`); `start` and `end` from the interval or from
  `_day_interval` of `--day`, and neither when the line gives neither, so the usage belongs to the local day of its
  `timestamp` (`command-line.md` › Commands); `duration`, `tokens` (an object from the repeatable values; a token
  category given twice stops, see below), `model`, `cost`, `currency`, `labels`, `note` as given. The stops, each before
  the store changes: `--tokens` without `--model`, `--cost` or `--currency` without the other, a decimal of more than
  six decimals, and a currency of another form are `WrongValue` naming the option given (`--tokens`, `--cost`,
  `--currency`); a token category given twice is `WrongValue("--tokens", <the second value as typed>)` (D30,
  `command-line.md` › Form: the option and the second value); none of `--duration`, `--tokens`, `--cost` is
  `MissingArgument` naming the three; the shape of the interval stops as the command of Phase 1 that takes the same pair
  stops (`declared add annotation`, `_check_shape`): `--from` without `--to` is `MissingArgument` naming `--to` (exit
  code 2); `--to` without `--from` is `MissingArgument` naming `--from` (exit code 2: on `annotate` the arguments make
  it impossible, so `_check_shape` does not cover it); `--day` with either end is checked first, and is
  `ConflictingArguments` naming `--day` and the ends given (exit code 2); an interval whose start does not come before
  its end is `WrongValue` naming `--to`. `ENCODINGS["currency"]` becomes `is_currency` (`CURRENCY_TEXT.fullmatch`). The
  command warns nothing for a machine whose ledger does not use the event. `<project>` takes also the name that a report
  shows (`_project` of T0.13a): `declared_add_usage` calls `_repository_identities(inside, store)` before `_project` and
  gives what it returns as `identities`, as the commands of T0.13a do. Step 1 gains a line — `--project` with the name
  that a report shows for the project of the world gives its project identifier in the event. `declared_add_usage`
  returns `configured(Outcome(...), person)` (T1.1), and `_CONFIGURED_LINES` (T1.1) gains the line of the new action, so
  that the test of T1.1 runs it in text and in JSON:

```python
("declared add usage",
 ["declared", "add", "usage", "--project", "project-a", "--tool", "claude-code",
  "--day", "2026-11-20", "--duration", "1h"]),
```

- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The two expected files of
  the help are new; `tests/test_reports_output.py::HELP_COMMANDS` gains `"declared-add-usage": ("declared", "add",
  "usage")`; the test of T0.0a that `declared add --help` lists the kinds takes `usage`, and `help_declared-add.txt`
  its line.
- [ ] **Step 5: Checkpoint.**

### Task T2.4a: `cli`, `events`, `language` — `declared add manual-entry --day --duration`; the two forms of the reader

**Spec:** ADR 0034; `command-line.md` › Commands (the row of `declared add manual-entry`; the paragraph after the
table: the commands that warn nothing for a machine whose ledger does not use their event), › Exit codes
(`missing_argument`, `conflicting_arguments`, `wrong_value`, `day_after_today`); `event-schema.md` › Kinds
(`manual_entry`), › Fields (`schema_version`, `start`, `end`, `day`, `duration`, `manual_mode`), › Encoding (the
lowest schema version; a new form of a kind), › Keys and invariants (the two forms of a manual entry);
`GLOSSARY.md` › Manual entry.
**Covers:** behaviours —; debt —; criteria C5; depends on T2.4, T2.3, T2.1, T0.13a, T0.2, T0.0a; marks — (O-5: a
manual entry without an interval declares a duration of one local day).

**Files:**
- Modify: `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/cli/arguments.py`,
  `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_events.py`,
  `tests/test_cli.py`, `tests/test_index.py`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`,
  `tests/fixtures/expected/it/help_declared-add-manual-entry.txt` (the files of T0.0a, which T2.3 changed)

**Interfaces:**
- Produces (`events.py`): `INTERVAL_FORM: tuple[str, ...] = ("start", "end", "manual_mode")` and `DURATION_FORM:
  tuple[str, ...] = ("day", "duration")`, the fields of the two forms of a manual entry; `decode_line` gives a broken
  line for a manual entry that holds fields of both forms, or neither form whole, at any schema version;
  `lowest_version("manual_entry", fields)` gives `3` when `fields` holds `day`, and `1` otherwise.
  (`cli/entry_actions.py`): `_entry_form(options: argparse.Namespace) -> str`, `"interval"` or `"duration"`, with the
  stops of the form; `_duration_fields(local: days.LocalDays, options: argparse.Namespace, now: datetime) -> dict`, the
  fields `day` and `duration`, checked (today is `local.local_day(now)`). `declared add manual-entry` declares
  `--from`, `--to`, and `--mode` without `required`, and `--day` (`read_day`) and `--duration` (`read_duration`); the
  help keys `help_option_entry_day` and `help_option_entry_duration` (T2.4 gave `--duration` of declared usage the
  declared agent time).
- Uses: `declared_add_manual_entry` (T0.0a), `_labels` (T2.3), `_project`, `_repository_identities` (T0.13a),
  `_work_item`, `_check_interval`, `_outcome`, `DayAfterToday` (`cli/entry_actions.py`); `MissingArgument`,
  `ConflictingArguments`, `read_day`, `read_duration`, `check_values`, `declare` (`cli/arguments.py`); `WrongValue`
  (`configuration/writes.py`, imported by `cli/arguments.py`); `LocalDays.parse_day`, `local_day`, `day_parts`;
  `ledger_event`, `lowest_version` (T0.2, T2.1); in the tests `sample_event`, `_broken_of` (`tests/test_events.py`),
  `_world_with_session`, `build_context`, `run_action`, `stored_events`, `_stops`, `_missing`, `_conflicting`, `DAY`
  (`tests/test_cli.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_events.py, TestEvents
def test_a_manual_entry_takes_its_form_from_its_fields(self):
    entry = {"source": "ledger", "kind": "manual_entry", "actor": "human"}
    for version in (2, 3):                   # the form comes from the fields at any version
        decoded = events.decode_line(events.encode_event(sample_event(
            **entry, schema_version=version, day="2026-11-20", duration=5400)))
        self.assertEqual(decoded.state, "event", version)
        self.assertFalse(decoded.newer)
        self.assertEqual((decoded.event["day"], decoded.event["duration"]),
                         ("2026-11-20", 5400))
    interval = {"start": "2026-11-20T08:00:00.000Z", "end": "2026-11-20T09:00:00.000Z",
                "manual_mode": "additional"}
    self.assertEqual(events.decode_line(events.encode_event(sample_event(
        **entry, schema_version=1, **interval))).state, "event")
    # fields of both forms
    self._broken_of(**entry, schema_version=3, **interval, day="2026-11-20", duration=5400)
    self._broken_of(**entry, schema_version=3, **interval, duration=5400)
    # neither form whole
    self._broken_of(**entry, schema_version=3, day="2026-11-20")
    self._broken_of(**entry, schema_version=1, start=interval["start"], end=interval["end"])
    self._broken_of(**entry, schema_version=1)

def test_the_lowest_version_of_the_two_forms_of_a_manual_entry(self):
    self.assertEqual(events.lowest_version("manual_entry", {"day", "duration", "project"}), 3)
    self.assertEqual(events.lowest_version(
        "manual_entry", {"start", "end", "manual_mode", "labels"}), 1)
```

```python
# tests/test_cli.py, TestEntryActions
def test_declared_add_manual_entry_with_a_day_and_a_duration(self):
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        run_action(world, ["config", "add", "label-key", "--key", "team"], context)
        code, shown, error = run_action(world, [
            "declared", "add", "manual-entry", "--day", "2026-11-20", "--duration", "1h30min",
            "--project", "example-product", "--work-item", "feature-a",
            "--label", "team=Invented", "--note", "Invented note.", "--json"], context)
        self.assertEqual(code, 0, error)
        document = json.loads(shown)
        self.assertEqual(document["warnings"], [])     # nothing for an older machine
        [entry] = [one for one in stored_events(world) if one["kind"] == "manual_entry"]
        self.assertEqual(document["event_uid"], entry["event_uid"])
        self.assertEqual((entry["schema_version"], entry["day"], entry["duration"]),
                         (3, "2026-11-20", 5400))
        self.assertEqual(entry["timestamp"], "2026-11-24T12:00:00.000Z")   # the command
        for absent in ("start", "end", "manual_mode"):
            self.assertNotIn(absent, entry)
        self.assertEqual((entry["project"], entry["work_item"], entry["labels"], entry["note"]),
                         ("example-product", "feature-a", {"team": "Invented"}, "Invented note."))

def test_the_duration_of_a_manual_entry_fits_in_its_local_day(self):
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        run_action(world, ["config", "add", "time-zone", "--zone", "Europe/Rome", "--from",
                           "2026-01-01T00:00:00Z"], context)
        words = ["declared", "add", "manual-entry", "--json"]
        # in Rome 25 October 2026 has 25 hours and 29 March 2026 has 23; a zero declares nothing
        for day, duration, expected in (("2026-10-25", "25h", 0), ("2026-10-25", "25h1min", 2),
                                        ("2026-03-29", "23h", 0), ("2026-03-29", "24h", 2),
                                        ("2026-11-20", "0:00", 2)):
            with self.subTest(day=day, duration=duration):
                code, shown, _ = run_action(world, [*words, "--day", day, "--duration",
                                                    duration], context)
                self.assertEqual(code, expected)
                if expected:
                    stop = json.loads(shown)["error"]
                    self.assertEqual((stop["code"], stop["values"]),
                                     ("wrong_value", {"key": "--duration", "value": duration}))
        self.assertEqual(len([one for one in stored_events(world)
                              if one["kind"] == "manual_entry"]), 2)
```

```python
# tests/test_cli.py, TestWrongUse
def test_declared_add_manual_entry_stops_on_its_two_forms(self):
    words, name = ["declared", "add", "manual-entry"], "declared add manual-entry"
    interval = ["--from", "2026-11-24T08:00", "--to", "2026-11-24T09:00"]
    # arguments that do not go together are checked before a missing argument
    self._conflicting([*words, *interval, "--mode", "additional", "--duration", "1h"], name,
                      ["--from", "--to", "--mode", "--duration"])
    self._conflicting([*words, "--day", DAY, "--duration", "1h", "--mode", "additional"],
                      name, ["--mode", "--day", "--duration"])
    self._missing([*words, "--day", DAY], name, ["--duration"])
    self._missing([*words, "--duration", "1h"], name, ["--day"])
    # neither form: the missing arguments of the first form
    self._missing(words, name, ["--from", "--to", "--mode"])
    self._missing([*words, *interval], name, ["--mode"])
    self._stops([*words, "--day", "2026-11-25", "--duration", "1h"], "day_after_today",
                {"day": "2026-11-25"}, "The day 2026-11-25 is after today.",
                "Il giorno 2026-11-25 è dopo oggi.", exit_code=1, action_name=name)
```

  The figures: `1h30min` is 5400 seconds; the world of `TestEntryActions` runs at `2026-11-24T12:00Z` in `Etc/UTC`,
  so `2026-11-25` is after today and the `timestamp` of the entry is that instant; in Rome the day of the change to
  winter time runs from `2026-10-24T22:00Z` to `2026-10-25T23:00Z` (25 hours) and the day of the change to summer
  time from `2026-03-28T23:00Z` to `2026-03-29T22:00Z` (23 hours), so a duration equal to its day is accepted and one
  minute more, or a zero, stops.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: The form of the event and of the command** (`event-schema.md` › Encoding, › Keys and invariants;
  `command-line.md` › Commands). In `events.py`, after the checks of the encoding, `decode_line` gives a broken line
  for a `manual_entry` that holds a field of `INTERVAL_FORM` and one of `DURATION_FORM`, or that holds neither all of
  `INTERVAL_FORM` nor all of `DURATION_FORM`: at any schema version, because the form comes from the fields (ADR
  0034); `lowest_version` gains the branch of a manual entry that holds `day`. In `arguments.py`,
  `declared add manual-entry` keeps `--from`, `--to`, and `--mode` (now optional) and gains `--day` and
  `--duration`, in the order of the row: the first form, then the second. `_entry_form` runs first in
  `declared_add_manual_entry`: when `--day` or `--duration` comes with `--from`, `--to`, or `--mode`, it raises
  `ConflictingArguments` that names the arguments given, those of the first form first; then `--day` without
  `--duration`, or `--duration` without `--day`, raises `MissingArgument` that names the other; a line with neither
  of the two raises `MissingArgument` that names the arguments of the first form that it does not give, in the order
  `--from`, `--to`, `--mode`. The form `"interval"` writes the event of Phase 1 (`_check_interval`, `start`, `end`,
  `manual_mode`). The form `"duration"` takes `_duration_fields`: the day of `local.parse_day(options.day,
  context.now)` after `local.local_day(context.now)` raises `DayAfterToday` (exit code 1, as `timesheet confirm`); a
  duration of 0 or longer than the seconds of the parts of that day (`local.day_parts`) raises
  `WrongValue("--duration", options.duration)`; it gives `{"day": <YYYY-MM-DD>, "duration": <seconds>}` and no
  `start`, `end`, or `manual_mode`. Both forms take `--project`, `--work-item`, `--label`, and `--note` as before;
  the `timestamp` of either is the instant of the command. Every check runs before the store changes. The command
  warns nothing for a machine whose ledger does not use the event (`command-line.md` › Commands, the paragraph after
  the table): an older ledger warns `newer_schema_version` in its reports. The help texts of the two options, en
  and it, use the glossary terms (_manual entry_, _registrazione manuale_; _local day_).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The two expected files of
  the help gain the lines of `--day` and `--duration`, and their usage shows the five options as optional. In
  `tests/test_index.py` the helper `_ledger_event` writes a manual entry with no form, so the tests that use it as one
  would read a broken line: each entry gets a whole interval form in the test, and the helper stays as it is (a form by
  default would make the session annotations of the file interval annotations). `test_blocked_copy_never_wins` (its
  two copies) and `test_ledger_event_by_uid` gain `start="2026-11-30T08:00:00.000Z"`,
  `end="2026-11-30T09:00:00.000Z"`, and `manual_mode="additional"`; the three entries of `test_ledger_events_between`
  keep their interval and gain `manual_mode="additional"`; the entry of `test_a_scan_that_names_no_key_reads_the_table`
  holds `manual_mode` since T0.13. `tests/test_selection.py` needs no edit: T1.6 writes its entry whole.
- [ ] **Step 5: Checkpoint.**

### Task T2.5: `cli`, `index` — `declared list`: declared usage, a manual entry by its day; `declared retract`

**Spec:** `command-line.md` › Commands (`declared list`: the manual entries without an interval under their `day`;
`declared retract`), › JSON documents (`declared list`), › Output (durations and costs in a table); `event-schema.md` ›
Keys and invariants (the key of an event that a command writes); ADR 0034.
**Covers:** behaviours A2b-16, A2b-17 (the part declared usage); debt —; criteria C5; depends
on T2.4a, T2.4, T1.15, T0.14, T0.0a; marks — (O-5: a manual entry without an interval is listed under its `day`).

**Files:**
- Modify: `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_reports.py`, `src/ai_effort_ledger/index.py`,
  `tests/test_index.py`
- Create: `tests/fixtures/text/entries-declared-usage-en.txt`, `tests/fixtures/text/entries-manual-entry-day-en.txt`
  (hand-written, invented text)
- No change in `src/ai_effort_ledger/declared.py`: a retraction cancels a declared usage by event key, as it does a
  manual entry (`selection.cancelled`).

**Interfaces:**
- Produces: `LISTED_KINDS` gains `declared_usage`; `RETRACTABLE_KINDS` gains `declared_usage` (`cli/entry_actions.py`);
  `_pairs(value: Mapping[str, object]) -> str` in `reports/text.py`: `<key>=<value>` for each member, joined by `, `, in
  the order of the keys as text, for the cells `tokens` and `labels` of `declared list`; `_cell` gains the parameter
  `language`: `_cell(key: str, value: object, language: str) -> str`, for the cell of `cost`.
  `LocalIndex.manual_entries_of(days: Iterable[str], *, purges: PurgeSet) -> list[Event]` (`index.py`): the manual
  entries without an interval whose `day` is one of the days, in the order of their timestamps, read as
  `confirmations_of` reads the confirmations (T0.14: the days once each, in chunks); T2.7a selects with it. The labels
  of the five columns that a declared usage adds to the text of `declared list`, in both languages: `_LABELS`
  (`language.py`) gains `cost` (Cost / costo), `currency` (Currency / valuta), `labels` (Labels / etichette), `model`
  (Model / modello), and `tokens` (Tokens / token).
- Uses: `declared_list`, `declared_retract` (T0.0a), `ledger_event_by_uid`, `WrongKind` (`cli/entry_actions.py`);
  `confirmations_of` (T0.14), `_winning_events`, `_result_order` (`index.py`); in the tests `_ledger_event`,
  `MACHINE`, `NOVEMBER` (`tests/test_index.py`);
  `entries_document`
  (`reports/documents.py`: every field of the event, by name); `_entries`, `_cell`, `_table` (`reports/text.py`);
  `format_cost(value, language)` (T1.15; a cross-part name): two decimals and the decimal separator of the language.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py, TestEntryActions
def test_declared_list_shows_declared_usage_and_declared_retract_takes_it(self):
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        run_action(world, ["config", "add", "label-key", "--key", "team"], context)
        code, shown, error = run_action(world, [
            "declared", "add", "usage", "--project", "example-product", "--tool", "claude-code",
            "--day", "2026-11-20", "--duration", "1h", "--model", "model-a",
            "--tokens", "input=100", "--cost", "2.50", "--currency", "EUR",
            "--label", "team=Invented", "--json"], context)
        self.assertEqual(code, 0, error)
        held = json.loads(shown)["event_uid"]
        # the day of writing
        code, shown, error = run_action(world, ["declared", "list", "2026-11-24", "--json"],
                                        context)
        self.assertEqual(code, 0, error)
        listed = [one for one in json.loads(shown)["entries"] if one["kind"] == "declared_usage"]
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0]["event_uid"], held)
        self.assertEqual(listed[0]["start"], "2026-11-20T00:00:00.000Z")
        self.assertEqual(listed[0]["labels"], {"team": "Invented"})
        code, _, error = run_action(world, ["declared", "retract", held, "--json"], context)
        self.assertEqual(code, 0, error)
        retraction = [one for one in stored_events(world) if one["kind"] == "retraction"][0]
        self.assertEqual(retraction["retracts"], {"source": "ledger", "event_uid": held})

# written on 2026-11-24 for 2026-11-20: listed under its `day`, as a confirmation is
def test_declared_list_shows_a_manual_entry_without_an_interval_under_its_day(self):
    with support.TemporaryFolder() as base:
        world = self._world_with_session(base)
        context = build_context(world)
        code, shown, error = run_action(world, [
            "declared", "add", "manual-entry", "--day", "2026-11-20", "--duration", "1h",
            "--project", "example-product", "--json"], context)
        self.assertEqual(code, 0, error)
        held = json.loads(shown)["event_uid"]

        def listed(day: str) -> list[dict]:
            code, shown, error = run_action(world, ["declared", "list", day, "--json"], context)
            self.assertEqual(code, 0, error)
            return [one for one in json.loads(shown)["entries"] if one["kind"] == "manual_entry"]

        [entry] = listed("2026-11-20")
        self.assertEqual((entry["event_uid"], entry["day"], entry["duration"]),
                         (held, "2026-11-20", 3600))
        self.assertEqual(listed("2026-11-24"), [])          # not under the day of its writing
        code, _, error = run_action(world, ["declared", "retract", held, "--json"], context)
        self.assertEqual(code, 0, error)
        retraction = [one for one in stored_events(world) if one["kind"] == "retraction"][0]
        self.assertEqual(retraction["retracts"], {"source": "ledger", "event_uid": held})
```

```python
# tests/test_index.py
def test_manual_entries_of_reads_the_entries_without_an_interval_by_their_day(self):
    with support.TemporaryFolder() as store_folder:
        index = LocalIndex(store_folder / "index.sqlite")
        duration = _ledger_event("2026-11-30T10:00:00.000Z", "entry-uid-1", kind="manual_entry",
                                 schema_version=3, day="2026-11-28", duration=1800)
        interval = _ledger_event("2026-11-28T10:00:00.000Z", "entry-uid-2", kind="manual_entry",
                                 start="2026-11-28T08:00:00.000Z",
                                 end="2026-11-28T09:00:00.000Z", manual_mode="additional")
        confirmation = _ledger_event("2026-11-28T18:00:00.000Z", "confirmation-uid-1",
                                     kind="timesheet_confirmation", day="2026-11-28", entries=[])
        store.append_events(store_folder, MACHINE, [duration, interval, confirmation], NOVEMBER)
        index.update(store_folder)
        purges = store.PurgeSet.from_events([])
        # the entry with an interval and the confirmation are not among them
        self.assertEqual([one["event_uid"] for one in index.manual_entries_of(
            ["2026-11-28"], purges=purges)], ["entry-uid-1"])
        self.assertEqual(index.manual_entries_of(["2026-11-29"], purges=purges), [])
        index.close()
```

In `tests/test_reports.py`: `test_declared_list_shows_declared_usage` renders the document that `entries_document` gives
for that event and compares it with `_expected("entries-declared-usage-en")`: the columns after `event_uid`, `kind`, and
`timestamp` in the order of their names, as `_entries` sorts them (`reports/text.py:364`), so the expected file is
written in that order; `duration` as `1:00`; `tokens` as `input=100`; `labels` as `team=Invented`; `cost` with two
decimals. `test_declared_list_shows_a_manual_entry_without_an_interval` renders the document that `entries_document`
gives for a manual entry without an interval equal to the one that
`test_declared_list_shows_a_manual_entry_without_an_interval_under_its_day` writes, with an invented identifier, and
compares it with `_expected("entries-manual-entry-day-en")`: the columns after `event_uid`, `kind`, and `timestamp` in
the order of their names; `day` as `2026-11-20` and `duration` as `1:00`. The existing test of `declared retract` on a
`purge` (`wrong_kind`, exit 2) stays.

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: List and retract the new kind** (`command-line.md` › Commands). `declared_usage` joins `LISTED_KINDS`
  and `RETRACTABLE_KINDS`; nothing else changes in the two actions, since `entries_document` already writes every field
  of an event and `declared retract` works by event key. In the text of `declared list`, a column comes for each field
  that an entry holds, in the order of the names; `_cell` gives the cells of `tokens` and `labels` through `_pairs`,
  `duration` stays a duration (`H:MM`), and `cost` goes through `format_cost` with the `language` that `_cell` now takes
  (two decimals, the decimal separator of the language). Each column has its label in both languages, because `_table`
  names a column by its label: `_LABELS` gains those of `cost`, `currency`, `labels`, `model`, and `tokens`, and the
  columns `day` and `duration` of a manual entry without an interval have theirs since Phase 1. The expected files of
  Phase 1 do not change: no store of Phase 1 holds a declared usage, so no column comes. A manual entry without an
  interval is listed under its `day` (`command-line.md` › Commands, the row of `declared list`; ADR 0034):
  `declared_list` keeps, of the manual entries of `ledger_events_between`, those that hold no `day`, and adds
  `index.manual_entries_of([day.isoformat()])` beside `confirmations_of`. The SQL of `manual_entries_of` is that of
  `confirmations_of` with `kind = 'manual_entry'`: the column `day` of the index holds the `day` of every event since
  Phase 1, and an entry with an interval holds none. `RETRACTABLE_KINDS` holds `manual_entry` since Phase 1, so
  `declared retract` takes it; its text shows the columns `day` and `duration`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.6: `selection`, `index` — declared usage in the selection of a report

**Spec:** `architecture.md` › Data flow (the paragraph of the selection of a report); `metrics.md` › Declared values
(declared usage without an interval belongs to the local day of its `timestamp`); `event-schema.md` › Fields (`start`
and `end`: the interval holds its start instant and excludes its end instant).
**Covers:** behaviours A2c-13; debt —; criteria C3, C5; depends on T2.4, T1.6, D9; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/selection.py`, `tests/test_selection.py`

**Interfaces:**
- Produces: `Selection.declared_usage: Sequence[Event] = ()` (at the end of the NamedTuple, D13; a NamedTuple default
  is shared, so it is immutable): the declared usage of the report with the cancelled ones left out, in the order of
  the timestamps, equal instants by event key.
- Uses: `LocalIndex.intervals_between(start, end, *, purges, kinds=("manual_entry", "annotation"))` (T1.6);
  `select`, `cancelled`, `_period` (`selection.py`); `ledger_events_between` (a list of spans), `_winning_events`,
  `_result_order` (`index.py`); `LocalDays.day_parts`; in the tests `_declared`, `_retraction`, `_write`, `_select`,
  `FIRST`.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_selection.py, SelectionTests
def test_declared_usage_with_and_without_an_interval(self):
    def usage(uid: str, timestamp: str, **fields: Any) -> events.Event:
        return _declared(timestamp, uid, kind="declared_usage", actor="human",
                         schema_version=3, tool=TOOL, **fields)

    with support.TemporaryFolder() as store_folder:
        # its interval meets the period
        crossing = usage("usage-uid-1", "2026-11-29T20:00:00.000Z",
                         start="2026-11-29T20:00:00.000Z", end="2026-11-30T02:00:00.000Z",
                         duration=3600)
        # starts where the period ends
        touching_end = usage("usage-uid-2", "2026-11-30T23:00:00.000Z",
                             start="2026-11-30T23:00:00.000Z", end="2026-12-01T00:00:00.000Z",
                             duration=3600)
        inside = usage("usage-uid-3", "2026-11-30T10:00:00.000Z", duration=600)   # no interval
        # first instant of 30 November
        edge = usage("usage-uid-4", "2026-11-29T23:00:00.000Z", duration=600)
        # 1 December in Rome
        after = usage("usage-uid-5", "2026-11-30T23:00:00.000Z", duration=600)
        cancelled = usage("usage-uid-6", "2026-11-30T11:00:00.000Z", duration=600)
        _write(store_folder, [crossing, touching_end, inside, edge, after, cancelled,
                              _retraction("2026-11-30T12:00:00.000Z", "retraction-uid-1",
                                          cancelled)])
        given = _select(store_folder)
        self.assertEqual([one["event_uid"] for one in given.declared_usage],
                         ["usage-uid-1", "usage-uid-4", "usage-uid-3"])
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Select the declared usage** (`architecture.md` › Data flow; D9). `intervals_between` takes its kinds
  since T1.6. `select` calls it with `("manual_entry", "annotation", "declared_usage")` and sorts the result by kind; a
  declared usage whose interval meets the period obeys the rule of the manual entries (`start` before the end of the
  period and `end` after its start). The declared usage without an interval comes from
  `ledger_events_between([part for day in each day of the period for part in days.day_parts(day)])`, the parts of the
  days of the period, as `cli/entry_actions.py` already reads the ledger events of a day: a `timestamp` inside one of
  them has its local day in the period. The span of `_period` does not give that: after a journey to the west, a day
  before the period can hold a second part inside that span. Keep the kind `declared_usage` with no `start`. The keys
  that the retractions cancel leave both lists; the two join in `Selection.declared_usage`. No column and no index
  format change.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. `Selection` is built by
  position in `selection.py` and in `tests/test_reports.py:83`; the new field is last with a default, so the second
  needs no edit.
- [ ] **Step 5: Checkpoint.**

### Task T2.7: `declared` — the division of declared usage over local days; an event of work

**Spec:** `metrics.md` › Declared values (declared usage and its division; a usage without an interval belongs to the
local day of its `timestamp`), › Calendar time (the events of work of a work item; a manual entry by the local days of
its interval or by its day; declared usage by the local days of its interval or by the local day of its `timestamp`);
`architecture.md` › Modules (the row `declared`), › Data flow (the whole history of a work item); ADR 0021 for the
largest-remainder method; ADR 0034.
**Covers:** behaviours A2a-21, A2c-15; debt —; criteria C3, C5; depends on T2.6, T2.4a, T1.7; marks — (O-5: a manual
entry without an interval is an event of work of its `day`).

**Files:**
- Modify: `src/ai_effort_ledger/declared.py` (also the calendar-time function of T1.7, `entry_work_days`, with its
  tests), `tests/test_declared.py`, `tests/support.py`, `tests/test_selection.py` (the helper `rome_days` moves to
  `support`)

**Interfaces:**
- Produces: `class DeclaredPart(NamedTuple)`: `key: EventKey`, `bucket: Bucket`, `day: date`, `start: datetime`,
  `instant: datetime`, `duration: int`, `tokens: dict[str, int]`, `cost_units: int | None`, `currency: str | None`,
  `model: str | None`, `tool: str`, `labels: dict[str, str]` — one day of one declared usage: the part of each of its
  values on that local day (whole seconds; whole tokens by category; the declared cost in units of 0.000001, or `None`
  when it declares none; 0 and `{}` when it declares no agent time and no token usage); `instant` is the tie instant of
  the divisions of actual cost — the `timestamp` of a usage without an interval, the start of the part with one — while
  `start` stays for the events of work (`metrics.md` › Calendar time); `declared_usage_parts(usage: Sequence[Event],
  days: LocalDays) -> list[DeclaredPart]`; `millionths(cost: str) -> int` (a decimal text with at most six decimals in
  units of 0.000001); `usage_days(event: Event, days: LocalDays) -> list[date]`: the local days that a declared usage
  covers — those that its interval meets, or the day of its `timestamp` — which `entry_work_days` (T1.7) reads for its
  `declared_usage`.
- Uses: `largest_remainder(total, shares, order, unit=1)`, `whole_seconds`, `Bucket`, `EventKey`, `event_key`
  (`declared.py`, `events.py`); `LocalDays.day_parts`, `local_day`, `local_instant`; `entry_work_days(manual_entries,
  confirmations, cancelled, declared_usage, local)` and `calendar_time` (T1.7).

- [ ] **Step 1: Write the failing tests**:

```python
def _usage(timestamp: str, uid: str, **fields: Any) -> events.Event:
    return _event(timestamp, uid, kind="declared_usage", schema_version=3, actor="human",
                  tool="claude-code", project="project-a", **fields)

# tests/test_declared.py
def test_declared_usage_with_an_interval_divides_over_its_local_days(self):
    usage = _usage("2026-11-29T21:00:00.000Z", "usage-uid-1",
                   start="2026-11-29T22:00:00.000Z", end="2026-11-30T14:00:00.000Z",
                   duration=57600, model="model-a", tokens={"input": 17},
                   # in Rome: 1 hour on 29 November and 15 hours on 30 November
                   cost="1.50", currency="EUR")
    parts = declared.declared_usage_parts([usage], support.rome_days())
    self.assertEqual([(part.day.isoformat(), part.duration, part.tokens, part.cost_units)
                      for part in parts],
                     [("2026-11-29", 3600, {"input": 1}, 93750),
                      ("2026-11-30", 54000, {"input": 16}, 1406250)])
    # the parts add up (criterion 3)
    self.assertEqual((sum(part.duration for part in parts),
                      sum(part.tokens["input"] for part in parts),
                      sum(part.cost_units for part in parts)), (57600, 17, 1500000))
    # the start of the part in its day
    self.assertEqual(parts[0].start, support.utc("2026-11-29T22:00"))
    self.assertEqual((parts[0].bucket, parts[0].model, parts[0].currency),
                     (("project-a", None), "model-a", "EUR"))

def test_equal_remainders_go_to_the_earlier_day(self):
    usage = _usage("2026-11-30T12:00:00.000Z", "usage-uid-2",
                   # two whole days
                   start="2026-11-29T23:00:00.000Z", end="2026-12-01T23:00:00.000Z",
                   tokens={"output": 5}, cost="0.000003", currency="EUR")
    parts = declared.declared_usage_parts([usage], support.rome_days())
    self.assertEqual([(part.day.isoformat(), part.tokens["output"], part.cost_units)
                      for part in parts],
                     [("2026-11-30", 3, 2), ("2026-12-01", 2, 1)])

def test_declared_usage_without_an_interval_is_one_part_on_the_day_of_its_timestamp(self):
    usage = _usage("2026-11-29T23:30:00.000Z", "usage-uid-3", duration=600)   # 30 November in Rome
    parts = declared.declared_usage_parts([usage], support.rome_days())
    self.assertEqual(len(parts), 1)
    self.assertEqual((parts[0].day.isoformat(), parts[0].duration, parts[0].cost_units,
                      parts[0].tokens),
                     ("2026-11-30", 600, None, {}))
    # from the start of its day
    self.assertEqual(parts[0].start, support.utc("2026-11-29T23:00"))
def test_a_day_with_a_change_of_daylight_saving_takes_its_real_length(self):
    # 25 October 2026 has 25 hours in Rome: 3 hours fall on 25 October and 23 hours on 26 October
    ...                                                          # durations 10800 and 82800
# Rome, then New York from 2026-11-30T03:00Z (the zones of `test_day_of_two_parts`): 29 November
# holds a second part [03:00Z, 05:00Z); a usage of 01:00Z-06:00Z with a duration of 5 hours gives
# 7200 s to 29 November (start 03:00Z) and 10800 s to 30 November (start 01:00Z)
def test_a_journey_to_the_west_gives_the_day_before_its_second_part(self):
# through `entry_work_days` of T1.7: the days of the usage are active days of its work item
def test_declared_usage_is_an_event_of_work(self):
    # `part.start` counts as the instant of an event
    ...

# written on 2 December for 28 November: its active day is its `day`, not the day of its timestamp
def test_a_manual_entry_without_an_interval_is_work_of_its_day(self):
    entry = _event("2026-12-02T09:00:00.000Z", "entry-uid-1", kind="manual_entry",
                   source="ledger", schema_version=3, actor="human", project="project-a",
                   work_item="feature-a", day="2026-11-28", duration=1800)
    worked = declared.entry_work_days([entry], [], set(), [], support.rome_days())
    self.assertEqual(worked, {("project-a", "feature-a"): {date(2026, 11, 28)}})
    self.assertEqual(declared.calendar_time(worked)[("project-a", "feature-a")],
                     declared.CalendarTime(date(2026, 11, 28), date(2026, 11, 28), 1))
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Divide the values** (`metrics.md` › Declared values). `declared_usage_parts` walks the local days that
  the interval meets: from the local day of the first instant of `[start, end)` minus one to the local day of its last
  instant plus one (a journey to the west gives the day before a second part), each day kept when its parts
  (`day_parts`) meet `[start, end)` for more than 0 ms; the share of a day is the number of milliseconds of the
  interval inside the parts of that day. Each value divides alone over the days
  with `largest_remainder`: the seconds of `duration`, the whole tokens of each category, and the cost in units of
  0.000001 (`millionths`); `order` is the date, so equal remainders go to the earlier day. Without an interval there is
  one part, on `days.local_day(timestamp)`, with the whole values. A usage whose interval is a whole day (`--day`,
  T2.4) gives the gap of a day split by a journey to the west to the day before, as every interval does. The `start`
  of a part is the start of the first part of its day that meets the interval, or the start of the interval when it is
  later, and the start of the day without an interval (`metrics.md` › Declared values, › Calendar time). The `instant`
  of a part is the `timestamp` of the usage without an interval and the start of the part with one: the tie instant of
  the divisions of actual cost (`metrics.md` › Cost), which `usage_of_parts` reads (T2.12).
  Declared agent time is not bounded by the interval: the duration divides as every value does, whatever the length of
  the interval. `usage_days` gives the days of an event of work that T1.7 needs: `entry_work_days` reads them for its
  `declared_usage` argument (`metrics.md` › Calendar time); it gives a manual entry without an interval (T2.4a) the
  date of its `day`, and a manual entry with an interval the local days of its interval, as T1.7 does. The helper
  `rome_days` moves from
  `tests/test_selection.py:34` to `tests/support.py`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.7a: `selection`, `metrics`, `attribution`, `declared`, `reports` — a duration in the figures of its day

**Spec:** ADR 0034; `metrics.md` › Quantities (every quantity adds up over the parts: the duration takes its own
attribution), › Human time (the paragraph of a manual entry without an interval; the total human time of a measured
day), › Activity classes (the person, a project, a work item: the classes person only and supervised add up to less,
by the durations), › Uncertainty (a duration adds at each idle gap); `command-line.md` › Reports (the classes of
`report day` against `human_time`; the text of `report day` on a day that holds one; no new key in the JSON
document), › Timesheet (the proposal); `architecture.md` › Modules (the row `metrics`), › Data flow (the manual
entries without an interval by their `day`); `GLOSSARY.md` › Measured day.
**Covers:** behaviours —; debt —; criteria C5; depends on T2.4a, T2.5, T2.6, T2.7, T1.7, T1.13; marks — (O-5: the
figures of a manual entry without an interval).

**Files:**
- Modify: `src/ai_effort_ledger/selection.py`, `src/ai_effort_ledger/metrics/classes.py`,
  `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/attribution/split.py`,
  `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/reports/documents.py`,
  `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/language.py`, `tests/test_selection.py`,
  `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_declared.py`, `tests/test_reports.py`,
  `tests/test_language.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `class ManualDuration(NamedTuple)`: `day: date`, `duration: int` (milliseconds, as `BucketFigures`),
  `entry: Event` (`metrics/classes.py`, exported by `metrics`); `Metrics.durations: Sequence[ManualDuration] = ()`
  (last, D13; T2.7b adds `interval_entries` after it): the manual entries without an interval, in the order of the
  stream; `compute_metrics` gives `manual_parts` the entries that hold `start` alone. `Attribution.__init__` gains
  `durations: Sequence[tuple[int, Bucket, int]] = ()` (the anchor in milliseconds, the bucket, the milliseconds), its
  last parameter, after `agent_outputs` (T1.5); `attribute` computes the anchors from `days.day_parts` and passes
  them. `BucketFigures.durations: int` (last, `0` by default, D13; `attribution/split.py`): the sum of the milliseconds
  of the manual entries without an interval of the holder in the window, which `with_manual` holds and `human_time` and
  the activity classes do not. `Selection.manual_entries` also holds the manual entries without an interval whose `day`
  is a day of the period. The note key `durations_in_no_activity_class` in `language` (en, it), in `NOTE_KEYS`.
- Uses: `LocalIndex.manual_entries_of` (T2.5); `total` (`metrics/spans.py`); `select`, `cancelled`, `_day_names`
  (`selection.py`); `manual_parts`, `compute_metrics`, `_stream_order` (`metrics/classes.py`); `attribute`,
  `Attribution`, `_buckets_inside`, `_figures_of`, `person_figures`, `_extend`, `_DIMENSIONS` (`attribution/split.py`);
  `LocalDays.day_parts`; `day_figures`, `_idle_gaps`, `proposal` (`declared.py`); `_measures`, `largest_remainder`,
  `_seconds` (`reports/documents.py`); `note`, the sections of `report day` (`reports/text.py`); in the tests
  `_figures_of`, `_signal`, `_at`, `_ALPHA`, `_BETA`, `_DAY`, `_MACHINE` (`tests/test_declared.py`), with the helper
  `_duration_entry` that Step 1 writes there, `_declared`, `_write`, `_select`, `_retraction`
  (`tests/test_selection.py`), `parameters` (`tests/test_metrics.py`), `_person`, `_WHOLE_DAY`, `_window`, `_PARAMETERS`
  (`tests/test_attribution.py`), `_names`, `_measured`, `note`, `text` (`tests/test_reports.py`),
  `build_world`, `set_up`, `build_context`, `run_action` (`tests/test_cli.py`).

- [ ] **Step 1: Write the failing tests**. A manual entry without an interval of these tests is written by a command
  the day after its `day` (ADR 0034: the `timestamp` is the instant of the writing):

```python
# tests/test_declared.py (imports `timedelta`)
def _duration_entry(event_uid: str, duration: int, day: date = _DAY,
                    **fields: Any) -> events.Event:
    """A manual entry without an interval, written the day after `day` (ADR 0034)."""
    return {"schema_version": 3, "source": "ledger", "event_uid": event_uid,
            "timestamp": f"{day + timedelta(days=1)}T08:00:00.000Z", "writer_version": "0.1.2",
            "actor": "human", "kind": "manual_entry", "machine": _MACHINE,
            "day": day.isoformat(), "duration": duration, **fields}

def test_a_manual_entry_without_an_interval_adds_its_duration_to_its_day(self):
    signal = _signal(_at("10:00"), "uid-signal", repo_hint=_ALPHA)
    entries = [_duration_entry("uid-alpha", 5400, project=_ALPHA),
               _duration_entry("uid-story", 1800, project=_BETA, work_item="story"),
               _duration_entry("uid-story-2", 600, project=_BETA, work_item="story"),
               _duration_entry("uid-other-day", 600, day=date(2026, 6, 14), project=_ALPHA),
               _duration_entry("uid-next-day", 600, day=date(2026, 6, 16), project=_ALPHA)]
    figures, report = _figures_of([signal], manual_entries=entries)
    timesheet = figures.timesheet
    # alpha: 60 s measured (the minimum attention before 10:00) + 5400 s = 5460 s; the work item
    # of beta holds its two durations alone, 1800 s + 600 s = 2400 s: a sum, never a union of
    # two spans of one anchor; the entry of 14 June counts on its own day only, and that of
    # 16 June on its own day: its anchor is the end of the window of 15 June, which a half-open
    # `Span` does not hold
    self.assertEqual(timesheet.lines, [TimesheetLine((_ALPHA, None), 60, 5460, None),
                                       TimesheetLine((_BETA, "story"), 0, 2400, None)])
    self.assertEqual((timesheet.total, timesheet.measured_total), (7860, 60))
    # the proposal at 15 min: 5460 s -> 7 units = 6300 s; 2400 s -> 3 units = 2700 s
    self.assertEqual(proposal({line.bucket: line.with_manual for line in timesheet.lines}, 900),
                     {(_ALPHA, None): 6300, (_BETA, "story"): 2700})
    # no instants: the split rule, the classes, and the overlap warnings leave the durations out
    person = figures.person
    self.assertEqual((person.human_time, person.with_manual, person.durations),
                     (60_000, 7_860_000, 7_800_000))
    self.assertEqual(person.activity_classes["person_only"]
                     + person.activity_classes["supervised"], 60_000)   # 7 860 000 - 7 800 000
    self.assertEqual((figures.projects[_BETA].human_time, figures.projects[_BETA].with_manual),
                     (0, 2_400_000))
    self.assertEqual(figures.projects[_BETA].activity_classes,
                     {"person_only": 0, "supervised": 0, "unattended": 0, "blocked": 0})
    self.assertNotIn("manual_entry_overlap", [one["code"] for one in report.warnings])

def test_a_manual_entry_without_an_interval_adds_its_duration_at_each_idle_gap(self):
    signal = _signal(_at("10:00"), "uid-signal", repo_hint=_ALPHA)
    figures, _ = _figures_of([signal],
                             manual_entries=[_duration_entry("uid-alpha", 5400, project=_ALPHA)])
    # 60 s measured at each idle gap, plus the 5400 s of the entry (metrics.md › Uncertainty)
    self.assertEqual(figures.timesheet.human_time_at_idle_gaps,
                     {300: 5460, 600: 5460, 900: 5460})
```

```python
# tests/test_metrics.py (imports `date`)
def test_a_manual_entry_without_an_interval_is_a_duration_of_its_day(self):
    ledger = {"schema_version": 3, "source": "ledger", "writer_version": "0.1.2",
              "actor": "human", "kind": "manual_entry", "machine": "machine-one",
              "timestamp": "2026-06-16T08:00:00.000Z"}
    duration = {**ledger, "event_uid": "entry-uid-day", "day": "2026-06-15", "duration": 1800}
    interval = {**ledger, "event_uid": "entry-uid-interval", "manual_mode": "additional",
                "start": "2026-06-15T08:00:00.000Z", "end": "2026-06-15T08:30:00.000Z"}
    metrics = compute_metrics([], [duration, interval], parameters())
    self.assertEqual([(held.day, held.duration, held.entry["event_uid"])
                      for held in metrics.durations],
                     [(date(2026, 6, 15), 1_800_000, "entry-uid-day")])
    self.assertEqual([part.entry["event_uid"] for part in metrics.manual],
                     ["entry-uid-interval"])
    self.assertEqual(metrics.warnings, [])
```

```python
# tests/test_attribution.py, AttributionTests (imports `compute_metrics`)
def test_a_duration_counts_in_the_window_that_holds_the_start_of_its_day(self):
    entry = {"schema_version": 3, "source": "ledger", "event_uid": "entry-uid-day",
             "timestamp": "2026-06-16T08:00:00.000Z", "writer_version": "0.1.2",
             "actor": "human", "kind": "manual_entry", "machine": _MACHINE,
             "day": "2026-06-15", "duration": 1800, "project": _ALPHA}
    metrics = compute_metrics([], [entry], _PARAMETERS)
    report = split.attribute([], [], [entry], metrics, _person(), support.scenario_days())
    [(bucket, held)] = report.figures(_WHOLE_DAY).items()
    self.assertEqual((bucket, held.human_time, held.with_manual, held.durations),
                     ((_ALPHA, None), 0, 1_800_000, 1_800_000))
    self.assertEqual(report.project_figures(_WHOLE_DAY)[_ALPHA].with_manual, 1_800_000)
    self.assertEqual(report.person_figures(_WHOLE_DAY).durations, 1_800_000)
    # the window of 16 June does not hold the start of 15 June
    self.assertEqual(report.figures(_window("2026-06-16T00:00", "2026-06-17T00:00")), {})
    # the window of 14 June alone holds no duration: its end is the anchor of the entry, and
    # the end instant of a window is outside it
    self.assertEqual(report.figures(_window("2026-06-14T00:00", "2026-06-15T00:00")), {})
```

```python
# tests/test_selection.py, SelectionTests
def test_manual_entries_without_an_interval_by_their_day(self):
    def entry(uid: str, timestamp: str, day: str) -> events.Event:
        return _declared(timestamp, uid, kind="manual_entry", schema_version=3, day=day,
                         duration=1800, project="project-a")

    with support.TemporaryFolder() as store_folder:
        # written on 2 December for 30 November: in the report of 30 November
        late = entry("entry-uid-1", "2026-12-02T09:00:00.000Z", "2026-11-30")
        # written on 30 November for 29 November: not in it
        earlier = entry("entry-uid-2", "2026-11-30T10:00:00.000Z", "2026-11-29")
        cancelled = entry("entry-uid-3", "2026-11-30T11:00:00.000Z", "2026-11-30")
        _write(store_folder, [late, earlier, cancelled,
                              _retraction("2026-11-30T12:00:00.000Z", "retraction-uid-1",
                                          cancelled)])
        given = _select(store_folder)
        self.assertEqual([one["event_uid"] for one in given.manual_entries], ["entry-uid-1"])
```

```python
# tests/test_reports.py
def _day_with_a_duration() -> DayFigures:
    """A measured day of one minute of measured human time on Beta and one manual entry
    without an interval of an hour and a half on Beta (ADR 0034): 91 minutes of human
    time, the class person only one minute, and idle the rest of the 86 400 000 ms."""
    beta = BucketFigures(60_000, 5_460_000, 0, 0,
                         {"person_only": 60_000, "supervised": 0, "unattended": 0,
                          "blocked": 0}, 0.0, 0.0, durations=5_400_000)
    person = BucketFigures(60_000, 5_460_000, 0, 0,
                           {"person_only": 60_000, "supervised": 0, "unattended": 0,
                            "blocked": 0, "idle": 86_340_000}, 0.0, 0.0, durations=5_400_000)
    sheet = DayTimesheet(_DAY, "measured_day", 5460, 60,
                         [TimesheetLine((_BETA, None), 60, 5460, None)],
                         {300: 5460, 600: 5460, 900: 5460}, 0.0, 0, 60, [])
    return DayFigures(sheet, person, {_BETA: beta}, {(_BETA, None): beta})

def test_report_day_divides_the_human_time_less_the_durations_between_the_classes(self):
    document = reports.day_document(_day_with_a_duration(), _names())
    person = document["person"]
    # 5460 s of human time; person only and supervised hold 5460 - 5400 = 60 s, and the five
    # classes the 86 400 s of the day: idle 86 400 - 60 = 86 340
    self.assertEqual(person["human_time"], 5460)
    self.assertEqual(person["activity_classes"], {"person_only": 60, "supervised": 0,
                                                  "unattended": 0, "blocked": 0,
                                                  "idle": 86340})
    [beta] = document["projects"]
    self.assertEqual((beta["human_time"], beta["activity_classes"]["person_only"]), (5460, 60))
    self.assertNotIn("durations", person)                    # no new key in the JSON document
    sentence = note("durations_in_no_activity_class", "en")
    self.assertIn(sentence, text.render(document, "en"))
    # a day without a manual entry without an interval shows no such note
    self.assertNotIn(sentence, text.render(reports.day_document(_measured(), _names()), "en"))
```

```python
# tests/test_cli.py
def test_report_period_reads_a_manual_entry_without_an_interval(self):
    # O-5: a duration reaches `report period` through the lines of the days of the period
    # (T1.13), by hand: it counts once, on its day, in the human time of its project; the
    # classes person only and supervised add up to that human time less the duration; and
    # it is an event of work of its day, in the calendar time of its work item (T1.7)
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        run_action(world, ["config", "add", "project", "--id", "project-a",
                           "--name", "Project A"], context)
        run_action(world, ["config", "add", "work-item", "--project", "project-a",
                           "--id", "feature-a", "--name", "Feature A"], context)
        code, _, error = run_action(world, [
            "declared", "add", "manual-entry", "--day", "2026-11-20", "--duration", "1h",
            "--project", "project-a", "--work-item", "feature-a", "--json"], context)
        self.assertEqual(code, 0, error)
        report = ["report", "period", "--from", "2026-11-19", "--to", "2026-11-21",
                  "--json"]
        code, shown, error = run_action(world, report, context)
        self.assertEqual(code, 0, error)
        document = json.loads(shown)
        [project] = document["projects"]
        [item] = document["work_items"]
        # the human time of the project holds the hour once, on 20 November alone: 0 s
        # measured, 3600 s with manual entries, 3600 s in all
        self.assertEqual((project["measured"], project["with_manual_entries"],
                          project["total"]), (0, 3600, 3600))
        # person only and supervised add up to the human time less the duration: 3600 - 3600
        self.assertEqual(project["activity_classes"]["person_only"]
                         + project["activity_classes"]["supervised"], 0)
        # the calendar time of the work item names 20 November alone: one day
        self.assertEqual((item["calendar_days"], item["active_days"], item["first_day"],
                          item["last_day"]), (1, 1, "2026-11-20", "2026-11-20"))
        # the period of 21 November alone holds none of it
        code, shown, error = run_action(world, ["report", "period", "--from", "2026-11-21",
                                                "--to", "2026-11-21", "--json"], context)
        self.assertEqual(code, 0, error)
        alone = json.loads(shown)
        self.assertEqual((alone["projects"], alone["work_items"]), ([], []))
```

  In `tests/test_language.py`: the cases of the notes gain `durations_in_no_activity_class`, en "A manual entry
  without an interval has no instants: the activity classes person only and supervised add up to less than the
  human time, by its duration.", it "Una registrazione manuale senza intervallo non ha istanti: le classi di
  attività solo persona e supervisionato si sommano a meno del tempo persona, della sua durata.", and `NOTE_KEYS`
  holds it: `test_the_retention_advice_of_setup_in_both_languages` (`tests/test_language.py:460`) pins `NOTE_KEYS`, and
  its set gains `durations_in_no_activity_class`.
- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Select the entries by their day** (`architecture.md` › Data flow). `select` adds to
  `manual_entries` the result of `index.manual_entries_of(_day_names(first, last), purges=purges)`, the cancelled
  keys left out, and sorts the list by `timestamp`, equal instants by event key; `intervals_between` keeps the
  entries with an interval, since an entry without one holds no `start`.
- [ ] **Step 4: Count the durations** (`metrics.md` › Human time, › Activity classes, › Attribution). In `metrics`,
  `compute_metrics` gives each manual entry that holds `day` a `ManualDuration` (its `day` as a date, its `duration`
  times 1000) and the others to `manual_parts`, so no duration meets `_entry_span`, the overlaps, or the classes. In
  `attribution`, `attribute` anchors each duration at the start of its local day, the first instant of
  `days.day_parts(day)`, in milliseconds, an instant of a half-open `Span` (`metrics/spans.py`: the start instant
  included, the end instant excluded); `_buckets_inside` adds the milliseconds of each duration whose anchor lies in the
  window to the dimension `durations` (in `_DIMENSIONS`) of the bucket that the entry declares
  (`(entry.get("project"), entry.get("work_item"))`, the bucket of every manual entry). The dimension holds each
  duration as an `int` (the mapping of a bucket holds `durations` as a `list[int]` beside its lists of `Piece`, which
  does not change, so `total` never receives a duration), never a span: `total` measures a union, and every duration of
  one day has the same anchor, so two durations of one holder held as spans would count as the longer one. `_figures_of`
  gives `durations` as the sum of that list and `with_manual` as `total(held["manual"])` plus that sum;
  `project_figures` merges the lists of its buckets, so it sums them too; `person_figures` sums the durations whose
  anchor lies in the window and gives `with_manual` as `total(present)` (the union of the human and the manual spans)
  plus that sum, and `durations`; `human_time`, the split rule, and the activity classes take no part. A window of a
  local day holds the start of that day, and the window of a period the start of each of its days, so `figures`,
  `project_figures`, `person_figures`, and the groups of T2.19 count a duration in the window of its day and in no
  other; a holder that only a duration gives has every class at 0. In `declared`, `day_figures` takes the durations
  through `with_manual`: the lines, the total of a measured day, and the proposal; `_idle_gaps` adds the whole seconds
  of `person.durations` at each idle gap (`metrics.md` › Uncertainty). On a declared day the durations stay in the
  evidence, as the other manual entries do. T2.7b combines the manual entries with an interval at each idle gap.
- [ ] **Step 5: The report** (`command-line.md` › Reports). `_measures` divides `human_time` less
  `_seconds(held.durations)` between person only and supervised, and, for the person, the whole seconds of its
  classes less that same figure among unattended, blocked, and idle; the document gains no key. The text of
  `report day` adds the note `durations_in_no_activity_class` after `activity_classes_do_not_add_up` when the
  person only and the supervised of the person add up to less than its `human_time`, which happens on a day that
  holds a manual entry without an interval and on no other.
- [ ] **Step 6: Run and see it pass**, then the full suite and `python -I tests/style.py`. `BucketFigures`,
  `Metrics`, and `Attribution` are built by position in the code and in the tests of Phase 1; the new fields and the
  new parameter are last with defaults. No expected file of Phase 1 changes: no store of Phase 1 holds a manual entry
  without an interval.
- [ ] **Step 7: Checkpoint.**

### Task T2.7b: `metrics`, `attribution`, `declared` — the manual entries with an interval at each idle gap

**Spec:** `metrics.md` › Uncertainty (each manual entry with an interval combines with the measured human time by its
mode at each idle gap), › Human time (the total human time of a measured day); `command-line.md` › Reports (the human
time at idle gaps of 5, 10, and 15 minutes and at the idle gap in use), › Frozen reports (a figure that differs).
**Covers:** behaviours —; debt —; criteria C5; depends on T2.7a; marks — (P2-30: the manual entries with an interval
at each idle gap).

**Files:**
- Modify: `src/ai_effort_ledger/metrics/classes.py`, `src/ai_effort_ledger/metrics/__init__.py`,
  `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/declared.py`, `tests/test_declared.py`,
  `tests/test_scenarios.py`, `tests/test_cli.py`
- Modify: `tests/fixtures/expected/en/report-day_manual_entries.json`,
  `tests/fixtures/expected/en/report-day_manual_entries.txt`,
  `tests/fixtures/expected/en/report-timesheet_manual_entries.json`,
  `tests/fixtures/expected/en/report-timesheet_manual_entries.txt`,
  `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`,
  `tests/fixtures/expected/it/report-day_manual_entries.json`,
  `tests/fixtures/expected/it/report-day_manual_entries.txt`,
  `tests/fixtures/expected/it/report-timesheet_manual_entries.json`,
  `tests/fixtures/expected/it/report-timesheet_manual_entries.txt`,
  `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt`

**Interfaces:**
- Produces: `Metrics.interval_entries: Sequence[Event] = ()` (last, after `durations`, D13): the manual entries with
  an interval that `compute_metrics` received, in the order of the stream, also those that the measured time covers
  whole; `Attribution.interval_entries` (a property: those of its metrics);
  `with_manual_at_idle_gaps(stream: Stream, manual_entries: Sequence[Event],`
  `parameters: MetricsParameters, window: Sequence[Span]) -> dict[int, int]` (`metrics/classes.py`, exported by
  `metrics`): for each idle gap of `IDLE_GAPS_OF_UNCERTAINTY` and the idle gap in use, the milliseconds inside the
  window of the union of the measured human time at that idle gap and the parts that `manual_parts` gives the entries
  against it.
- Uses: `human_intervals`, `_near`, `IDLE_GAPS_OF_UNCERTAINTY` (`metrics/human.py`); `union`, `intersect`, `total`
  (`metrics/spans.py`); `manual_parts`, `compute_metrics` (`metrics/classes.py`); `attribute`, `Attribution`
  (`attribution/split.py`); `_idle_gaps` (`declared.py`), which adds the durations since T2.7a; in the tests
  `_figures_of`, `_signal`, `_at`, `_ALPHA`, `_MACHINE`, and `_duration_entry` (T2.7a) of `tests/test_declared.py`, with
  the helper `_interval_entry` that Step 1 writes there.

- [ ] **Step 1: Write the failing test**:

```python
# tests/test_declared.py
def _interval_entry(event_uid: str, start: str, end: str, mode: str,
                    **fields: Any) -> events.Event:
    """A manual entry with an interval of the day of the tests, written at noon."""
    return {"schema_version": 1, "source": "ledger", "event_uid": event_uid,
            "timestamp": _at("12:00"), "writer_version": "0.1.2", "actor": "human",
            "kind": "manual_entry", "machine": _MACHINE, "start": start, "end": end,
            "manual_mode": mode, **fields}

def test_the_manual_entries_combine_by_their_mode_at_each_idle_gap(self):
    signals = [_signal(_at("10:00"), "uid-signal-1", repo_hint=_ALPHA),
               _signal(_at("10:10"), "uid-signal-2", repo_hint=_ALPHA)]
    entries = [_interval_entry("uid-overlapping", _at("10:02"), _at("10:05"), "overlapping",
                               project=_ALPHA),
               _interval_entry("uid-additional", _at("10:06"), _at("10:08"), "additional",
                               project=_ALPHA),
               _duration_entry("uid-duration", 1800, project=_ALPHA)]
    figures, _ = _figures_of(signals, manual_entries=entries)
    # 5 min: the signals are 10 min apart, so the measured time is the two minimum attention
    # intervals 09:59-10:00 and 10:09-10:10 = 120 s; the entry in mode overlapping adds its
    # 180 s by union and the entry in mode additional its 120 s, both outside them; + 1800 s
    # = 2220 s. 10 and 15 min: one interval 09:59-10:10 = 660 s holds both entries, which
    # add nothing; + 1800 s = 2460 s. HEAD gives {300: 120, 600: 660, 900: 660}.
    self.assertEqual(figures.timesheet.human_time_at_idle_gaps,
                     {300: 2220, 600: 2460, 900: 2460})
    # the row of the idle gap in use (10 min) is the human time of the day
    self.assertEqual(figures.timesheet.total, 2460)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Combine each entry by its mode at each idle gap** (`metrics.md` › Uncertainty; P2-30: a code fix, no
  change to the page). `compute_metrics` keeps the manual entries with an interval it received in `interval_entries`.
  `_idle_gaps` takes `attribution.interval_entries` and calls `with_manual_at_idle_gaps`, where, for each idle gap, the
  measured human time is that of `human_intervals` at that idle gap over the events near the window (`_near`, as
  `human_time_at_idle_gaps` reads them), an entry in mode `overlapping` joins it by union, and an entry in mode
  `additional` counts where it does not overlap it (`manual_parts` against that measured time); then it adds the
  durations (T2.7a). The row of the idle gap in use equals the human time of the day.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. This is the one change of
  Phase 1 output in M2: the human time at the idle gaps of a day with a manual entry with an interval. Write the twelve
  expected files of **Files** again, and read each changed row against the rule of Step 3, never by blind copy: the
  rows `human_time_at_idle_gaps` of the stores `manual_entries` (`report-day_manual_entries`,
  `report-timesheet_manual_entries`) and `frozen_day` (`report-day_frozen_day`), and the `differences` rows of
  `frozen_day` (the value of now). Two tests change too: in `tests/test_scenarios.py:712`
  (`AttributionScenario.test_day_figures_of_two_sessions`) the row 600 of `human_time_at_idle_gaps` turns 1980, the
  `total` of the day, and the rows 300 and 900 take the values of the rule, each computed by hand;
  `tests/test_cli.py:4316` (`test_two_reports_of_one_action_keep_a_one_sided_row`): after the manual entry of an
  additional hour, the human time at the idle gaps of now turns 3660 against a frozen 60, so a row
  `human_time_at_idle_gaps` joins the exact `differences` list.
- [ ] **Step 5: Checkpoint.**

### Task T2.8: `declared`, `attribution`, `reports` — declared values in `report period`

**Spec:** `metrics.md` › Declared values (declared usage: its values are declared values and take one attribution; they
take no part in activity classes), › Agent time (declared agent time takes no part in the parallel ratio), › Attribution
(names, `declared_project_unknown`); `command-line.md` › Reports (the three columns of the quantities with declared
values), › JSON documents (`report period`: `agent_time`, `declared_agent_time`, `tokens`).
**Covers:** behaviours A2a-20, A2a-22; debt —; criteria C2, C3, C5; depends on T2.7, T1.13, T1.15, T1.18; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/attribution/split.py`,
  `src/ai_effort_ledger/attribution/__init__.py`, `src/ai_effort_ledger/reports/documents.py`,
  `src/ai_effort_ledger/cli/figures.py` (the pipeline of `report period`, T1.13), `tests/test_declared.py`,
  `tests/test_attribution.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/fixtures/text/period-en.txt`,
  `tests/fixtures/text/period-it.txt` (the expected text files of `report period` of T1.15)
- Create: `tests/fixtures/text/period-declared-en.txt` (the expected file with declared values; hand-written,
  invented text)

**Interfaces:**
- Produces: `class DeclaredValues(NamedTuple)`: `agent_time: dict[K, int]` and `tokens: dict[K, dict[str, dict[str,
  int]]]` (key, then model, then token category: the declared values of the parts on the days of the period; a key
  with no value is absent), with the method `of(self, *keys: K) -> tuple[int, dict[str, dict[str, int]]]` (the values
  of the given keys added); `declared_values(parts: Sequence[DeclaredPart], first: date, last: date, key_of:
  Callable[[DeclaredPart], K] = <the bucket>) -> DeclaredValues`, generic in `K`, as `actual_cost_figures` (T2.17),
  so that `declared` names no `Group` (`report period --by-label` passes the group, T2.19): each part goes to
  `key_of(part)`, its key alone. It takes no `unattributed`: every declared part has a bucket, and the parameter of
  `actual_cost_figures` is for the fee that no usage carries; `attribute(session_events, annotations, manual_entries,
  metrics, person, days, confirmations=(), declared_usage: Sequence[Event] = (), *, stream: Stream | None = None) ->
  Attribution` (the new parameter before the keyword-only marker, so the calls of T1.7a keep `stream=`);
  `Attribution.__init__` gains
  `declared_buckets: Sequence[Bucket] = ()`, its last parameter, after `agent_outputs` (T1.5) and `durations`
  (T2.7a); `Attribution.declared_buckets` (the buckets that the declared usage names, each once, the unattributed
  bucket last: the list that `attribute` computes, empty when no declared usage comes).
- Uses: `DeclaredPart`, `declared_usage_parts` (T2.7); `_project_identifiers`, `_work_item_pairs`, `project_names`,
  `declared_project_unknown` (`attribution`); `period_document` (T1.13; a cross-part name), which gains the parameter
  `declared: DeclaredValues`; `work_days`, `entry_work_days`, `active_buckets`, `calendar_time` (T1.7) and
  `select_history` (T1.6), as the pipeline of `report period` runs them (T1.13); `format_cost` (T1.15) and the
  routing of `_value_cell` (`reports/text.py`, T1.18).

- [ ] **Step 1: Write the failing tests**:

```python
def test_declared_values_hold_the_parts_of_the_period(self):          # tests/test_declared.py
    usage = _usage("2026-11-29T21:00:00.000Z", "usage-uid-1", work_item="feature-a",
                   start="2026-11-29T22:00:00.000Z", end="2026-11-30T14:00:00.000Z",
                   duration=57600, model="model-a", tokens={"input": 17})
    parts = declared.declared_usage_parts([usage], support.rome_days())
    one_day = declared.declared_values(parts, date(2026, 11, 30), date(2026, 11, 30))
    self.assertEqual(one_day.agent_time, {("project-a", "feature-a"): 54000})
    self.assertEqual(one_day.tokens, {("project-a", "feature-a"): {"model-a": {"input": 16}}})
    self.assertEqual(one_day.of(("project-a", "feature-a"), ("project-a", None)),
                     # the row of the project adds its work items
                     (54000, {"model-a": {"input": 16}}))
    both = declared.declared_values(parts, date(2026, 11, 29), date(2026, 11, 30))
    # two reports of one day add up to this one
    self.assertEqual(both.agent_time[("project-a", "feature-a")], 57600)
    self.assertEqual(both.tokens[("project-a", "feature-a")]["model-a"]["input"], 17)
    # the default key is the bucket: the key of the part gives the same values
    self.assertEqual(declared.declared_values(parts, date(2026, 11, 29), date(2026, 11, 30),
                                              key_of=lambda part: part.bucket), both)

# tests/test_attribution.py, AttributionTests
def test_declared_usage_takes_one_attribution(self):
    # the inputs of the tests of the class: session events, their `metrics`, a person
    # configuration, the local days
    usage = _note("2026-11-19T09:00:00.000Z", "usage-uid-1", kind="declared_usage", actor="human",
                  tool="claude-code", project="project-b", work_item="feature-b")
    unattributed = _note("2026-11-19T09:00:00.000Z", "usage-uid-2", kind="declared_usage",
                         actor="human", tool="claude-code", duration=600)
    plain = attribution.attribute(session_events, [], [], metrics, person, local)
    given = attribution.attribute(session_events, [], [], metrics, person, local,
                                  declared_usage=[usage, unattributed])
    self.assertEqual(plain.declared_buckets, [])
    # the unattributed bucket last
    self.assertEqual(given.declared_buckets, [("project-b", "feature-b"), (None, None)])
    self.assertEqual(given.work_item_name("project-b", "feature-b"), "feature-b")
    self.assertIn("project-b", given.names)
    self.assertEqual([notice["code"] for notice in given.warnings
                      if notice["values"].get("project") == "project-b"],
                     ["declared_project_unknown"])

# tests/test_reports.py, on the figures of T1.13
def test_period_document_holds_the_declared_values(self):
    # 54000 s declared for project-a / feature-a
    document = period_document(..., declared=one_day)
    row = next(one for one in document["work_items"] if one["work_item"]["id"] == "feature-a")
    self.assertEqual(row["declared_agent_time"], 54000)
    self.assertEqual(row["agent_time"], measured_agent_time + 54000)
    # the declared part takes no part
    self.assertEqual(row["parallel_ratio"], ratio_of_the_measured_agent_time)
    self.assertEqual([one["declared"] for one in row["tokens"]], [{"input": 16}])
# and its measured figures are 0
def test_a_project_that_only_declared_usage_names_has_a_row(self):
# criterion 3, in JSON: the `declared_agent_time` of the documents of 29 and of 30 November
# (3600 and 54000) adds up to that of the document of the two days (57600)
def test_the_declared_agent_time_of_two_one_day_documents_adds_up_in_the_document(self):
def test_declared_values_change_no_activity_class(self):

# tests/test_cli.py: a work item that only `declared add usage --day 2026-11-20` names is an
# active bucket of the period (T1.7, T1.13): `report period --from 2026-11-19 --to 2026-11-21
# --json` gives its row `calendar_days` 1, `active_days` 1, `first_day` and `last_day`
# "2026-11-20", as T2.7a's test of a manual entry without an interval does
def test_report_period_gives_the_calendar_of_a_work_item_of_declared_usage_alone(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Give the declared values their place** (`metrics.md` › Declared values, › Agent time; `command-line.md`
  › JSON documents). `declared_values` keeps the parts whose `day` is in the period and adds them by the key that
  `key_of` gives, the bucket by default, so a labelled usage without a project keeps its label under `--by-label`;
  `of` adds the values of the keys that a holder covers (the person: every bucket; a project: its buckets, with and
  without a work item; a work item: its bucket; the unattributed bucket: `(None, None)`). `attribute` takes the declared
  usage as `declared_usage`: `_project_identifiers` and `_work_item_pairs` count its projects and work items, so each
  gets a name; the projects that nothing resolves give `declared_project_unknown`, as those of the manual entries do;
  the constructor stores `declared_buckets`. The pipeline of `report period` computes `declared_usage_parts` once and
  gives the parts to `declared_values` and the events to `attribute`. The days of work of the period (T1.13: `work_days`
  merged with `entry_work_days`) take the declared usage of the selection: the pipeline passes
  `selection.declared_usage` as the `declared_usage` of `entry_work_days`, `()` in M1, so a work item that only a
  declared usage names is one of the active buckets (`active_buckets`, T1.7); `select_history` and the calendar cover
  it, as they cover every work-item row that `period_document` writes. `period_document` writes on each holder
  `declared_agent_time` and an `agent_time` that holds it, and on each row of `tokens` the object `declared`; the
  parallel ratio and the activity classes stay on the measured values. The text of T1.15 shows the three columns of
  agent time and of token usage from its first expected file (the declared column at zero in M1): here only the values
  change, and its expected files gain one with declared values. A figure of a period that this task fills is a
  duration (`agent_time`, `declared_agent_time`) or a count of tokens: in the text of `differences` each goes through
  the routing of `_value_cell` (T1.18), which shows a duration in its form and a cost through `format_cost`; a new
  cost or duration figure of a period joins that routing.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.9: `cost` — the list-price cost of declared usage with a model

**Spec:** `metrics.md` › Cost (the paragraph that prices declared token usage; a category without a price makes the cost
unknown; the warnings `model_without_price` and `model_without_provider`); `command-line.md` › JSON documents
(`model_without_price`, `model_without_provider`), › Exit codes (3); `configuration.md` › Format (the layers of the
price table).
**Covers:** behaviours A2a-23; debt —; criteria C5; depends on T2.8, T1.10, T1.11; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cost/list_price.py` (the file of T1.9), `src/ai_effort_ledger/cost/__init__.py`
  (it re-exports the public names), `tests/test_cost.py`

**Interfaces:**
- Produces (`cost/list_price.py`, in `__all__`): `class PartCost(NamedTuple)`: `part: DeclaredPart`,
  `cost: Decimal | None`, `currency: str | None` — the exact list-price cost of the token usage of one part on its local
  day, or `None` when a token category with a count
  above 0 has no price; `declared_part_costs(parts: Sequence[DeclaredPart], prices: PriceTable, providers:
  ProviderTable) -> tuple[list[PartCost], list[dict]]`: one `PartCost` for each part that holds a model, in the order
  of the parts, and the notices as values (code and values).
- Uses: `DeclaredPart` (T2.7); `ProviderTable.provider_of(model, day)`, `models_without_provider(used)` (T1.8),
  `PriceTable.row_of(provider, model, day, input_length)` (T1.9; `input_length` 0 gives the row without a threshold),
  `list_price_cost(output, row) -> Priced` (T1.9), with the shipped rows of T1.11; the notices `model_without_provider`
  and `model_without_price` in the values that T1.8 and T1.9 give them (`model`, and `unpriced`).

- [ ] **Step 1: Write the failing tests**:

```python
def _usage(timestamp: str, uid: str, **fields: Any) -> events.Event:
    return {"kind": "declared_usage", "schema_version": 3, "source": "ledger", "actor": "human",
            "tool": "claude-code", "project": "project-a", "event_uid": uid,
            "timestamp": timestamp, **fields}

def test_declared_tokens_are_priced_by_the_row_without_a_threshold(self):   # tests/test_cost.py
    # the person configuration holds [[model_provider]] model-a / provider-a.example from
    # 2026-11-01 and a [[price]] row of provider-a.example and model-a in EUR from 2026-11-01:
    # tokens input "4" and output "20" per million; no shipped row
    usage = _usage("2026-11-29T21:00:00.000Z", "usage-uid-1",
                   start="2026-11-29T22:00:00.000Z", end="2026-11-30T14:00:00.000Z",
                   model="model-a", tokens={"input": 17_000_000, "output": 1_000_000})
    # 1 hour on 29 November, 15 hours on 30 November
    parts = declared.declared_usage_parts([usage], support.rome_days())
    costs, notices = cost.declared_part_costs(
        parts, cost.PriceTable(person), cost.ProviderTable(person))
    self.assertEqual([(one.part.day.isoformat(), one.cost, one.currency) for one in costs],
                     [("2026-11-29", Decimal("5.50"), "EUR"),
                      ("2026-11-30", Decimal("82.50"), "EUR")])
    self.assertEqual(notices, [])
# tokens cache_read above 0 and no price: cost None,
def test_a_category_without_a_price_leaves_the_cost_unknown(self):
    # one `model_without_price` naming model-a and cache_read
    ...
# cost None, one `model_without_provider` and one `model_without_price` naming model-a (Step 3)
def test_a_model_without_a_provider_is_named(self):
# a part without a model: costs == []; a part with a model and no tokens: one PartCost of cost 0
def test_a_part_without_a_model_has_no_list_price_cost_and_one_without_tokens_costs_zero(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Price the parts** (`metrics.md` › Cost). For each part that holds token usage and a model: the
  provider of the model on `part.day` (`providers.provider_of`); the price row of that provider and model without a
  threshold, valid on `part.day` (`prices.row_of` with an input length of 0); `list_price_cost` on an event that holds
  the `tokens` of the part alone; the cost is the sum, over the token categories with a count above 0, of the count
  times the price per million tokens, exact in `Decimal`. No request count and no price factor takes part: a declared
  part is priced as an output whose factors all have the multiplier 1. A category with a count above 0 and no price
  leaves the cost `None` and gives `model_without_price`; a model without a provider gives `model_without_provider` and
  `model_without_price` both: the page warns `model_without_price` "for every model in use with no valid price", and a
  model with no provider has no valid price (`metrics.md` › Cost). `declared_part_costs` builds `used` — the local day
  of each part, by model — and calls `models_without_provider` with it (T1.8), as `list_price_costs` does (T1.9), so
  its notices hold both codes. The currency is that of the row. A part with a model and no token usage is listed with
  the cost `0`: nothing of it is priced, so it needs no price row and its `currency` is `None`. A part without a model
  is not listed: it has no provider, so no cost source pays it, and it takes no part in the divisions of T2.15 and
  T2.16 (a plan choice: the page pays declared usage with a model only).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.10: `configuration`, `reports` — the reader of `[[cost_source]]`; the cost sources in the report record

**Spec:** `configuration.md` › Format (the row `[[cost_source]]`, the last paragraphs: the unique name, the values the
reader cannot accept), › To be confirmed (the keys of type `imported`); `command-line.md` › JSON documents
(`configuration_entry_unknown`); `architecture.md` › Report record; `metrics.md` › Reproducibility; ADR 0027, ADR 0030.
**Covers:** behaviours A2a-28, A2c-09; debt Q-51; criteria C9; depends on T1.1, T1.16, T2.2; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`,
  `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/reports/record.py`,
  `src/ai_effort_ledger/reports/frozen.py`, `tests/test_configuration.py`, `tests/test_reports.py`
- Modify tests: `tests/fixtures/expected/en/`, `tests/fixtures/expected/it/` (each expected JSON file whose document
  holds `record`, as in T1.16)

**Interfaces:**
- Produces: `class CostSource(NamedTuple)`: `name: str`, `type: str`, `provider: str`, `first: date`, `last: date |
  None`, `tool: str | None`, `fee: str | None` (the decimal text of the file, as `PriceRow` keeps its prices),
  `currency: str | None`, `billing_period: str | None`, `renewal_day: date | None`, `line: int`;
  `PersonConfiguration.cost_sources: tuple[CostSource, ...] = ()` at the end, after `label_keys` (D13);
  `COST_SOURCE_TYPES =
  ("subscription", "metered", "imported")`, `BILLING_PERIODS = ("month", "year")`, and `COST_SOURCE_KEYS: dict[str,
  frozenset[str]]` (the keys that each type takes: `metered` and `imported` take `name`, `type`, `provider`, `from`,
  `to`, and `tool`; `subscription` also `fee`, `currency`, `billing_period`, and `renewal_day`); `is_fee(text: str) ->
  bool` in `configuration/forms.py` (a decimal with at most six decimals).
- Uses: `_entries`, `_text`, `_day`, `_optional_day`, `ConfigurationUnreadable`, `_leave_out_unnamed` (T1.1),
  `is_currency`, `is_decimal` (T1.4), `dated_fact_conflict` (T0.8); `report_record` (`reports/record.py`);
  `_record_changes`, `_DATED_PARTS`, `_RECORD_KINDS`, `_RECORD_KEYS` (`reports/frozen.py`); `_LATER_PHASES`
  (`tests/test_configuration.py`).

- [ ] **Step 1: Write the failing tests**:

```python
_COST_SOURCES = _MINIMAL + """
[[cost_source]]
name = "Subscription A"
type = "subscription"
provider = "provider-a.example"
from = 2026-11-15
fee = "100.00"
currency = "EUR"
billing_period = "month"

[[cost_source]]
name = "Metered A"
type = "metered"
provider = "provider-a.example"
from = 2026-11-15
to = "2026-12-31"
tool = "claude-code"
"""

def test_cost_sources_read_by_their_type(self) -> None:               # tests/test_configuration.py
    with support.TemporaryFolder() as folder:
        person = _person(folder, _COST_SOURCES)
    first, second = person.cost_sources
    self.assertEqual((first.name, first.type, first.provider, first.first.isoformat(), first.last,
                      first.tool, first.fee, first.currency, first.billing_period,
                      first.renewal_day),
                     ("Subscription A", "subscription", "provider-a.example",
                      "2026-11-15", None, None, "100.00", "EUR", "month", None))
    self.assertEqual((second.type, second.last.isoformat(), second.tool, second.fee,
                      second.currency),
                     ("metered", "2026-12-31", "claude-code", None, None))
    self.assertEqual(person.warnings, ())

def test_cost_source_that_the_reader_cannot_accept_is_unreadable(self) -> None:
    # each entry below, joined as `_MINIMAL + "\n" + text` as in T2.2: ConfigurationUnreadable at
    # the line of the entry (line 5)
    # without `name`; without `from`; type "other"; a subscription without `fee`, without
    # `currency`,
    # without `billing_period`; fee "1.1234567"; fee "12,50"; currency "eur"; billing_period
    # "week";
    #   from 2026-12-05 with to 2026-12-01
def test_a_metered_source_with_the_keys_of_a_subscription_warns_and_pays_as_metered(self):   # Q-51
    # a [[cost_source]] of type metered that holds fee, currency, billing_period, and renewal_day:
    # person.warnings holds four `configuration_entry_unknown`, each naming its key and the line;
    # person.cost_sources[0].fee is None and its type is "metered"
# type "imported" reads; its other keys are left
def test_an_imported_source_reads_with_the_keys_that_are_known(self):
def test_a_renewal_day_reads_before_or_after_from(self):               # optional; a local date
```

In `tests/test_reports.py`: `test_the_record_holds_the_cost_sources` —
`report_record(...)["dated_facts"]["cost_sources"]` is, for `_COST_SOURCES`, the two entries as objects with `name`,
`type`, `provider`, `from`, `to`, `tool`, `fee`, `currency`, `billing_period`, and `renewal_day` (`null` for an absent
one), in the order of the file; a person configuration without cost sources gives `[]`.
`test_a_record_without_cost_sources_is_no_change`: `_record_changes` between a record that holds no `cost_sources` under
`dated_facts` (a record of 0.1.1) and one that holds `[]` gives no row (D18).
`test_a_changed_cost_source_is_a_row_of_changed`: a frozen record whose cost source holds `fee` `"100.00"` and a record
of now that holds `"120.00"` give one row of `changed`, path `dated_facts.cost_sources[0]`, with the frozen row and the
row of now.

```python
# tests/test_reports.py
def test_the_record_holds_the_cost_sources(self) -> None:
def test_a_record_without_cost_sources_is_no_change(self) -> None:
def test_a_changed_cost_source_is_a_row_of_changed(self) -> None:
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read the entry and record it** (`configuration.md` › Format; `architecture.md` › Report record). The
  entry `cost_source` leaves `_LATER_PHASE` and joins `_NAMED_KEYS`. `_cost_source(entry, path, line)` reads `name`,
  `type`, `provider`, and `from` (`_text` and `_day`); `to` and `tool` are optional, and `to` before `from` makes the
  file unreadable. The keys
  that the type does not take go through `_leave_out_unnamed` with `configuration_entry_unknown` and the entry applies
  without them (Q-51: a `metered` source that holds the keys of a subscription pays as metered); the keys of `imported`
  beyond the six are open (`configuration.md` › To be confirmed), so they are left out the same way. For `subscription`,
  `fee` (`is_fee`), `currency` (`is_currency`, D15), and `billing_period` are needed and `renewal_day` is optional
  (`_optional_day`). A value of the wrong form, a key that is needed and absent, and a `type` or a `billing_period`
  outside its set make the file unreadable at the line of the entry. `report_record` adds `cost_sources` under
  `dated_facts`. `reports/frozen.py`: `_DATED_PARTS` gains `"cost_sources"` and `_RECORD_KINDS["dated_facts"]` gains
  `"cost_sources": _list`, so `changed` compares them; `_RECORD_KEYS` does not, because a record of 0.1.1 holds no
  such member (as T1.16 does for its members). In `tests/test_configuration.py`, the `[[cost_source]]` of
  `_LATER_PHASES` gains the keys of a valid subscription (`provider`, `from`, `fee`, `currency`, `billing_period`), so
  `test_later_phase_keys_are_accepted` and the test of T1.1 that the later-phase entries give no warning still pass with
  no warning. The stop on two cost sources of one name belongs to the commands that need them: T2.11 checks it in
  `append_entry`, under the lock, before the write (`_CONFLICT_KEYS`, T0.8), and T2.12 stops with `DatedFactConflict`
  through `dated_fact_conflict`, as T1.8 does on the price rows.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. Write again by hand, as
  T1.16 Step 4 does: run the command on its fixture store in each language, read the output against the rule, then
  save it as the file of `en/` and `it/`, each expected JSON file whose document holds `record`; read each written file
  against the rule before it replaces the old one. `tests/test_reports.py:378`, which asserts the exact `dated_facts`
  of a record, gains `"cost_sources": []`.
- [ ] **Step 5: Checkpoint.**

### Task T2.11: `configuration`, `cli` — `config add cost-source`

**Spec:** `command-line.md` › Configuration entries (`cost-source`), › Form (a decimal, a currency, a day), › Exit codes
(`dated_fact_conflict`, `missing_argument`, `conflicting_arguments`, `wrong_value`); `configuration.md` › Writes, ›
Format (the name of a cost source is unique); ADR 0027.
**Covers:** behaviours A2a-29, A2b-31, A2c-20 (the part `config add cost-source`); debt —; criteria C9; depends on
T2.10, T2.2, D15; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/arguments.py`,
  `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`,
  `tests/test_configuration.py`, `tests/fixtures/expected/en/help_config-add.txt`,
  `tests/fixtures/expected/it/help_config-add.txt`

**Interfaces:**
- Produces: `ENTRY_KEYS["cost_source"] = ("name", "type", "provider", "from", "to", "tool", "fee", "currency",
  "billing_period", "renewal_day")`; `_CHECKS["cost_source"]` (name, provider, and tool: a non-empty text; type:
  `subscription` or `metered`; `from`, `to`, and `renewal_day`: a day; fee: `is_fee`; currency: `is_currency`;
  `billing_period`: `month` or `year`); `_REQUIRED["cost_source"] = ("name", "type", "provider", "from")`;
  `_OPTION_KEYS` gains `type`, `provider`, `fee`, `currency`, `billing_period`, and `renewal_day`; the new options
  `--type`, `--provider`, `--fee`, `--currency`, `--billing-period`, and `--renewal-day` of `config add`
  (`--from`, `--to`, `--name`, and `--tool` exist already), and the help keys of the new ones;
  `_CONFLICT_KEYS["cost_source"]` in `configuration/writes.py`, the key of a cost source: its name.
- Uses: `is_fee`, `is_currency`, `BILLING_PERIODS`, `CostSource` (T2.10, T1.4); `_CONFLICT_KEYS`,
  `dated_fact_conflict`, and `DatedFactConflict` (T0.8); `append_entry`, `WrongValue` (`configuration/writes.py`);
  `read_day`, `check_values` (`cli/arguments.py`); `_OPTION_KEYS`, `_REQUIRED`, `_values`, `_dated`, `_flag`,
  `_entries` (`cli/store_actions.py`).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py, TestStoreActions
def test_config_add_cost_source_by_type(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        code, shown, error = run_action(world, [
            "config", "add", "cost-source", "--name", "Subscription A", "--type", "subscription",
            "--provider", "provider-a.example", "--from", "2026-11-15", "--fee", "100.00",
            "--currency", "EUR", "--billing-period", "month", "--renewal-day", "today",
            "--json"], context)
        self.assertEqual(code, 0, error)
        envelope = json.loads(shown)
        self.assertEqual((envelope["entry"], envelope["renewal_day"]),
                         ("cost_source", "2026-11-24"))
        source = configuration.read_person_configuration(world.store).cost_sources[0]
        self.assertEqual((source.name, source.type, source.fee, source.renewal_day.isoformat()),
                         ("Subscription A", "subscription", "100.00", "2026-11-24"))
        code, _, error = run_action(world, [
            "config", "add", "cost-source", "--name", "Metered A", "--type", "metered",
            "--provider", "provider-a.example", "--from", "2026-11-15", "--to", "2026-12-31",
            "--tool", "claude-code", "--json"], context)
        self.assertEqual(code, 0, error)
        self.assertEqual([one.type for one in
                          configuration.read_person_configuration(world.store).cost_sources],
                         ["subscription", "metered"])

def test_config_show_lists_the_cost_sources(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        code, _, error = run_action(world, [
            "config", "add", "cost-source", "--name", "Subscription A", "--type", "subscription",
            "--provider", "provider-a.example", "--from", "2026-11-15", "--fee", "100.00",
            "--currency", "EUR", "--billing-period", "month", "--json"], context)
        self.assertEqual(code, 0, error)
        code, _, error = run_action(world, [
            "config", "add", "cost-source", "--name", "Metered A", "--type", "metered",
            "--provider", "provider-a.example", "--from", "2026-11-15", "--to", "2026-12-31",
            "--tool", "claude-code", "--json"], context)
        self.assertEqual(code, 0, error)
        code, shown, error = run_action(world, ["config", "show", "--json"], context)
        self.assertEqual(code, 0, error)
        entries = json.loads(shown)["entries"]
        # the place of the row in configuration.md › Format, after the label keys (T2.2); in
        # the order of the file; each with the keys it holds
        self.assertEqual([one["entry"] for one in entries[-2:]], ["cost_source", "cost_source"])
        self.assertEqual(entries[-2],
                         {"entry": "cost_source", "name": "Subscription A", "type": "subscription",
                          "provider": "provider-a.example", "from": "2026-11-15", "fee": "100.00",
                          "currency": "EUR", "billing_period": "month", "layer": "person"})
        self.assertEqual(entries[-1],
                         {"entry": "cost_source", "name": "Metered A", "type": "metered",
                          "provider": "provider-a.example", "from": "2026-11-15",
                          "to": "2026-12-31", "tool": "claude-code", "layer": "person"})
        code, shown, error = run_action(world, ["config", "show"], context)
        self.assertEqual(code, 0, error)
        self.assertIn("\ncost_source name=Metered A type=metered provider=provider-a.example"
                      " from=2026-11-15 to=2026-12-31 tool=claude-code person\n", shown)

def test_config_add_cost_source_refuses_what_the_spec_refuses(self) -> None:
    # each line: exit 2 and the file unchanged, on the world of the test above
    # --type metered with --fee, with --renewal-day -> conflicting_arguments naming cost-source and
    # the option
    # --type subscription without --fee -> missing_argument naming --fee (also --currency,
    # --billing-period)
    #   --type imported                               -> the command line takes no such type
    #   --fee 1.1234567; --fee 12,50                  -> wrong_value naming --fee
    #   --currency eur                                -> wrong_value naming --currency
    #   --billing-period week                         -> the command line takes no such value
    #   --from 2026-12-05 --to 2026-12-01             -> wrong_value naming --to

def test_config_add_cost_source_with_a_name_the_file_holds_stops(self) -> None:
    # after `Subscription A` exists: the same `--name` again -> exit 1, `dated_fact_conflict` with
    # `first` and `second`,
    # and the file unchanged (the check comes before the write)
```

The conflict of two cost sources of one name is checked by `append_entry` itself, under the lock:

```python
# tests/test_configuration.py
def test_append_refuses_a_cost_source_with_the_name_of_a_source(self) -> None:
    with support.TemporaryFolder() as work:
        path = work / "configuration.toml"
        path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n',
                        encoding="utf-8")
        first = {"name": "Subscription A", "type": "metered", "provider": "provider-a.example",
                 "from": "2026-11-15"}
        configuration.append_entry(work, work / "lock", "cost_source", first)
        before = path.read_bytes()
        with self.assertRaises(configuration.DatedFactConflict):
            configuration.append_entry(work, work / "lock", "cost_source",
                                       {**first, "from": "2026-12-01"})
        self.assertEqual(path.read_bytes(), before)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the entry** (`command-line.md` › Configuration entries; `configuration.md` › Writes).
  `arguments.py` declares the new options on `config add`: `--type` with the choices `subscription` and `metered` (the
  type `imported` is not taken while its keys are open), `--billing-period` with the choices of `BILLING_PERIODS`,
  `--renewal-day` with the reader `read_day` (`values["renewal_day"] = ("--renewal-day", read_day)`), as `--to`, and
  `--provider`, `--fee`, and `--currency` as text; `--from`, `--to`, `--name`, and `--tool` exist already.
  `store_actions.py` adds the six dests to `_OPTION_KEYS`, which the conflict check of `_values` and the remap of a
  wrong value in `config_add` read. In `_values`: `renewal_day` joins the keys that the loop of `_dated` reads (`from`
  and `to` today, `cli/store_actions.py:214`), so `--renewal-day today` gives the local day of the run; `_dated` names
  the option the person typed, so its two `WrongValue(f"--{key}", value)` (`cli/store_actions.py:241,246`) become
  `WrongValue(_flag(key), value)`, and a wrong `--renewal-day` names `--renewal-day`; the four keys of a subscription
  given with `--type metered` stop with `ConflictingArguments`, which names the entry and each of them; a subscription
  without one of `--fee`, `--currency`, or `--billing-period` stops with `MissingArgument`; `--to` before `--from` stops
  with `WrongValue` naming `--to`. `_CHECKS` holds the checks of each key (`is_fee`, `is_currency`: D15), and
  `append_entry` reads the file again after the append. `_CONFLICT_KEYS["cost_source"]` (T0.8) keys a cost source by its
  name; `append_entry` runs it under the lock, on the rows of the file and then the new values, and a pair stops with
  `DatedFactConflict` (`first`, `second`) before the write, as a second entry of one start does (T0.8). `_values` runs
  no such check. `config show` (`_entries`) lists each cost source where its row stands in `configuration.md` › Format,
  after the label keys (T2.2), with the keys it holds, `from`, `to`, and `renewal_day` as days, and `layer` `person`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The two expected files
  `help_config-add.txt` gain the lines of the new options.
- [ ] **Step 5: Checkpoint.**

### Task T2.12: `cost`, `language` — the cost source that pays each output; the actual cost of `metered` and `imported`

**Spec:** `metrics.md` › Cost (the paragraph on the cost source that pays each agent output; the figure of a cost);
`command-line.md` › JSON documents (`cost_source_conflict`, `output_without_cost_source`, `imported_cost_unknown`),
› Exit codes; `configuration.md` › Format (`[[cost_source]]`); ADR 0027, ADR 0013.
**Covers:** behaviours A2a-30, A2a-31, A2b-36, A2b-39, A2b-42, A2c-16; debt —; criteria C5, C6; depends on T2.9, T2.10;
marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/sources.py`
- Modify: `src/ai_effort_ledger/cost/__init__.py` (it re-exports the public names), `src/ai_effort_ledger/language.py`,
  `tests/test_cost.py`, `tests/test_language.py`

**Interfaces:**
- Produces (`cost/sources.py`, in `__all__`): `class Usage(NamedTuple)`: `kind: str` (`"agent_output"` or
  `"declared_usage"`), `key: EventKey`, `order: tuple` (the value of `events.event_order` of its event: source,
  session, event identifier; the key of a native output holds no session and no event identifier, so the order
  travels beside the key), `day: date`, `instant: datetime`, `bucket: Bucket`, `model: str`, `tool: str`,
  `list_price: Decimal | None`, `currency: str | None` (the currency of its list-price cost: `None` when the cost is
  known and 0 and nothing names one; such a usage stays out of the currencies of its billing period, T2.16) — one agent
  output or one part of declared usage with a model and no declared cost;
  `usage_of_parts(parts: Sequence[DeclaredPart], part_costs: Sequence[PartCost]) -> list[Usage]` (the parts that hold
  a model and no declared cost, with the list-price cost that `part_costs` gives them: 0 for a part without token
  usage; `instant` is `part.instant`, the tie instant of T2.7; `order` is `events.event_order(part.key.to_json())`,
  exact for a ledger key); `match_cost_sources(usage: Sequence[Usage], sources:
  Sequence[CostSource], providers: ProviderTable, first: date, last: date) -> `tuple[list[PaidUsage], list[dict]]`,
  with `class PaidUsage(NamedTuple)`: `usage: Usage`, `cost_source: CostSource | None`, `conflict: bool`;
  `actual_costs(paid: Sequence[PaidUsage]) -> list[ActualCost]`, with `class ActualCost(NamedTuple)`: `usage: Usage`,
  `cost_source: CostSource | None`, `cost: Decimal | None`, `currency: str | None`, `upper_bound: bool`,
  `provisional: bool`; the codes `cost_source_conflict` (a configuration error: `first`, `second`, `model`; one for
  each pair of sources and model, the first pair in the order of the file),
  `output_without_cost_source` (`model`, `count`, `first`, `last`; one for each model, in the order of the model
  identifiers as text, among the usage whose `day` is from `first` to `last`: the days of the report),
  `imported_cost_unknown` (`cost_source`; one for each imported source that pays usage whose `day` is from `first` to
  `last`).
- Uses: `DeclaredPart` (T2.7), `PartCost` (T2.9), `CostSource` (T2.10); `ProviderTable` (T1.8, `provider_of(model,
  day)`); `OutputCosts.costs: dict[EventKey, OutputCost]` (T1.9), from which `cli` builds the `Usage` values of the
  outputs, each `order` from the event of its output; `event_order` (`events`); `sum_of_costs` (T1.10);
  `dated_fact_conflict` and `DatedFactConflict` (T0.8).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; the person configuration is written by hand in a
  temporary store folder and read with `read_person_configuration`):

```toml
# model-a -> provider-a.example; model-b -> provider-b.example; model-c -> provider-c.example,
# from 2026-11-01
[[model_provider]]
[[cost_source]]
name = "Subscription A"            # subscription, provider-a.example, from 2026-11-15
[[cost_source]]
# metered, provider-b.example, from 2026-11-01, to 2026-11-30, tool "claude-code"
name = "Metered B"
[[cost_source]]
name = "Imported C"                # imported, provider-c.example, from 2026-11-01
```

```python
def test_each_output_is_paid_by_the_one_cost_source(self):
    def output(model: str, day: str, tool: str = "claude-code") -> cost.Usage:  ...
    paid, notices = cost.match_cost_sources(
        [output("model-a", "2026-11-20"), output("model-b", "2026-11-20"),
         output("model-b", "2026-12-05"), output("model-b", "2026-11-20", "other-tool")],
        person.cost_sources,
        providers,
        date(2026, 12, 1),
        date(2026, 12, 31))
    self.assertEqual([one.cost_source.name if one.cost_source else None for one in paid],
                     # after `to`; another agent tool
                     ["Subscription A", "Metered B", None, None])
    self.assertEqual(notices, [{"code": "output_without_cost_source",
                                # December alone: the output of 11-20 is outside the report
                                "values": {"model": "model-b", "count": 1, "first": "2026-12-05",
                                           "last": "2026-12-05"}}])
def test_two_cost_sources_that_match_are_a_configuration_error(self):
    # a second subscription for provider-a.example: cost_source_conflict with first
    # "Subscription A", second "Subscription D",
    # model "model-a"; the output has no cost source and conflict True; an output before 2026-11-15
    # has none of the two; two outputs of model-a that both match give one error, not two
def test_an_imported_source_pays_with_an_unknown_actual_cost(self):
    # model-c on a day of the report: paid by Imported C; one imported_cost_unknown naming it;
    # actual_costs gives cost None
def test_an_imported_source_that_pays_only_outside_the_report_gives_no_notice(self):
    # model-c on 2026-11-20, outside a report of December: Imported C pays it, and no
    # imported_cost_unknown
    usage = cost.Usage("agent_output", events.EventKey("example_tool", native_id="native-1"),
                       events.event_order({"source": "example_tool", "session_id": "session-1",
                                           "event_uid": "output-uid-1"}),
                       date(2026, 11, 20), support.utc("2026-11-20T10:00"), ("project-a", None),
                       "model-c", "claude-code", Decimal("1.00"), "EUR")
    paid, notices = cost.match_cost_sources(
        [usage], person.cost_sources, providers, date(2026, 12, 1), date(2026, 12, 31))
    self.assertEqual([one.cost_source.name if one.cost_source else None for one in paid],
                     ["Imported C"])
    self.assertEqual(notices, [])
def test_the_actual_cost_of_a_metered_source_is_the_list_price_of_what_it_pays(self):
    # two outputs paid by Metered B, list prices 2.00 and None (EUR): ActualCost 2.00 and None,
    # upper_bound False
def test_a_declared_part_with_a_model_and_no_cost_is_matched_by_its_day(self):
    # a part of model-a on 2026-11-29: paid by Subscription A; a part of model-a without
    # tokens: a `Usage` of list-price cost 0; a part without a model: no `Usage`; a part
    # with a declared cost is not in `usage_of_parts`
# DatedFactConflict before any figure
def test_two_cost_sources_of_one_name_stop_with_dated_fact_conflict(self):
def test_no_cost_source_at_all_names_each_model_once(self):
    # a person without cost sources: one output_without_cost_source for each model, with its count
    # and its first and last day; no other notice
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Match the cost sources** (`metrics.md` › Cost). Before any figure, two cost sources of one name stop
  with `DatedFactConflict` (`dated_fact_conflict` keyed by name). For each value of `usage`: the provider of its model
  on its day; a cost source matches when its provider is that provider, its interval of local days holds the day, and
  its agent tool, when it names one, is the agent tool of the usage. One match pays it; two or more are the
  configuration error `cost_source_conflict` — one for each pair of sources and model, the first pair in the order of
  the file — and the usage has no cost source; none joins the `output_without_cost_source` of its model: one warning
  for each model names the model, the number of those outputs and parts of declared usage, and the first and the last
  local day that holds one, in the order of the model identifiers as text. The warning counts the usage whose `day` is
  from `first` to `last`, the days of the report (`command-line.md` › JSON documents): the usage of a billing period
  outside the days of the report (T2.14) is paid and takes its share of a fee, and the warning does not count it.
  `match_cost_sources` also gives `imported_cost_unknown` for each imported source that pays usage whose `day` is from
  `first` to `last`, counted as for `output_without_cost_source`: a source that pays only outside the report gives
  none. `actual_costs`: a `metered` source costs its list-price cost (`upper_bound` false); an `imported` source costs
  nothing known (`None`); a `subscription` source is left for T2.15 (`None` in this task). A declared part with a
  declared cost is no `Usage`: its declared cost is its actual cost (T2.17). A declared part with a model and no
  declared cost is a `Usage` with or without token usage: `output_without_cost_source` names declared usage with a
  model that declares no cost (`command-line.md` › JSON documents); a part without a model is no `Usage`, because no
  provider names it. The three codes join `language` with their English and Italian texts; none joins
  `INCOMPLETE_CODES` (a configuration error already gives exit code 3).
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`
  (`tests/test_language.py::test_codes_are_the_table_of_the_spec` takes the three codes).
- [ ] **Step 5: Checkpoint.**

### Task T2.13: `cost` — the billing periods of a subscription

**Spec:** `metrics.md` › Cost (the two paragraphs on the billing periods of a `subscription` cost source);
`configuration.md` › Format (`billing_period`, `renewal_day`);
`docs/research/billing-cycle-2026-11.md`; ADR 0013.
**Covers:** behaviours A2a-32; debt —; criteria C5; depends on T2.12; marks —.

**Files:**
- Create: `src/ai_effort_ledger/cost/billing.py`
- Modify: `src/ai_effort_ledger/cost/__init__.py` (it re-exports the public names), `tests/test_cost.py`

**Interfaces:**
- Produces (`cost/billing.py`, in `__all__`): `class BillingPeriod(NamedTuple)`: `first: date`, `last: date` (the
  first and the last local day, both in the period), `fee: Decimal`, `currency: str`, `source: CostSource` (the
  subscription whose period it is, which `billing_periods` sets); `billing_periods(source:
  CostSource, first: date, last: date) ->
  list[BillingPeriod]`: the whole billing periods of the subscription that meet the local days from `first` to `last`,
  from the one that holds the `from` of the cost source to the one that holds its `to` (when it has one), in the order
  of their starts; `billing_period_open(period: BillingPeriod, today: date) -> bool` (the period has not ended on the
  local day `today`).
- Uses: `CostSource` (T2.10: `first`, `last`, `fee`, `currency`, `billing_period`, `renewal_day`).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; `_source(...)` builds a `CostSource` of type
  `subscription` from 2025-01-01 with no `to`, with the given renewal day, billing period, and fee; a test gives `first`
  and `last` when it needs another interval):

```python
def test_monthly_periods_return_to_the_renewal_day(self):
    source = _source(name="Subscription A", fee="20.00", renewal_day=date(2026, 1, 31))
    periods = cost.billing_periods(source, date(2026, 1, 1), date(2026, 6, 30))
    self.assertEqual([(one.first.isoformat(), one.last.isoformat()) for one in periods],
                     [("2025-12-31", "2026-01-30"), ("2026-01-31", "2026-02-27"),
                      ("2026-02-28", "2026-03-30"), ("2026-03-31", "2026-04-29"),
                      ("2026-04-30", "2026-05-30"), ("2026-05-31", "2026-06-29"),
                      ("2026-06-30", "2026-07-30")])       # the 31st returns when the month has it
    self.assertEqual((periods[0].fee, periods[0].currency), (Decimal("20.00"), "EUR"))

def test_yearly_periods_and_a_short_february(self):
    source = _source(name="Yearly A", fee="100.00", billing_period="year",
                     renewal_day=date(2028, 2, 29))
    periods = cost.billing_periods(source, date(2029, 1, 1), date(2032, 12, 31))
    self.assertEqual([(one.first.isoformat(), one.last.isoformat()) for one in periods],
                     [("2028-02-29", "2029-02-27"), ("2029-02-28", "2030-02-27"),
                      ("2030-02-28", "2031-02-27"), ("2031-02-28", "2032-02-28"),
                      # 29 February returns in 2032, as the page rules
                      ("2032-02-29", "2033-02-27")])

def test_the_period_that_holds_from_can_start_before_it(self):
    # from 2026-11-15, renewal day 2026-11-20, report from 2026-11-10 to 2026-12-05:
    # [2026-10-20, 2026-11-19], [2026-11-20, 2026-12-19]; the last is open on 2026-12-05 and closed
    # on 2026-12-20
def test_without_a_renewal_day_the_periods_start_from_from(self):
    # from 2026-11-15, report from 2026-11-10 to 2027-01-02: [2026-11-15, 2026-12-14], [2026-12-15,
    # 2027-01-14]
def test_no_period_lies_before_the_one_that_holds_from(self):
    # from 2026-11-15, renewal day 2026-11-20, report from 2026-09-01 to 2026-12-05: two
    # periods of the report lie before the one that holds `from`; the periods are
    # [2026-10-20, 2026-11-19], [2026-11-20, 2026-12-19]
def test_no_period_lies_after_the_one_that_holds_to(self):
    # from 2026-11-15, to 2026-12-05, renewal day 2026-11-20, report from 2026-11-10 to
    # 2027-01-05: [2026-10-20, 2026-11-19], [2026-11-20, 2026-12-19]; the period
    # [2026-12-20, 2027-01-19] meets the report and would be open: it is left out
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Walk the periods from the anchor** (`metrics.md` › Cost; the research note). The anchor is the renewal
  day, or `from` without one. With `month`, the start number `k` is the day of the anchor, or the last day of the month
  when that month lacks it, in the month that comes `k` months after the month of the anchor; with `year`, the same in
  the year that comes `k` years after the year of the anchor. So the start returns to the day of the anchor in each
  month or year that has it. A billing period runs from its start to the day before the next start. `billing_periods`
  walks back from the anchor to the period that holds `first` and forward to the period that holds `last`, and keeps
  the periods that lie from the one that holds the `from` of the cost source to the one that holds its `to` (when it
  has one), whole (`metrics.md` › Cost): the first and the last billing period of a cost source are those two. A period
  before `from` or after `to` has no day inside the interval of the cost source: it pays no usage, so it gives no
  figure and no `billing_period_open`. The interval bounds the usage that the source pays (T2.12), and the whole fee of
  the period that holds `from` divides over the usage from `from` on, that of the period that holds `to` over the usage
  up to `to`. A cost source of another type gives no period.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.14: `selection`, `index` — the outputs of every billing period that meets the period

**Spec:** `architecture.md` › Data flow (the sentence on the usage of every billing period), › Local index;
`metrics.md` › Cost (the division runs over the whole billing period); `event-schema.md` › Keys and invariants (the
copies of an event, the purges).
**Covers:** behaviours A2c-14; debt —; criteria C1, C3; depends on T2.13, D11 (the light read), D9 (no index format
change), T0.16; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`, `tests/test_index.py`,
  `tests/test_selection.py`

**Interfaces:**
- Produces: `COST_FIELDS: tuple[str, ...]` in `index.py` (`schema_version`, `source`, `native_id`, `session_id`,
  `event_uid`, `timestamp`, `writer_version`, `tool`, `model`, `tokens`, `token_parts`, `requests`, `price_factors`);
  `LocalIndex.agent_outputs_between(start: datetime, end: datetime, *, purges: PurgeSet) -> list[Event]`: the winning
  copies of the events of kind `agent_output` whose `timestamp` is in the window, among the rows in state `event`
  (T0.16: a left-out row is never an output of this read), each reduced to `COST_FIELDS`, in the
  order of their timestamps; `class BillingUsage(NamedTuple)`: `outputs: list[Event]`, `declared_usage: list[Event]`,
  `newer: bool`; `select_billing_usage(index: LocalIndex, store_folder: Path, days: LocalDays, periods:
  Sequence[tuple[date, date]], report: Selection) -> BillingUsage`.
- Uses: `_period`, `_day_names`, `Selection` (`selection.py`); `LocalDays.day_parts` (`days`); `intervals_between` with
  its `kinds` (T1.6), `ledger_events_between`, `purge_events`, `_winning_events`, `_result_order`, `newer_between` with
  its `days` and its `kinds` (T0.16) (`index.py`); the periods as `(first, last)` local days that `cli` takes from
  `cost.billing_periods` (T2.13), because `selection` imports no `cost`.

- [ ] **Step 1: Write the failing tests**:

```python
def test_agent_outputs_between_reads_the_cost_fields_only(self):      # tests/test_index.py
    # an agent output at 10:00 that holds cwd, repo_hint, and branch; one at 12:00; a tool call at
    # 11:00;
    # a second copy of the first output in another segment, and a purge of the second
    given = index.agent_outputs_between(utc("2026-11-30T10:00"), utc("2026-11-30T12:00"),
                                        purges=PurgeSet())
    # the end is not in the window
    self.assertEqual([one["event_uid"] for one in given], ["output-uid-1"])
    self.assertLessEqual(set(given[0]), set(index.COST_FIELDS))
    self.assertTrue({"cwd", "repo_hint", "branch"}.isdisjoint(given[0]))

# tests/test_selection.py; the report is 30 November
def test_billing_usage_covers_the_periods_outside_the_report(self):
    # a billing period from 25 November to 24 December: an output on 28 November and one on 1
    # December are read; one
    # on 30 November is not (the selection of the report holds it); a declared usage on 2 December
    # with an interval
    # and one without are read; a retracted one is not; a period before the earliest time-zone
    # entry stops with
    # NoLocalDay, as the report does
    given = select_billing_usage(own, store_folder, support.rome_days(),
                                 [(date(2026, 11, 25), date(2026, 12, 24))],
                                 _select(store_folder, own))
    self.assertEqual([one["event_uid"] for one in given.outputs], ["output-uid-1", "output-uid-2"])
    self.assertEqual([one["event_uid"] for one in given.declared_usage],
                     ["usage-uid-1", "usage-uid-2"])

def test_an_output_of_a_session_that_crosses_the_first_day_of_the_report_is_left_out(self):
    # the report is 30 November; a session from 22:00 of 29 November to 01:00 of 30 November
    # (UTC) is whole in the selection of the report, margin included: its output at 22:30 of
    # 29 November lies in the billing period and outside the days of the report, and is not
    # read a second time
    ...

def test_a_newer_line_of_a_billing_period_outside_the_report_warns(self):
    # the report is 30 November; an agent output of 25 November with a newer schema version and
    # a value that this version does not know (a left-out row) lies in the billing period and
    # outside the days of the report -> newer True; the selection of the report alone holds newer
    # False
    ...
    # a left-out row is no output: the read keeps the rows in state `event` only
    self.assertEqual(given.outputs, [])

def test_a_newer_tool_call_in_the_window_of_the_billing_period_gives_no_warning(self):
    # the report is 30 November; a tool call of 25 November with a newer schema version lies in
    # the billing period and outside the days of the report -> newer False: the read asks
    # `newer_between` with the two kinds that it returns only
    with support.TemporaryFolder() as store_folder:
        _write(store_folder, [
            _event("2026-11-30T10:00:00.000Z", "uid-inside"),
            # the newer line is of a session that the report does not read
            _event("2026-11-25T10:00:00.000Z", "uid-newer", session_id=OTHER_SESSION,
                   schema_version=events.SCHEMA_VERSION + 1)])
        report = _select(store_folder)
        own = LocalIndex(store_folder / "index.sqlite")
        try:
            given = select_billing_usage(own, store_folder, support.rome_days(),
                                         [(date(2026, 11, 25), date(2026, 12, 24))], report)
            # asked with any kind, the window of the billing period holds that line: its
            # `timestamp` alone puts it there, with no day name
            self.assertTrue(own.newer_between(support.utc("2026-11-24T23:00"),
                                              support.utc("2026-12-24T23:00"), ()))
        finally:
            own.close()
        self.assertFalse(report.newer)
        self.assertEqual(given.outputs, [])
        self.assertFalse(given.newer)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Read the usage of the billing periods** (`architecture.md` › Data flow; D11). `agent_outputs_between` is
  one query by kind in a window of instants, on the rows in state `event` only (T0.16) — the indexes of T0.13 and
  the index on `kind` serve it — on the winning copies that the purges leave; each event keeps `COST_FIELDS` only:
  the division needs the model, the token usage, the request counts, the price factors, the agent tool, the instant,
  and the event key, and nothing of a session.
  `select_billing_usage` takes the pairs of local days that `cli` gives it: for each pair, `_period` gives its bounds in
  UTC (so every day has to have parts); the agent outputs come from `agent_outputs_between`; the declared usage comes by
  the two rules of T2.6 (`intervals_between` with the kind `declared_usage`, and, for the ones without an interval,
  `ledger_events_between([part for day in each day of the pair for part in days.day_parts(day)])`, the parts of its
  local days and not the one span of `_period`: a journey to the west gives a day a second part, and the span over the
  gap would hold an instant of the day before); the keys that the retractions cancel leave, as in `select`. What the
  selection of the report holds is left out by event key, and not by the instant: the selection holds whole sessions,
  with the events of the margin around the period, so an output of a session that crosses the first day of the report
  lies in the billing period and in the selection; read again, it would take two shares (criterion 3). The report
  attributes what it holds. A period before the earliest entry of the time-zone history stops with `NoLocalDay`; a key
  that two ranges hold is read once. `newer` is true when `newer_between` is true for the bounds of one of the pairs and
  the day names of that pair, `_day_names(first, last)` (T0.16: a day of the person is not a range of UTC instants),
  asked with the two kinds that the read returns, `agent_output` and `declared_usage`: a newer line of another kind in
  the window, such as a `tool_call`, gives no warning, as the report warns for the events that it reads
  (`event-schema.md` › Encoding). The usage of a billing period outside the days of the report is read here, and a newer
  line there gives `newer_schema_version`, which `cli` adds once to the warnings of the report.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.15: `cost` — the division of the fee of a billing period

**Spec:** `metrics.md` › Cost (the paragraphs "Each billing period divides alone" and "Those allocated costs are upper
bounds"; the paragraph on a billing period that has not ended); `metrics.md` › Declared values (the largest-remainder
method); `docs/research/cost-precision-2026-11.md`; ADR 0013.
**Covers:** behaviours A2a-33, A2c-17 (the division; the flags `provisional` and `upper_bound` of each allocated cost);
debt —; criteria C3, C5; depends on T2.14; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cost/billing.py`, `src/ai_effort_ledger/cost/__init__.py` (it re-exports the public
  names), `tests/test_cost.py`

**Interfaces:**
- Produces (`cost/billing.py`, in `__all__`): `usage_order(usage: Usage) -> tuple` (`(usage.instant, usage.order)`:
  the instant, then the order of its event — source, session, event identifier, an absent part before every text, as
  `event-schema.md` › Keys and invariants rules); `allocate_fee(period: BillingPeriod, paid: Sequence[PaidUsage],
  today: date) -> list[ActualCost]`: for each value of `paid` that the source of the period pays on a day of the period,
  its allocated cost in units of 0.000001.
- Uses: `largest_remainder(total, shares, order, unit=1)` (`declared.py`); `BillingPeriod`, `billing_period_open`
  (T2.13); `Usage` with its `order`, `PaidUsage`, `ActualCost` (T2.12); `millionths` (T2.7); in the tests
  `declared_usage_parts` (T2.7), `usage_of_parts` (T2.12), `PartCost` (T2.9), `_usage` (`tests/test_cost.py`, T2.9),
  and `support.rome_days` (T2.7).

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; `_paid([...])` builds outputs paid by one subscription,
  each with its instant, its list-price cost in EUR, and an `order` of its own, `events.event_order` of an invented
  output event; `_period(...)` builds the `BillingPeriod` of that subscription, which is its `source`):

```python
def test_the_fee_divides_in_proportion_to_list_price_cost(self):
    paid = _paid([("2026-11-20T10:00", "2.00"), ("2026-11-20T11:00", "3.00"),
                  ("2026-11-21T09:00", "5.00")])
    period = _period(first=date(2026, 11, 15), last=date(2026, 12, 14), fee="20.00")
    given = cost.allocate_fee(period, paid, today=date(2026, 12, 20))
    self.assertEqual([one.cost for one in given],
                     [Decimal("4.00"), Decimal("6.00"), Decimal("10.00")])
    self.assertEqual({one.currency for one in given}, {"EUR"})       # the currency of the fee
    self.assertEqual([one.upper_bound for one in given], [True] * 3)
    self.assertEqual([one.provisional for one in given], [False] * 3)

def test_units_go_by_largest_remainder_and_the_earlier_instant_first(self):
    # fee "1.00" over three outputs of list-price cost "1.00": 333334, 333333, 333333 units, in the
    # order of the instants; two outputs at the first instant, given in the reverse of their
    # `order` (the event identifier "output-uid-2" before "output-uid-1"): the `order` decides,
    # and the unit left goes to "output-uid-1", not to the first in the input
def test_a_price_with_many_decimals_keeps_the_proportion_exact(self):
    # fee "0.000001" over two outputs of list-price cost "0.0000015": "0.000001" and "0.000000"
# criterion 3: ten outputs, fee "0.03"
def test_the_allocated_costs_add_up_to_the_fee(self):
    # an output on a day outside the period is not allocated, even when the same source pays it
# its tie instant is `Usage.instant`
def test_a_part_of_declared_usage_counts_from_the_start_of_its_part(self):
# a part without an interval ties at its `timestamp`, not at the start of its day
def test_a_part_of_declared_usage_without_an_interval_ties_at_its_timestamp(self):
    # fee "1.00" is 1000000 units, over an output at 08:00, a part of declared usage without an
    # interval whose `timestamp` is 09:00, and an output at 10:00, of list-price cost "1.00" each:
    # 333333 units to each and the unit left to the earliest instant. The part comes from
    # `declared_usage_parts` and its `Usage` from `usage_of_parts`, which reads `part.instant`:
    # tied at the start of its part (00:00), the part comes first and takes the unit left
    period = _period(first=date(2026, 11, 15), last=date(2026, 12, 14), fee="1.00")
    parts = declared.declared_usage_parts(
        [_usage("2026-11-20T09:00:00.000Z", "usage-uid-1", model="model-a")], support.rome_days())
    [part] = cost.usage_of_parts(parts, [cost.PartCost(parts[0], Decimal("1.00"), "EUR")])
    self.assertEqual(part.instant, support.utc("2026-11-20T09:00"))  # its `timestamp`, not 00:00
    paid = [*_paid([("2026-11-20T08:00", "1.00")]), cost.PaidUsage(part, period.source, False),
            *_paid([("2026-11-20T10:00", "1.00")])]
    given = cost.allocate_fee(period, paid, today=date(2026, 12, 20))
    self.assertEqual([one.cost for one in given],
                     [Decimal("0.333334"), Decimal("0.333333"), Decimal("0.333333")])
    self.assertEqual([one.usage.kind for one in given],
                     ["agent_output", "declared_usage", "agent_output"])
# today inside the period: provisional True
def test_an_open_period_gives_provisional_costs(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Divide the fee** (`metrics.md` › Cost). The fee becomes units of 0.000001 (`millionths`). The share of
  each value of `paid` whose source is the source of the period and whose day is in the period is its list-price cost;
  the shares are scaled by one power of ten, the smallest that makes them whole, so that the proportion is exact
  whatever the number of decimals of the prices (D16). `largest_remainder` divides the units over the shares with
  `usage_order` as the order of the ties; each result is an `ActualCost` whose cost is the units in units of 0.000001,
  the currency is that of the fee, `upper_bound` is true, and `provisional` is `billing_period_open(period, today)`.
  Usage of unknown list-price cost gets no share in this task; T2.16 rules it. Each billing period divides alone.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.16: `cost`, `language` — unknown allocations, a mixed currency, and a fee without usage

**Spec:** `metrics.md` › Cost (the paragraph "The allocated cost of usage without a price is unknown", from its sentence
"A billing period with no usage ... gives its whole fee to the unattributed bucket" on); `metrics.md` › Declared values
(the largest-remainder method, ties to the earlier day); `command-line.md` › JSON documents
(`billing_period_mixed_currency`), › Exit codes (the warning keeps the exit code 0).
**Covers:** behaviours A2a-34, A2a-35, A2b-41; debt —; criteria C3, C5, C6; depends on T2.15; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cost/billing.py`, `src/ai_effort_ledger/cost/__init__.py` (it re-exports the public
  names), `src/ai_effort_ledger/language.py`, `tests/test_cost.py`, `tests/test_language.py`

**Interfaces:**
- Produces (`cost/billing.py`, in `__all__`): `class UnattributedFee(NamedTuple)`: `day: date`, `cost: Decimal`
  (in units of 0.000001), `currency: str`,
  `cost_source: str` (the name of the source of the period), `provisional: bool`;
  `unattributed_fee(period: BillingPeriod, local: LocalDays, today: date) -> list[UnattributedFee]` (the cost source
  is `period.source`);
  `class PeriodAllocation(NamedTuple)`: `period: BillingPeriod` (it carries its cost source), `costs: list[ActualCost]`,
  `unattributed: list[UnattributedFee]`, `notices: list[dict]`;
  `allocate_period(period: BillingPeriod, paid: Sequence[PaidUsage], local: LocalDays, today: date) -> PeriodAllocation`
  — the rule of a billing period, whole; the code `billing_period_mixed_currency` (`cost_source`, `first`, `last`,
  `currencies`).
- Uses: `allocate_fee` (T2.15), `BillingPeriod`, `billing_period_open` (T2.13), `PaidUsage`, `ActualCost` (T2.12),
  `largest_remainder`, `millionths`; `LocalDays.day_parts` (`days`), which gives the length of each local day.

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`, with the helpers of T2.15; the local days are those of
  `support.rome_days()`; a fee without usage needs only the period, which holds its source):

```python
def test_usage_without_a_price_has_an_unknown_allocated_cost(self):
    # fee "10.00" over two outputs of known list-price cost "1.00" and one of unknown cost: 5.00,
    # 5.00, None
def test_no_usage_of_known_cost_leaves_every_allocation_unknown(self):
    # two outputs of unknown cost: both None; nothing goes to the unattributed bucket; no notice
def test_a_known_total_of_zero_with_unpriced_usage_gives_zero_and_unknown(self):
    # outputs of known cost 0 and one of unknown cost: 0 for each known, None for the other; no
    # unattributed fee
def test_more_than_one_currency_in_a_period_is_a_mixed_currency(self):
    # known list-price costs in EUR and in USD inside one period: every allocated cost None; the
    # unattributed bucket
    # gets nothing; one `billing_period_mixed_currency` with cost_source "Subscription A", first
    # "2026-11-15",
    # last "2026-12-14", currencies ["EUR", "USD"]
def test_a_known_cost_of_zero_with_no_currency_is_no_currency(self):
    # an output of known list-price cost "2.00" in EUR and a part with a model and no token
    # usage, of known cost 0 and no currency, inside one period: one currency, so the fee
    # "10.00" goes 10.00 to the output and 0 to the part; no notice
    period = _period(first=date(2026, 11, 15), last=date(2026, 12, 14), fee="10.00")
    key = events.EventKey("ledger", event_uid="usage-uid-1")
    part = cost.Usage("declared_usage", key, events.event_order(key.to_json()),
                      date(2026, 11, 20), support.utc("2026-11-20T10:00"), ("project-a", None),
                      "model-a", "claude-code", Decimal("0"), None)
    paid = [*_paid([("2026-11-20T10:00", "2.00")]), cost.PaidUsage(part, period.source, False)]
    given = cost.allocate_period(period, paid, support.rome_days(), today=date(2026, 12, 20))
    self.assertEqual([one.cost for one in given.costs], [Decimal("10.00"), Decimal("0.00")])
    self.assertEqual((given.unattributed, given.notices), ([], []))
def test_a_period_without_usage_gives_its_fee_to_the_unattributed_bucket_by_day(self):
    # no `to`, no renewal day
    source = _source(name="Subscription A", fee="20.000000", first=date(2026, 12, 15))
    period = cost.billing_periods(source, date(2026, 12, 15), date(2027, 1, 14))[0]
    given = cost.allocate_period(period, [], support.rome_days(), today=date(2027, 1, 20))
    december = [one for one in given.unattributed if one.day.month == 12]
    january = [one for one in given.unattributed if one.day.month == 1]
    self.assertEqual((len(december), len(january)), (17, 14))
    self.assertEqual((sum(one.cost for one in december), sum(one.cost for one in january)),
                     (Decimal("10.967746"), Decimal("9.032254")))       # as the page computes it
    self.assertEqual([one.cost for one in december[:2]],
                     [Decimal("0.645162"), Decimal("0.645162")])
    # criterion 3
    self.assertEqual(sum(one.cost for one in given.unattributed), Decimal("20.000000"))
def test_the_fee_without_usage_divides_by_the_length_of_each_local_day(self):
    # from 2026-10-15, no `to`, no renewal day: the period runs from 2026-10-15 to 2026-11-14,
    # 31 days; in Rome 25 October 2026 has 25 hours and the other thirty have 24: 745 hours
    source = _source(name="Subscription A", fee="20.000000", first=date(2026, 10, 15))
    period = cost.billing_periods(source, date(2026, 10, 15), date(2026, 11, 14))[0]
    given = cost.allocate_period(period, [], support.rome_days(), today=date(2026, 11, 20))
    # the share of a day is 20000000 * its hours / 745: 671140.94 units for 25 October and
    # 644295.30 for each other day; the ten units left go to 25 October and to the first nine
    # days; an equal share for each day would give 25 October 645161 units
    by_day = {one.day: one.cost for one in given.unattributed}
    self.assertEqual(by_day[date(2026, 10, 25)], Decimal("0.671141"))
    self.assertEqual([by_day[date(2026, 10, 15)], by_day[date(2026, 10, 23)],
                      by_day[date(2026, 10, 24)], by_day[date(2026, 10, 26)]],
                     [Decimal("0.644296"), Decimal("0.644296"), Decimal("0.644295"),
                      Decimal("0.644295")])
    # criterion 3
    self.assertEqual(sum(one.cost for one in given.unattributed), Decimal("20.000000"))
def test_the_days_of_the_fee_are_those_inside_the_interval_of_the_source(self):
    # the same period with to = 2026-12-31: the whole fee over the seventeen days of December
# as a period without usage
def test_only_usage_of_known_cost_zero_gives_the_fee_to_the_unattributed_bucket(self):
def test_an_open_period_makes_the_unattributed_fee_provisional(self):
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Rule the five cases of a billing period** (`metrics.md` › Cost). `allocate_period` looks at
  the usage that `period.source` pays on the days of the period: (1) known list-price costs in more than one currency:
  every allocated cost is unknown, nothing goes to the unattributed bucket, and the notice
  `billing_period_mixed_currency` names the cost source, the first and the last day of the period, and the currencies;
  a part or a usage of known cost 0 with no currency, such as a part with a model and no token usage (T2.9), stays out
  of the set of currencies; (2) a known total above 0, in one currency: `allocate_fee`, and the usage of unknown
  list-price cost gets an unknown cost (`model_without_price` already names it); (3) no usage of known list-price cost,
  but usage: every allocated cost is unknown and nothing goes to the unattributed bucket; (4) a known total of 0 with
  usage without a price: 0 for each known part, unknown for the others, and no unattributed fee; (5) no usage, or only
  usage of known list-price cost 0: `unattributed_fee` gives the whole fee to the unattributed bucket, over the local
  days of the period that are inside the interval of the cost source, each day in proportion to its length — the sum
  of the durations of the parts that `day_parts` gives it, as declared usage divides in proportion to the part of the
  interval in each day (`metrics.md` › Cost, › Declared values) — in units of 0.000001 with `largest_remainder`, ties
  to the earlier day. Each fee of a day is `provisional` when the period is open. The code joins `language` with its
  two texts; it is no code of `INCOMPLETE_CODES`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`
  (`tests/test_language.py::test_codes_are_the_table_of_the_spec` takes the code).
- [ ] **Step 5: Checkpoint.**

### Task T2.17: `reports`, `cli`, `cost`, `language` — the actual cost in `report period`

**Spec:** `metrics.md` › Cost (the last paragraph: a figure of cost; the paragraph on a billing period that has not
ended); `command-line.md` › Reports (the table of actual cost and its fixed note; the columns of the quantities with
declared values), › JSON documents (`report period`: `actual_cost`, `actual_cost_totals`; `frozen show`;
`billing_period_open`), › Frozen reports, › Output; `docs/research/cost-bound-flag-2026-11.md`.
**Covers:** behaviours A2a-36, A2a-37, A2b-21, A2b-40; debt Q-47; criteria C1 (the run of the benchmark by hand),
C2, C3, C6; depends on T2.16, T2.11, T1.18, T1.15, T1.14 (the probe of the benchmark); marks —.

**Files:**
- Modify: `src/ai_effort_ledger/cost/figures.py`, `src/ai_effort_ledger/cost/__init__.py`,
  `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/cli/figures.py` (`figures_of_period`, where the
  pipeline of `report period` runs), `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`,
  `tests/test_cost.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`,
  `tests/test_cli.py`, `tests/support.py` (the builder of the fixture store `actual_cost`), `tests/benchmark.py`,
  `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`, `tests/fixtures/text/period-declared-en.txt`
  (every `report period` gains `actual_cost` and `actual_cost_totals`), and the expected files of `report period` and
  of `frozen show` of a period, written again:
  `tests/fixtures/expected/en/report-period_frozen_period.txt`,
  `tests/fixtures/expected/en/report-period_frozen_period.json`,
  `tests/fixtures/expected/it/report-period_frozen_period.txt`,
  `tests/fixtures/expected/it/report-period_frozen_period.json`,
  `tests/fixtures/expected/en/report-period_manual_entries.txt`,
  `tests/fixtures/expected/en/report-period_manual_entries.json`,
  `tests/fixtures/expected/it/report-period_manual_entries.txt`,
  `tests/fixtures/expected/it/report-period_manual_entries.json`,
  `tests/fixtures/expected/en/report-period_frozen_period_report.txt`,
  `tests/fixtures/expected/en/report-period_frozen_period_report.json`,
  `tests/fixtures/expected/it/report-period_frozen_period_report.txt`,
  `tests/fixtures/expected/it/report-period_frozen_period_report.json`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`,
  `tests/fixtures/expected/it/frozen-show_frozen_period_report.json`
- Create: the expected files `tests/fixtures/expected/{en,it}/report-period_actual_cost.{txt,json}`

**Interfaces:**
- Produces (`cost/figures.py`, in `__all__`): `ActualFigure(NamedTuple)`: `cost_source: str | None` (its name; `None`
  for the cost that declared usage declares), `currency: str | None` (`None` for an `imported` source and for a metered
  output with no price), `cost: Decimal | None`, `provisional: bool`, `upper_bound: bool`;
  `actual_cost_figures(allocations: Sequence[PeriodAllocation], paid: Sequence[ActualCost], parts:
  Sequence[DeclaredPart], first: date, last: date, key_of: Callable[[Usage | DeclaredPart], K] = <the bucket>,
  unattributed: K = (None, None)) -> dict[K, list[ActualFigure]]`, generic in `K`, so that `cost` names no `Group`
  (`report period --by-label` passes the group): for each key one row for each cost source and currency that its usage
  inside the period names, in the order of the cost source and then of the currency as text, a row with no cost source
  last, and within one cost source a row with no currency last; the unattributed fee goes to `unattributed`;
  `actual_cost_totals(figures: Iterable[ActualFigure]) -> dict[str, Decimal | None]` (a row with no currency is left
  out, as `totals_by_currency` does); `open_periods(allocations: Sequence[PeriodAllocation]) -> list[dict]` (one
  `billing_period_open` with `cost_source`, `first`, and `last` for each period of the report that is open; the cost
  source is that of `period.source` of the allocation, by its name); the code `billing_period_open` and the note
  `allocated_cost_upper_bound` in `language`. `PeriodFigures` (`cli/figures.py`, T1.13, T1.14) gains
  `actual_cost: dict[Bucket, list[ActualFigure]]`, `actual_cost_totals: dict[str, Decimal | None]`, and
  `cost_errors: list[dict]` (the configuration errors of the cost), its last fields (D13); `period_document` gains,
  as its last two parameters, `actual_cost` and `actual_cost_totals`, each row a tuple of the fields of
  `ActualFigure`, as T1.14 hands it the rows of the list price, because `reports` imports no name of `cost`; each
  cost leaf, `cost` of a row of `actual_cost` and each value of `actual_cost_totals`, is written through `cost_text`
  (T1.14), the one writer of a cost in a JSON document. The rows of `list_price` that T1.14 hands to
  `period_document` gain a fourth member, the declared list-price cost: `tuple[str, str | None, Decimal | None,
  Decimal | None]` (model, currency, measured, declared), and `declared` is written through `cost_text` too.
- Uses: `PeriodAllocation`, `ActualCost`, `Usage` (T2.12, T2.16), `DeclaredPart` (T2.7), `sum_of_costs`,
  `totals_by_currency` (T1.10); `period_document` (T1.13), `cost_text` (T1.14), and the way T1.14 hands it the
  figures by bucket (cross-part names); `format_cost` (T1.15); `_table`, `_sections`, `_value_cell`,
  `_difference_rows` (`reports/text.py`, T1.18); the locators of `differences`, `_period_figures`, `_ALWAYS_WRITTEN`,
  `_DOCUMENT_KINDS` (`reports/frozen.py`, T1.17, T1.18); `work_days`, `entry_work_days`, `active_buckets` (T1.7,
  T2.8), `select_history` (T1.6), and the calendar of the work-item rows (T1.13); in the
  pipeline of `cli`: `select_billing_usage`, `BillingUsage` (T2.14), `declared_usage_parts` (T2.7),
  `declared_part_costs` (T2.9), `usage_of_parts`, `match_cost_sources`, `actual_costs` (T2.12), `billing_periods`
  (T2.13), `allocate_period` (T2.16), `list_price_costs`, `PriceTable` (T1.9), `ProviderTable` (T1.8),
  `Attribution.outputs_in` (T1.5), `LocalDays.local_day`, and `Context.now`; in the tests `build_world`, `set_up`,
  `build_context`, `run_action`, and `PERSON_FILE` of `tests/test_cli.py`.

- [ ] **Step 1: Write the failing tests** (`tests/test_cost.py`; a subscription in EUR with one billing period, a
  metered source in USD, declared usage that declares a cost in EUR; two outputs of project-a and one of the
  unattributed bucket inside the period, and one outside it):

```python
def test_actual_cost_figures_by_bucket_cost_source_and_currency(self):
    figures = cost.actual_cost_figures(allocations, metered, parts, first, last)
    self.assertEqual([(row.cost_source, row.currency, row.cost, row.upper_bound, row.provisional)
                      for row in figures[("project-a", None)]],
                     # the cost of its outputs
                     [("Metered B", "USD", Decimal("2.00"), False, False),
                      # an allocated cost, an upper bound
                      ("Subscription A", "EUR", Decimal("6.00"), True, False),
                      # the declared cost, last
                      (None, "EUR", Decimal("1.50"), False, False)])
# criterion 2; an unknown part is left out of a sum
def test_the_buckets_add_up_to_the_person_for_each_row(self):
# Q-47: `actual_cost_totals` holds EUR and USD apart; a row with no currency is left out
def test_totals_never_cross_currencies(self):
def test_an_open_period_marks_its_figures_provisional_and_warns(self):
    # open_periods gives one billing_period_open with cost_source, first, and last; the rows of
    # that source are provisional
# an imported source: None; the fee of a mixed period
def test_an_unknown_cost_is_none_never_zero(self):
# upper_bound False
def test_the_unattributed_fee_of_a_period_without_usage_is_a_row_of_the_unattributed_bucket(self):
def test_actual_cost_figures_key_the_rows_by_the_key_that_the_caller_gives(self):
    # `key_of` gives each usage and part the key `(bucket, "x")` and `unattributed` is
    # `((None, None), None)`: the rows of the outputs of project-a are under
    # `(("project-a", None), "x")`, and the unattributed fee of a period without usage under
    # `((None, None), None)`; with the defaults, the same rows are under the buckets
```

In `tests/test_reports.py`: `period_document` writes on each holder `actual_cost` — the rows of its buckets added, each
with `cost_source`, `currency`, `cost` (decimal text through `cost_text`, or `null`), `provisional`, and `upper_bound` —
and `actual_cost_totals` on the document; a holder with no actual cost holds `[]`. A second report holds one whole
billing period of the subscription and no other cost:
`test_the_actual_cost_texts_of_a_whole_billing_period_add_up_to_its_fee` reads the `cost` texts of the rows of
`actual_cost` over the buckets as `Decimal`, and their sum is the fee of the period (criterion 3: a value that the
ledger divides adds up exactly, in JSON). A billing period without usage divides over its days, so two documents prove
it (criterion 3): the fee of 20.000000 of the period from 2026-12-15 to 2027-01-14, which the reports of December and of
January hold, adds up over the two documents — 17 days in December and 14 in January, 20000000 / 31 = 645161 units a day
and the 9 units left to the first days: 10.967746 and 9.032254, as the page computes it. The figures of `actual_cost`
reach `period_document` as T1.14 hands it the ones of the list price:

```python
# tests/test_reports.py
def test_the_actual_cost_texts_of_a_billing_period_without_usage_add_up_to_its_fee(self):
    # criterion 3, in JSON: a subscription in EUR from 2026-12-15 with the fee "20.000000" and
    # no usage; its billing period [2026-12-15, 2027-01-14] meets the report of December and the
    # report of January; the person of each document holds one row of `actual_cost`
    source = configuration.CostSource(
        name="Subscription A", type="subscription", provider="provider-a.example",
        first=date(2026, 12, 15), last=None, tool=None, fee="20.000000", currency="EUR",
        billing_period="month", renewal_day=None, line=1)
    period = cost.billing_periods(source, date(2026, 12, 1), date(2027, 1, 31))[0]
    allocation = cost.allocate_period(period, [], support.rome_days(), today=date(2027, 1, 20))

    def held(first: date, last: date) -> Decimal:      # the cost text of the row of the person
        figures = cost.actual_cost_figures([allocation], [], [], first, last)
        [row] = period_document(..., figures)["person"]["actual_cost"]
        return Decimal(row["cost"])

    self.assertEqual((held(date(2026, 12, 1), date(2026, 12, 31)),
                      held(date(2027, 1, 1), date(2027, 1, 31))),
                     (Decimal("10.967746"), Decimal("9.032254")))      # 17 days, then 14
    self.assertEqual(held(date(2026, 12, 1), date(2026, 12, 31))
                     + held(date(2027, 1, 1), date(2027, 1, 31)), Decimal("20.000000"))

def test_the_actual_cost_texts_of_a_whole_billing_period_add_up_to_its_fee(self):
    # criterion 3, in JSON: a subscription in EUR from 2026-12-15 with the fee "20.000000";
    # the report is its billing period [2026-12-15, 2027-01-14] whole, and holds no other cost.
    # Three outputs inside it, paid by it, of list price 2.00, 2.00, and 6.00: the first two of
    # project-a (4.000000 each), the third of the unattributed bucket (12.000000)
    source = configuration.CostSource(
        name="Subscription A", type="subscription", provider="provider-a.example",
        first=date(2026, 12, 15), last=None, tool=None, fee="20.000000", currency="EUR",
        billing_period="month", renewal_day=None, line=1)
    period = cost.billing_periods(source, date(2026, 12, 15), date(2027, 1, 14))[0]

    def output(number: int, day: str, price: str, bucket: tuple) -> cost.Usage:
        key = events.EventKey("example_tool", native_id=f"native-{number}")
        order = events.event_order({"source": "example_tool", "session_id": "session-1",
                                    "event_uid": f"output-uid-{number}"})
        return cost.Usage("agent_output", key, order, date.fromisoformat(day),
                          support.utc(day + "T10:00"), bucket, "model-a", "claude-code",
                          Decimal(price), "EUR")

    paid = [cost.PaidUsage(usage, period.source, False) for usage in (
        output(1, "2026-12-20", "2.00", ("project-a", None)),
        output(2, "2026-12-21", "2.00", ("project-a", None)),
        output(3, "2026-12-22", "6.00", (None, None)))]
    allocation = cost.allocate_period(period, paid, support.rome_days(), today=date(2027, 1, 20))
    figures = cost.actual_cost_figures([allocation], [], [], date(2026, 12, 15), date(2027, 1, 14))
    document = period_document(..., figures)
    # the rows of `actual_cost` over the buckets: those of the projects, the unattributed bucket
    # (`project` null) among them
    texts = [row["cost"] for holder in document["projects"] for row in holder["actual_cost"]]
    self.assertEqual(sorted(Decimal(text) for text in texts),
                     [Decimal("8.000000"), Decimal("12.000000")])
    self.assertEqual(sum(Decimal(text) for text in texts), Decimal("20.000000"))

def test_a_row_of_actual_cost_is_located_by_cost_source_and_currency(self):
    # two `report period` documents of one period: the row ("Subscription A", "EUR") of the
    # `actual_cost` of the person holds "6.00" in the first and "8.00" in the second, and the
    # row ("Imported C", null) holds the cost null in both; `differences` gives one row of
    # `actual_cost`, located by `cost_source` "Subscription A" and `currency` "EUR", and one
    # row of `actual_cost_totals` for "EUR", after the rows of `list_price_totals`; the text of
    # the differences shows the cost source in its column and the costs through `format_cost`:
    # "6.00" and "8.00" in English, "6,00" and "8,00" in Italian
```

In `tests/test_language.py`, `test_the_retention_advice_of_setup_in_both_languages` pins `NOTE_KEYS`: its set gains
`allocated_cost_upper_bound`. T1.17's test of the removed keys of a frozen `report period` runs over
`_ALWAYS_WRITTEN["report period"]`, so it takes `actual_cost_totals`.

In `tests/test_reports_output.py`: the report test `report-period_actual_cost` (en and it) on a fixture store that holds
the three sources: the table of actual cost, the totals for each currency on the row of the person, `unknown` where a
cost is unknown, and the note under the table; the JSON holds the warnings in the list that holds them and the exit code
is 0. The store `actual_cost` joins `FIXTURE_NAMES` (`tests/support.py`), as T1.17 adds its store: the guard of
`fixture_store` reads that tuple, and T5.1a reads the store by its name.

In `tests/test_cli.py`, the pipeline of `cli` on a store whose billing period crosses the report (the person lives in
`Etc/UTC` and the clock of the context is `NOW`, 2026-11-24T12:00Z; `from decimal import Decimal` joins the imports).
The fee 30.00 divides by list price, 10.00 and 20.00, over a usage outside the report and one inside it:

```python
_PRICE_ROWS = (b'\n[[model_provider]]\nmodel = "model-a"\nprovider = "provider-a.example"\n'
               b'from = 2026-11-01\n\n[[price]]\nprovider = "provider-a.example"\n'
               b'model = "model-a"\ncurrency = "EUR"\nfrom = 2026-11-01\n'
               b'tokens = { input = "10" }\n')
"""A provider row and a price row of model-a, as text: `config add` writes them from T3.1."""

def test_report_period_divides_a_billing_period_that_crosses_the_report(self) -> None:
    # Subscription A bills each month from 2026-11-01: its period [2026-11-01, 2026-11-30]
    # crosses the report of 20-24 November. Two declared usages of model-a without a cost:
    # 1,000,000 input tokens on 10 November (outside the report) and 2,000,000 on 20 November,
    # list prices 10.00 and 20.00 at "10" per million; the fee "30.00" gives them 10.00 and
    # 20.00. The report shows the 20.00 alone, an upper bound, provisional (today 24 November)
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        with open(world.store / PERSON_FILE, "ab") as person:
            person.write(_PRICE_ROWS)
        run_action(world, ["config", "add", "cost-source", "--name", "Subscription A",
                           "--type", "subscription", "--provider", "provider-a.example",
                           "--from", "2026-11-01", "--fee", "30.00", "--currency", "EUR",
                           "--billing-period", "month"], context)
        for day, tokens in (("2026-11-10", "input=1000000"), ("2026-11-20", "input=2000000")):
            run_action(world, ["declared", "add", "usage", "--project", "-", "--tool",
                               "claude-code", "--day", day, "--model", "model-a",
                               "--tokens", tokens], context)
        code, shown, error = run_action(world, ["report", "period", "--from", "2026-11-20",
                                                "--to", "2026-11-24", "--json"], context)
        self.assertEqual(code, 0, error)
        document = json.loads(shown)
        [row] = document["person"]["actual_cost"]
        self.assertEqual((row["cost_source"], row["currency"], Decimal(row["cost"]),
                          row["upper_bound"], row["provisional"]),
                         ("Subscription A", "EUR", Decimal("20.00"), True, True))
        self.assertEqual({currency: Decimal(cost)
                          for currency, cost in document["actual_cost_totals"].items()},
                         {"EUR": Decimal("20.00")})
        self.assertEqual([(one["code"], one["values"]) for one in document["warnings"]
                          if one["code"] == "billing_period_open"],
                         [("billing_period_open",
                           {"cost_source": "Subscription A", "first": "2026-11-01",
                            "last": "2026-11-30"})])
        self.assertEqual(document["configuration_errors"], [])

def test_declared_usage_of_a_model_shows_its_list_price_cost(self) -> None:
    # one declared usage of model-a, 2,000,000 input tokens on 20 November at "10" per
    # million: list price 20.00, in `declared` of the row of model-a and in the totals
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        with open(world.store / PERSON_FILE, "ab") as person:
            person.write(_PRICE_ROWS)
        run_action(world, ["declared", "add", "usage", "--project", "-", "--tool",
                           "claude-code", "--day", "2026-11-20", "--model", "model-a",
                           "--tokens", "input=2000000"], context)
        code, shown, error = run_action(world, ["report", "period", "--from", "2026-11-20",
                                                "--to", "2026-11-20", "--json"], context)
        self.assertEqual(code, 0, error)
        document = json.loads(shown)
        [row] = document["person"]["list_price_cost"]
        self.assertEqual((row["model"], row["currency"], Decimal(row["declared"])),
                         ("model-a", "EUR", Decimal("20.00")))
        # a model that only declared usage names: its row holds no measured cost
        self.assertEqual(row["measured"], "0")
        self.assertEqual(Decimal(document["list_price_totals"]["EUR"]), Decimal("20.00"))

def test_a_declared_usage_with_a_model_and_no_tokens_adds_no_list_price_row(self) -> None:
    # `declared add usage --duration 1h --model model-a` on 20 November beside the usage of
    # 2,000,000 input tokens: `list_price_cost` of the person holds the one row of model-a in
    # EUR, and no row whose `currency` is null
    ...

def test_report_period_routes_two_cost_sources_of_one_usage_to_configuration_errors(self) -> None:
    # two subscriptions of one provider both match the declared usage of model-a on 20
    # November (T2.12): `cost_source_conflict` is a configuration error, once for the pair;
    # `report period` routes it to `configuration_errors` (step 3) and exits with 3
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        with open(world.store / PERSON_FILE, "ab") as person:
            person.write(_PRICE_ROWS)
        for name in ("Subscription A", "Subscription B"):
            run_action(world, ["config", "add", "cost-source", "--name", name,
                               "--type", "subscription", "--provider", "provider-a.example",
                               "--from", "2026-11-01", "--fee", "30.00", "--currency", "EUR",
                               "--billing-period", "month"], context)
        run_action(world, ["declared", "add", "usage", "--project", "-", "--tool",
                           "claude-code", "--day", "2026-11-20", "--model", "model-a",
                           "--tokens", "input=2000000"], context)
        code, shown, error = run_action(world, ["report", "period", "--from", "2026-11-20",
                                                "--to", "2026-11-20", "--json"], context)
        self.assertEqual(code, 3, error)
        document = json.loads(shown)
        self.assertEqual([(one["code"], one["values"])
                          for one in document["configuration_errors"]],
                         [("cost_source_conflict", {"first": "Subscription A",
                                                    "second": "Subscription B",
                                                    "model": "model-a"})])
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Show the actual cost** (`metrics.md` › Cost; `command-line.md` › Reports, › JSON documents). For each
  bucket, the usage inside the period gives its rows: the `ActualCost` values of the metered and the imported sources
  (`paid`) and of the allocations, by cost source and currency; the declared costs of the `DeclaredPart` values on the
  days of the period give the row with no cost source; the unattributed fee gives its rows to `unattributed`
  (`(None, None)` by default), and `key_of` (the bucket by default) gives the key of each usage and part. A row is
  the sum of its known costs (`sum_of_costs`): `None` when it holds an unknown one and no known one above 0;
  `upper_bound` is true when the row holds an allocated cost; `provisional` is true when an open billing period holds a
  part of it. `period_document` adds the rows of the buckets that a holder covers, as it does for the list-price cost,
  and writes `actual_cost_totals`. The table of actual cost takes the layout of the table of list-price cost (T1.15):
  the cost source and the currency name the rows of one kind, the row of the person shows a total for each currency,
  `unknown` stands for an unknown cost, and the note `allocated_cost_upper_bound` stands under the table — a note, never
  a warning. `cli` adds the values of `open_periods` to the warnings; the exit code stays 0. Each cost leaf of the JSON
  document goes through `cost_text` (T1.14). The calls of `period_document` that T1.14 wrote, in `cli` and in the
  tests, take the fourth member of a row of `list_price`.

  A work item that holds a row of `actual_cost` is a work-item row of `period_document`: `select_history` and the
  calendar cover it as they cover every such row (T1.13).

  `frozen.py`: `actual_cost_totals` joins `_ALWAYS_WRITTEN["report period"]` and the walk of `_period_figures` after
  `list_price_totals` (figure and values alone); a row of `actual_cost` is located by `cost_source` and `currency`;
  `_DOCUMENT_KINDS` gains the kinds of the keys that a consumer reads: a row of `actual_cost` holds `cost_source` and
  `currency` as texts or null, `cost` a decimal text or null, `provisional` and `upper_bound` booleans, and
  `actual_cost_totals` is an object from a text to a decimal text or null. `_RECORD_KEYS` and the checks of a shipped
  record stay as they are. `text.py`: `cost_source` joins the columns of the table of the differences, with its label
  in both languages; a leaf `cost` of `actual_cost` and a value of `actual_cost_totals` join the routing of
  `_value_cell` (T1.18) and show through `format_cost` (T1.15) in the language of the output, as the leaves of the
  list-price cost do; `cost_source` and `currency` stay text.

  The pipeline of the actual cost in `cli` (`architecture.md` › Data flow: `cost` for `report period` only).
  `figures_of_period` runs it after the list-price cost of T1.14, on the selection of the report, its attribution, the
  local days `local`, and the days `first` to `last`, in this order:
  1. `select_billing_usage(index, store_folder, local, windows, selection)` (T2.14): the agent outputs and the declared
     usage of every billing period that meets the days of the report, without what the selection holds. The windows
     are the `(first, last)` of the billing periods of step 5, which `cli` computes before this step because the read
     needs them: `billing_periods(source, first, last)` once for each cost source of type `subscription`.
  2. `usage_of_parts(parts, part_costs)`: the parts are those of the declared usage of the selection (T2.8) and of the
     billing read (`declared_usage_parts`), priced once by `declared_part_costs` (T2.9); they give the `Usage` values
     of declared usage. The `Usage` values of the agent outputs come from the outputs that the selection holds, each
     with the bucket that attribution gives it (`Attribution.outputs_in` over the span from the first instant of the
     selection to one millisecond after its last: a span holds its start and not its end, as `metrics/human.py`
     reads it), and from the outputs of the billing read, priced by `list_price_costs` (T1.9) as the
     outputs of the report are. The `order` of each is `events.event_order` of its output event: an event of the
     selection holds its session and its event identifier, and an event of the billing read keeps them in
     `COST_FIELDS`.
  3. `match_cost_sources(usage, person.cost_sources, providers, first, last)`: two cost sources of one name stop the
     command with `DatedFactConflict`, exit code 1, before a line is written, as the price rows do (T1.14).
  4. `actual_costs(paid)`: the `ActualCost` values of the metered and the imported sources; those of a subscription
     are left to step 6.
  5. `billing_periods`: the periods of step 1, each with its source (`BillingPeriod.source`).
  6. `allocate_period(period, paid, local, today)` for each period, with the `PaidUsage` values that its source pays.
  7. `open_periods(allocations)`.

  Then `actual_cost_figures(allocations, <the metered and imported costs of step 4>, parts, first, last)` and
  `actual_cost_totals` give the fields of `PeriodFigures`. The bucket rule: a usage of the billing read lies outside the
  days of the report; it pays its billing period and takes its share of the fee, and it shows in no bucket. The `bucket`
  of an output of the billing read is `(None, None)`, which the day filter keeps out of every figure, because no
  attribution runs on the light read (D11) and `actual_cost_figures` keeps the usage whose `day` is from `first` to
  `last`; an output of the selection outside the days of the report does the same with the bucket that attribution gives
  it, and a part of declared usage keeps the bucket of its event. The route of each notice: `cost_source_conflict`
  (step 3) goes to `cost_errors`, which `report_period` adds to the configuration errors of the report;
  `output_without_cost_source` and `imported_cost_unknown` (step 3), `billing_period_mixed_currency` (step 6), and
  `billing_period_open` (step 7) go to the warnings; the notices of the outputs of the billing read (step 2) and of
  `declared_part_costs`, `model_without_price` and `model_without_provider` each, join the warnings of the cost of
  T1.14, merged by model, so that each model is named once with the union of what has no price, in code-point order.
  The `PartCost` values of the parts on the days of the report also give the list-price cost of declared usage
  (`metrics.md` › Cost): for each bucket, model, and currency, `declared` of its row of `list_price_cost` is the sum of
  their costs (`sum_of_costs`; `"0"` when none, `null` when unknown), and a model and currency that only declared usage
  names gets a row whose `measured` is `"0"`; `list_price_totals` sums, for each currency, the measured and the declared
  costs, never across currencies. A `PartCost` of known cost 0 and no currency (a part without token usage, T2.9) adds
  no row and nothing to `list_price_cost` or `list_price_totals`; it stays in `usage_of_parts` for the cost sources, as
  it stays out of the currencies of a billing period (T2.16). `BillingUsage.newer` adds `newer_schema_version` to the
  warnings once, when the report does not hold it already; the warning once in the JSON document, with exit code 3, is
  read by `test_a_manual_entry_of_a_newer_schema_version_is_one_warning_in_the_json_document` (T1.13,
  `tests/test_cli.py`). `today` is the local day of the clock of the context, `local.local_day(context.now)`, so a test
  fixes it through its context.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`
  (`tests/test_language.py::test_codes_are_the_table_of_the_spec` takes the code and the note).
- [ ] **Step 5: Extend the probe of the benchmark and measure by hand**, then the checkpoint.
  `benchmark.write_phase_two_configuration` (T1.14) gains one cost source of type `subscription`, billed by the year,
  written through `cli.main` with `config add cost-source` (T2.11): an invented name, the provider
  `provider-a.example`, an invented fee in EUR, and a `from` before the first day of the invented logs. Run by hand
  `python -I tests/benchmark.py --days 365` and read the time of `report period --month`: the store of one year holds
  one work item annotated over its whole period by one interval annotation (T1.7a), so the month divides the fee of its
  billing period over the usage of a year (criterion 1). The seconds are recorded next to the
  budget of 30 seconds, in the report of the implementer: never in the repository (the dated note is T6.1). A month of
  30 seconds or more goes into the report and to the owner at the next G4, the one of T2.20, who chooses to go on to
  G5 (T5.4) or to take the fallback of D11 now.

### Task T2.18: `attribution` — the labels of annotations, manual entries, and declared usage

**Spec:** `metrics.md` › Attribution (the two paragraphs on Labels: a manual entry without an interval gives its
labels to its duration); `command-line.md` › Reports (the tables with `--by-label`); `GLOSSARY.md` › Label, Label key,
Group of no text; ADR 0034.
**Covers:** behaviours A2a-25, A2c-18 (the half `attribution`); debt —; criteria C4, C5; depends on T2.3, T2.8, T2.7a;
marks — (O-5: the labels of a manual entry without an interval go to its duration).

**Files:**
- Modify: `src/ai_effort_ledger/attribution/annotations.py`, `src/ai_effort_ledger/attribution/split.py`,
  `src/ai_effort_ledger/attribution/__init__.py`, `tests/test_attribution.py`

**Interfaces:**
- Produces (`attribution/annotations.py`, in `__all__`): `event_labels(session_events: Sequence[Event],
  annotations: Sequence[Event]) -> dict[EventKey, dict[str, str]]`: the texts by label key of each event of the sessions
  after the annotations, which apply in the order of their `timestamp`, key by key;
  `entry_text(entry: Event, label_key: str) -> str | None`: the text that a manual entry or a declared usage gives to a
  label key.
  (`attribution/split.py`): `Attribution.labels: dict[EventKey, dict[str, str]]` (built by `attribute` from the
  annotations); `Attribution.__init__` gains `labels: Mapping[EventKey, Mapping[str, str]] | None = None`, its last
  parameter, after `agent_outputs` (T1.5), `durations` (T2.7a), and `declared_buckets` (T2.8), stored as
  `dict(labels or {})`;
  `Attribution.text_of(self, event: Event, label_key: str) -> str | None` (the text of a session event, or of a manual
  entry or a declared usage from its own `labels`);
  `labelled_human_time(parts: Sequence[tuple[Span, Event]], manual_entries: Sequence[Event], labels:
  Mapping[EventKey, Mapping[str, str]], label_key: str) -> list[tuple[Span, str | None]]`.
- Uses: `event_key`, `event_order` (`events`); `_covered`, `_carried` (`attribution/annotations.py`); `split_human`,
  `Span`, `Attribution`, `attribute` (`attribution/split.py`); `PersonConfiguration.label_keys` is not read here:
  a label keeps its text and its group after the allow-list drops its key (`metrics.md` › Attribution).

- [ ] **Step 1: Write the failing tests** (`tests/test_attribution.py`, `AttributionTests`; the helpers of the class
  build the signals, the turns, the annotations, and the manual entries):

```python
def test_the_labels_of_annotations_apply_in_timestamp_order_key_by_key(self):
    # interval annotations: the coverage of each one gives the texts that the test expects
    team = _note("2026-11-19T08:00:00.000Z", "note-uid-1", labels={"team": "Invented A"},
                 start="2026-11-19T08:00:00.000Z", end="2026-11-19T12:00:00.000Z")
    # another key only
    kind = _note("2026-11-19T09:30:00.000Z", "note-uid-2", labels={"kind": "feature"},
                 start="2026-11-19T09:00:00.000Z", end="2026-11-19T11:00:00.000Z")
    team_again = _note("2026-11-19T11:00:00.000Z", "note-uid-3", labels={"team": "Invented B"},
                       start="2026-11-19T11:00:00.000Z", end="2026-11-19T13:00:00.000Z")
    # inside the first annotation only
    first = _signal("2026-11-19T08:30:00.000Z", "signal-uid-1", kind="prompt")
    # inside the interval of the second annotation
    later = _signal("2026-11-19T10:00:00.000Z", "signal-uid-2", kind="prompt")
    # inside the first and the third annotations: the later `timestamp` wins for `team`
    after = _signal("2026-11-19T11:30:00.000Z", "signal-uid-3", kind="prompt")
    given = attribution.attribute(session_events, [team, kind, team_again], [], metrics, person,
                                  local)
    self.assertEqual(given.labels[events.event_key(first)], {"team": "Invented A"})
    self.assertEqual(given.text_of(later, "team"), "Invented A")
    # the second annotation gave that key only
    self.assertEqual(given.text_of(later, "kind"), "feature")
    self.assertEqual(given.text_of(after, "team"), "Invented B")
    self.assertIsNone(given.text_of(later, "not_a_key"))

def test_a_manual_entry_gives_its_labels_to_the_human_time_it_attributes(self):
    # measured human time from 09:00 to 09:30 carrying team "Invented A"; an entry in mode
    # overlapping from 09:10 to
    # 09:20 with labels {"kind": "feature"}: the parts inside the entry show "feature" for `kind`
    # and keep "Invented A"
    # for `team`; the parts outside the entry are not touched
    # an entry in mode additional gives its text to its added time only: every measured part keeps
    # its text
def test_an_annotation_labels_agent_events_and_a_manual_entry_does_not(self):
    # the agent outputs of the session hold the texts of the annotations; `labelled_human_time` is
    # about human time alone
# a confirmation changes no text
def test_a_timesheet_entry_carries_no_label(self):
# also in mode overlapping
def test_a_manual_entry_without_labels_keeps_the_texts_of_the_annotations(self):

def test_a_manual_entry_without_an_interval_gives_its_labels_to_its_duration(self):
    entry = {key: value for key, value in _manual_entry(
        _at("08:00"), _at("09:00"), "entry-uid-day", labels={"team": "Invented A"}).items()
             if key not in ("start", "end", "manual_mode")}
    entry.update(schema_version=3, day="2026-06-15", duration=1800)
    self.assertEqual(annotations.entry_text(entry, "team"), "Invented A")
    self.assertIsNone(annotations.entry_text(entry, "kind"))
    # it has no interval: it labels no measured part, also not the one around 08:30
    signal = _signal(_at("08:30"), "signal-uid-1")
    parts = split.split_human(compute_metrics([signal], [entry], _PARAMETERS).human)
    self.assertEqual(split.labelled_human_time(parts, [entry], {}, "team"),
                     split.labelled_human_time(parts, [], {}, "team"))
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Carry the texts** (`metrics.md` › Attribution, Labels). `event_labels` walks the annotations in the
  order of their `timestamp`, equal instants by event key, as `_apply_annotations` does: for each event that an
  annotation covers (`_covered`), each label key that the annotation gives takes its text, and a key that it does not
  give keeps the text that it had. `attribute` stores the result in `Attribution.labels`. `text_of` reads it for an
  event of the sessions, and the `labels` of the event itself for a manual entry or a declared usage.
  `labelled_human_time` gives each measured part its text for one label key — the text of the signal that ends the part
  — and then applies the manual entries in mode `overlapping`: a part inside the interval of the entry takes the text of
  the entry for the key when the entry gives that key, and keeps its text when it does not. An entry in mode
  `additional` labels no measured part: its added time carries the texts of the entry (T2.19 reads `entry_text`). The
  agent time takes the texts of the events that end its parts; a manual entry never labels it. A timesheet confirmation
  holds no `labels` and changes none. A manual entry without an interval (T2.4a) labels no measured part:
  `labelled_human_time` passes over an entry that holds no `start`, and its duration carries the texts of the entry
  (`entry_text`), which T2.19 puts in the group of its own text.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. `Attribution` is built by
  position in `attribution/split.py` and in the tests of Phase 1; the new parameter is last with a default.
- [ ] **Step 5: Checkpoint.**

### Task T2.19: `reports`, `cli`, `language` — `report period --by-label`; `frozen show` grouped by its label key

**Spec:** `metrics.md` › Attribution (Labels: the division of a report that groups by a label key; the rule of a
declared day); `command-line.md` › Commands (`report period`, `--by-label`), › Reports (the tables with `--by-label`;
`No text`), › Frozen reports (`frozen show` of a frozen `report period`), › JSON documents (`label_key`, `groups`; the
locator `text`), › Exit codes; `product.md` › Phase 2, criterion 4; `GLOSSARY.md` › Group of no text; ADR 0034.
**Covers:** behaviours A2a-26, A2b-25; debt Q-46; criteria C4, C5; depends on T2.18, T2.17, T2.7a, T1.17; marks —
(O-5: the duration of a manual entry without an interval goes in the group of its text).

**Files:**
- Modify: `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/attribution/__init__.py`,
  `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`,
  `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/cli/arguments.py`,
  `src/ai_effort_ledger/cli/figures.py` (`figures_of_period`, where the figures by group are built),
  `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_attribution.py`,
  `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/support.py` (the builder of
  the fixture store `by_label`, which `report-period_by_label` reads, and its name in `FIXTURE_NAMES`, with
  `STORE_EVENTS` and `STORE_STATES` of `tests/test_reports_output.py`, as T1.17 adds a store),
  `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt`
- Create: `tests/fixtures/expected/{en,it}/report-period_by_label.{txt,json}`

**Interfaces:**
- Produces: `Group = tuple[Bucket, str | None]` (`attribution/split.py`, in `__all__`); `Attribution.group_of(self,
  event: Event, label_key: str) -> Group` (the bucket of an event of the sessions and the text that `text_of` gives it;
  the declared bucket and the text of `entry_text` for a manual entry or a declared usage);
  `Attribution.grouped_figures(self, window: Sequence[Span], label_key: str) -> dict[Group, BucketFigures]`.
  `figures_of_period(..., label_key: str | None = None)` (`cli/figures.py`, T1.13) and `PeriodFigures.groups`, its last
  field (D13), the figures by group; `cli` builds the `key_of` of `actual_cost_figures` (T2.17) and of `declared_values`
  (T2.8) from `Attribution.group_of` for an output (by the `key` of its `Usage`) and from `(part.bucket,
  part.labels.get(label_key))` for a part of declared usage, and passes `((None, None), None)` as `unattributed`; the
  group is never a field of `Usage`, whose values are keys of `largest_remainder`; `list_price_figures` (T1.10) takes
  the outputs by group through its hint `Mapping[K, Iterable[EventKey]]`, so `cost` and `declared` name no `Group`.
  `period_document` (T1.13; a cross-part name) gains `label_key: str | None = None` and writes `label_key` and `groups`.
  The option `--by-label <label key>` of `report period`, whose stop is `WrongValue("--by-label", value)`; `frozen show`
  keeps the stop `WrongValue("label_key", value)` (`command-line.md` › Frozen reports); the help key
  `help_option_by_label`; the label keys `text` and `no_text` (`No text`, `Senza testo`).
- Uses: `text_of`, `labelled_human_time`, `entry_text` (T2.18); `PersonConfiguration.label_keys` (T2.2); `figures`,
  `session_parts` (`Attribution`); `largest_remainder` (`declared.py`); `list_price_figures` (T1.10),
  `declared_values` (T2.8), and `actual_cost_figures` (T2.17), each with the key that `cli` gives it; `_painted`
  (`attribution/split.py`); `figures_of_period`, `PeriodFigures` (T1.13, T1.14, T2.17); `frozen_show` of a period
  (T1.17); `_period_figures`, `_DOCUMENT_KINDS` (`reports/frozen.py`) and `_difference_rows` (`reports/text.py`)
  (T1.17, T1.18).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_attribution.py, AttributionTests
def test_the_groups_add_up_to_the_figures_without_the_key(self):
    window = _window("2026-11-19T09:00", "2026-11-19T11:00")
    plain = given.figures(window)
    grouped = given.grouped_figures(window, "team")
    # a text and the group of no text
    self.assertEqual({text for _, text in grouped}, {"Invented A", None})
    for name in ("human_time", "with_manual", "durations", "agent_time"):
        self.assertEqual(sum(getattr(one, name) for one in grouped.values()),
                         sum(getattr(one, name) for one in plain.values()), name)

# the measured time inside the entry
def test_an_overlapping_entry_moves_its_human_time_into_its_group(self):
def test_an_additional_entry_without_labels_adds_to_the_group_of_no_text(self):
def test_blocked_time_goes_to_the_group_of_its_decision_request(self):
```

```python
# tests/test_reports.py
def test_period_document_writes_the_groups_in_code_point_order_no_text_last(self):
    # `period_document` with a label key holds `label_key` and `groups` in the order of the
    # texts in code points, the group of no text (`text` null) last; each group holds `text`,
    # `person`, `projects`, and `work_items`, and the `person` of a group is the sum of its
    # projects and of its work items; the unattributed fee of a billing period is in the group
    # of no text
def test_the_groups_add_up_to_the_report_in_whole_seconds(self):
    # criterion 4: the groups add up to the document without the key for `measured`,
    # `with_manual_entries`, `agent_time`, `tokens`, `list_price_cost`, and `actual_cost`.
    # One day: bucket B1 holds 120,700 ms of human time and B2 60,450 ms, so the document
    # without the key holds B1 121 s and B2 60 s (181 s). By the key, (B1, "x") and (B1, "y")
    # hold 60,350 ms each and (B2, no text) 60,450 ms: the 121 s of B1 divide over its two
    # texts, "x" 61 s and "y" 60 s (the tie in code-point order), and B2 keeps 60 s; one
    # division over the three groups would give B1 120 s and B2 61 s
def test_a_group_with_a_text_holds_no_declared_human_time(self):
    # on a declared day a group with a text holds `declared` 0 and `total` 0, and the group of
    # no text holds the declared human time

# tests/test_cli.py
def test_report_period_by_label_refuses_a_key_outside_the_allow_list(self) -> None:
    # `report period --by-label not_a_key` -> exit 2, `wrong_value` naming the option, values
    # {"key": "--by-label", "value": "not_a_key"}
def test_frozen_show_refuses_a_label_key_that_the_allow_list_no_longer_holds(self) -> None:
    # a frozen `report period --by-label team`: `frozen show` groups by `team` while the
    # allow-list holds it; once the allow-list no longer holds it -> exit 2, `wrong_value`
    # naming `label_key`
```

In `tests/test_reports_output.py`: `report-period_by_label` (en and it), by its fixture name — the first column with the
text on the tables of effort, token usage, list-price cost, and actual cost; `No text` and `Senza testo` on the last
group (Q-46).

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Group by the texts** (`metrics.md` › Attribution; `command-line.md` › Reports, › Frozen reports). A
  group is a bucket and a text. `grouped_figures` divides as the page says: the measured human time by the split rule,
  each part in the group of its text (`labelled_human_time`); the time that a manual entry in mode `additional` adds, in
  the group of its own text; the durations of a manual entry without an interval (T2.7a), each in the group of its own
  text (`entry_text`), in the window that holds the start of its day, and the durations of a group are a `list[int]`,
  summed, as in T2.7a; the agent time by the division of turns, each part in the group of the event that ends it; the
  blocked time in the group of its decision request; every figure of token usage and of cost output by output, or part
  by part for a declared usage, through `group_of`; the unattributed fee of a billing period goes to the group
  `((None, None), None)`, the group of no text. The human time of the timesheet entries of a declared day stays in
  the group of no text.

  `with_manual` by group is one sweep, as `_painted` paints the human time with the manual entries, each layer holding
  a group: a measured part its bucket and its text; an `overlapping` entry its bucket and its text for the key, or,
  when it gives no such key, the text of the measured part under it, and no text where no measured part lies under it;
  an `additional` entry only where no measured time and no `overlapping` entry lie. That is the rule of `metrics.md` ›
  Attribution: an annotation labels only the events inside its interval, so time with no measured part holds no text
  from an annotation, and a key that the entry does not give keeps the text that the time had: there is none.
  Counting the entries one by one would count a time twice. Every whole-second figure of a group comes from the cell of
  the document without the key: for each day and bucket, the whole seconds of the cell of the ungrouped report divide
  over its texts by `largest_remainder` of their milliseconds, ties in code-point order of the texts, no text last, so
  the groups add up to the document (criterion 4).

  `cli` refuses a key outside `person.label_keys` with `wrong_value`: `report period` names the option, `--by-label`,
  as a wrong value names the option the person typed (`--label`, `--to`), and `frozen show` names `label_key`, the
  word of `command-line.md` › Frozen reports; `figures_of_period` builds the figures by group and hands them to
  `period_document`, which writes `groups`, each with `text`, `person`, `projects`, and `work_items`, the group of no
  text last. `groups` hold, for each holder, the keys of human time, agent time, `parallel_ratio`, blocked time,
  `tokens`, `list_price_cost`, and `actual_cost`; `person`, `projects`, and `work_items` of the whole report stay
  beside `groups`. The text gains the first column on the four tables and shows `No text` or `Senza testo` on the last
  group. `frozen show` of a period reads `label_key` from the frozen document and groups by it. `differences` compares
  the rows of `groups` by `text` only when the two documents hold the same `label_key`; otherwise `label_key` and
  `groups` are each one figure of `person` level (`command-line.md` › JSON documents). `frozen.py`: `_DOCUMENT_KINDS`
  gains the kinds of `label_key`, a text, and of `groups`, a list of objects whose `text` is a text or null;
  `_RECORD_KEYS` and the checks of a shipped record stay as they are. `text.py`: the table of the differences shows a
  row of a group whose `text` is null with `No text` or `Senza testo`, and a row that holds no `text` with an empty
  cell, as it shows `project`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T2.20: tests — the scenarios of P2.2, computed by hand

**Spec:** `architecture.md` › Tests (scenario tests: every rule of `metrics.md` has a scenario from the phase that
builds it); `product.md` › Phase 2, criteria 3 and 5; `metrics.md` › Declared values, › Cost, › Attribution (Labels),
› Human time (a manual entry without an interval), › Activity classes; ADR 0034.
**Covers:** behaviours A2c-11; debt Q-49; criteria C2, C3, C4, C5; depends on T2.19, T2.7a, T1.19; marks [gate] G4.
O-5: `ManualEntryScenario`, a manual entry without an interval beside measured human time and an interval.

**Files:**
- Modify: `tests/test_scenarios.py`

**Interfaces:**
- Produces: the classes `DeclaredUsageScenario`, `SubscriptionScenario`, `LabelScenario`, and `ManualEntryScenario`
  in `tests/test_scenarios.py`, each with its values computed by hand in a comment above the assertion, and their
  helpers `_PROVIDER_TABLE`, `_subscription`, `_declared`, `_labelled_session`, `_session_with_a_duration`, and
  `_day_window`.
- Uses: `declared_usage_parts`, `declared_values` (T2.7, T2.8); `Usage`, `usage_of_parts`, `match_cost_sources`,
  `billing_periods`, `allocate_period`, `actual_cost_figures` (T2.12–T2.17); `ProviderTable` (T1.8); `_PROVIDERS`
  (T1.19);
  `CostSource` (T2.10); `grouped_figures` (T2.19); `BucketFigures.durations` (T2.7a); the helpers of the module
  (`_person`, `_prompt`, `_output`, `_note`, `_entry`) and `support.rome_days` (T2.7). No store: the scenarios run on
  the core, as those of Phase 1 do.

- [ ] **Step 1: Write the failing tests** (each value below is computed by hand before the code runs):

```python
_PROVIDER_TABLE = cost.ProviderTable(_person(), _PROVIDERS)
"""The provider table of the scenarios of cost: the provider rows of T1.19 as shipped rows."""

def _subscription(fee: str, first: date, last: date | None = None,
                  renewal_day: date | None = None) -> configuration.CostSource:
    """A monthly subscription in EUR of provider-a.example, as the reader gives it."""
    return configuration.CostSource(
        name="Subscription A", type="subscription", provider="provider-a.example",
        first=first, last=last, tool=None, fee=fee, currency="EUR", billing_period="month",
        renewal_day=renewal_day, line=1)

class SubscriptionScenario(unittest.TestCase):
    """A monthly subscription of 30.00 EUR whose renewal day 2026-11-01 comes before its `from`
    2026-11-15: the billing period from 1 to 30 November holds `from`, and its whole fee divides
    over the usage from 15 November."""

    SOURCE = _subscription("30.00", date(2026, 11, 15), renewal_day=date(2026, 11, 1))

    def _costs_by_project(self, first: date, last: date) -> dict[str, Decimal]:
        # outputs of model-a: project-a on 2026-11-10 (before `from`: no cost source pays it)
        # with list-price cost 5.00 USD, project-a on 2026-11-20 with 3.00 USD, project-b on
        # 2026-11-25 with 1.00 USD; the report runs from `first` to `last`
        usage = [cost.Usage("agent_output", events.EventKey("example_tool", native_id=uid),
                            events.event_order({"source": "example_tool",
                                                "session_id": "session-1", "event_uid": uid}),
                            day, support.utc(f"{day.isoformat()}T10:00"), (project, None),
                            "model-a", "claude-code", Decimal(price), "USD")
                 for uid, project, day, price in (
                     ("uid-1", "project-a", date(2026, 11, 10), "5.00"),
                     ("uid-2", "project-a", date(2026, 11, 20), "3.00"),
                     ("uid-3", "project-b", date(2026, 11, 25), "1.00"))]
        paid, _ = cost.match_cost_sources(usage, [self.SOURCE], _PROVIDER_TABLE, first, last)
        [period] = cost.billing_periods(self.SOURCE, first, last)
        allocation = cost.allocate_period(
            period, [one for one in paid if one.cost_source is not None], support.rome_days(),
            today=date(2026, 12, 20))
        figures = cost.actual_cost_figures([allocation], [], [], first, last)
        return {bucket[0]: row.cost for bucket, rows in figures.items() for row in rows}

    def test_the_fee_of_a_period_that_starts_before_from(self):
        # 30.00 x 3.00 / 4.00 = 22.500000 EUR; 30.00 x 1.00 / 4.00 = 7.500000 EUR (the currency
        # of the fee); the output of 10 November takes no share
        given = self._costs_by_project(date(2026, 11, 1), date(2026, 11, 30))
        self.assertEqual(given, {"project-a": Decimal("22.500000"),
                                 "project-b": Decimal("7.500000")})
        # criterion 3
        self.assertEqual(sum(given.values()), Decimal("30.00"))

    def test_the_actual_cost_of_two_periods_adds_up_to_their_union(self):
        # criterion 2: a report of 15-21 November holds 22.500000 for project-a, one of 22-30
        # November 7.500000 for project-b; added project by project, they give the report of
        # their union, 15-30 November
        first = self._costs_by_project(date(2026, 11, 15), date(2026, 11, 21))
        second = self._costs_by_project(date(2026, 11, 22), date(2026, 11, 30))
        self.assertEqual((first, second), ({"project-a": Decimal("22.500000")},
                                           {"project-b": Decimal("7.500000")}))
        self.assertEqual({key: first.get(key, 0) + second.get(key, 0)
                          for key in first.keys() | second.keys()},
                         self._costs_by_project(date(2026, 11, 15), date(2026, 11, 30)))

    def test_a_billing_period_without_usage(self):
        # 20.000000 EUR, a period of 31 days from 15 December: 10.967746 to 15-31 December,
        # 9.032254 to 1-14 January (metrics.md › Cost); the unattributed bucket of a report of
        # December and of one of January add up to 20.000000
        source = _subscription("20.000000", date(2026, 12, 15))
        [period] = cost.billing_periods(source, date(2026, 12, 15), date(2027, 1, 14))
        allocation = cost.allocate_period(period, [], support.rome_days(),
                                          today=date(2027, 1, 20))
        [december] = cost.actual_cost_figures(
            [allocation], [], [], date(2026, 12, 1), date(2026, 12, 31))[(None, None)]
        [january] = cost.actual_cost_figures(
            [allocation], [], [], date(2027, 1, 1), date(2027, 1, 31))[(None, None)]
        self.assertEqual((december.cost, january.cost),
                         (Decimal("10.967746"), Decimal("9.032254")))
        self.assertEqual(december.cost + january.cost, Decimal("20.000000"))

    def test_a_fee_without_usage_inside_the_interval_of_the_source(self):
        # the same fee with `to` 2026-12-31: 20,000,000 units over 17 days; 1,176,470 each and
        # 10 units left, to the first ten days: 1.176471 from 15 to 24 December, 1.176470 from
        # 25 to 31 December; the sum is 20.000000
        source = _subscription("20.000000", date(2026, 12, 15), last=date(2026, 12, 31))
        [period] = cost.billing_periods(source, date(2026, 12, 15), date(2027, 1, 14))
        allocation = cost.allocate_period(period, [], support.rome_days(),
                                          today=date(2027, 1, 20))
        by_day = {one.day: one.cost for one in allocation.unattributed}
        self.assertEqual(len(by_day), 17)
        self.assertEqual([by_day[date(2026, 12, 15)], by_day[date(2026, 12, 24)],
                          by_day[date(2026, 12, 25)], by_day[date(2026, 12, 31)]],
                         [Decimal("1.176471"), Decimal("1.176471"), Decimal("1.176470"),
                          Decimal("1.176470")])
        self.assertEqual(sum(by_day.values()), Decimal("20.000000"))
```

```python
def _declared(timestamp: str, uid: str, **fields: Any) -> Event:
    """A declared usage that `declared add usage` writes, of the agent tool claude-code."""
    return {"schema_version": 3, "source": "ledger", "event_uid": uid, "timestamp": timestamp,
            "writer_version": "0.1.2", "actor": "human", "kind": "declared_usage",
            "machine": "machine-one", "tool": "claude-code", **fields}

class DeclaredUsageScenario(unittest.TestCase):
    """Declared usage with and without an interval, with and without a model, for a project,
    for a work item, and for the unattributed bucket (product.md › Phase 2, criterion 5)."""

    def test_an_interval_across_midnight_with_a_model_and_a_work_item(self):
        # in Rome: 1 hour on 29 November and 15 hours on 30 November; 57600 s -> 3600 + 54000;
        # 17 input tokens -> 1 + 16
        usage = _declared("2026-11-29T21:00:00.000Z", "usage-uid-1", project="project-a",
                          work_item="feature-a", start="2026-11-29T22:00:00.000Z",
                          end="2026-11-30T14:00:00.000Z", duration=57600, model="model-a",
                          tokens={"input": 17})
        parts = declared.declared_usage_parts([usage], support.rome_days())
        self.assertEqual([(part.day, part.duration, part.tokens) for part in parts],
                         [(date(2026, 11, 29), 3600, {"input": 1}),
                          (date(2026, 11, 30), 54000, {"input": 16})])
        self.assertEqual(declared.declared_values(parts, date(2026, 11, 30),
                                                  date(2026, 11, 30)).agent_time,
                         {("project-a", "feature-a"): 54000})

    def test_without_an_interval_or_a_model_for_the_unattributed_bucket(self):
        # 600 s on 30 November in Rome, the day of its `timestamp`; no model: no list-price
        # cost and no cost source
        usage = _declared("2026-11-29T23:30:00.000Z", "usage-uid-2", duration=600)
        parts = declared.declared_usage_parts([usage], support.rome_days())
        self.assertEqual([(part.bucket, part.day, part.duration) for part in parts],
                         [((None, None), date(2026, 11, 30), 600)])
        self.assertEqual(cost.usage_of_parts(parts, []), [])

    def test_for_a_project_only(self):
        # 900 s on the day of its `timestamp`, on the row of the project; no row of a work item
        usage = _declared("2026-11-30T10:00:00.000Z", "usage-uid-3", project="project-a",
                          duration=900)
        parts = declared.declared_usage_parts([usage], support.rome_days())
        self.assertEqual(declared.declared_values(parts, date(2026, 11, 30),
                                                  date(2026, 11, 30)).agent_time,
                         {("project-a", None): 900})

    def test_a_declared_cost_is_the_actual_cost_of_its_bucket(self):
        # 1.50 EUR declared for the unattributed bucket: one row with no cost source
        usage = _declared("2026-11-30T10:00:00.000Z", "usage-uid-4", duration=600,
                          cost="1.50", currency="EUR")
        parts = declared.declared_usage_parts([usage], support.rome_days())
        [row] = cost.actual_cost_figures([], [], parts, date(2026, 11, 30),
                                         date(2026, 11, 30))[(None, None)]
        self.assertEqual((row.cost_source, row.currency, row.cost, row.upper_bound),
                         (None, "EUR", Decimal("1.50"), False))

    def test_a_change_of_time_zone_inside_the_interval(self):
        # the person moves from Rome to New York at 2026-11-20T20:00Z; the interval runs from
        # 18:00Z to 06:00Z: 19:00-21:00 in Rome and 15:00-00:00 in New York are 20 November
        # (11 hours), 00:00-01:00 in New York is 21 November (1 hour); 43200 s -> 39600 + 3600
        local = days.LocalDays(
            [TimeZoneEntry(ROME, support.utc("1970-01-01T00:00"), 2),
             TimeZoneEntry("America/New_York", support.utc("2026-11-20T20:00"), 3)],
            [DayStartEntry(time(0, 0), date(1970, 1, 1), 4)])
        usage = _declared("2026-11-21T08:00:00.000Z", "usage-uid-5", project="project-a",
                          start="2026-11-20T18:00:00.000Z", end="2026-11-21T06:00:00.000Z",
                          duration=43200)
        parts = declared.declared_usage_parts([usage], local)
        self.assertEqual([(part.day, part.duration) for part in parts],
                         [(date(2026, 11, 20), 39600), (date(2026, 11, 21), 3600)])

class LabelScenario(unittest.TestCase):
    """The groups of a label key add up to the report without the key (criterion 4)."""

    def test_the_groups_add_up_to_the_report_without_the_key(self):
        # one annotation `team=Invented A` over a session of 30 minutes of measured human time
        # and one turn; one manual entry in mode additional of 20 minutes with no label: group
        # "Invented A" 30 min, group of no text 20 min; the two add up to the 50 minutes of the
        # report without the key
        given, window = _labelled_session()
        grouped = given.grouped_figures(window, "team")
        self.assertEqual({text: _minutes(one.with_manual) for (_, text), one in grouped.items()},
                         {"Invented A": 30.0, None: 20.0})
        self.assertEqual(sum(one.with_manual for one in grouped.values()),
                         sum(one.with_manual for one in given.figures(window).values()))

class ManualEntryScenario(unittest.TestCase):
    """A manual entry without an interval counts in full in the human time of its day, and
    in no activity class; two of one holder on one day add up (ADR 0034)."""

    def test_a_duration_beside_measured_human_time_and_an_interval(self):
        # acme/alpha: 30 min of measured human time + 20 min of an entry in mode additional
        # = 50 min; acme/beta: no measured human time, two entries of 2700 s and 900 s on
        # 19 November written on 20 November, a sum: 45 + 15 = 60 min; the person: 110 min,
        # of which the classes person only and supervised hold 50 (110 - 60)
        given, window = _session_with_a_duration()
        figures = given.figures(window)
        alpha, beta = figures[("acme/alpha", None)], figures[("acme/beta", None)]
        self.assertEqual((_minutes(alpha.human_time), _minutes(alpha.with_manual),
                          alpha.durations), (30.0, 50.0, 0))
        self.assertEqual((beta.human_time, _minutes(beta.with_manual), _minutes(beta.durations)),
                         (0, 60.0, 60.0))
        person = given.person_figures(window)
        self.assertEqual((_minutes(person.with_manual), _minutes(person.durations)),
                         (110.0, 60.0))
        self.assertEqual(_minutes(person.activity_classes["person_only"]
                                  + person.activity_classes["supervised"]), 50.0)
        # the proposal at 15 min: 3000 s -> 3600 s, 2700 + 900 = 3600 s -> 3600 s
        by_manual = {bucket: one.with_manual for bucket, one in figures.items()}
        seconds = declared.whole_seconds(by_manual, by_manual)
        self.assertEqual(declared.proposal(seconds, 900),
                         {("acme/alpha", None): 3600, ("acme/beta", None): 3600})
        # by `team`: "Invented A" 30 min (the annotation), no text 20 min (the interval),
        # "Invented B" 45 + 15 = 60 min (the two durations); 30 + 20 + 60 = 110
        grouped = given.grouped_figures(window, "team")
        self.assertEqual({text: _minutes(one.with_manual) for (_, text), one in grouped.items()},
                         {"Invented A": 30.0, None: 20.0, "Invented B": 60.0})
        # the window of 20 November, the day of its writing, holds none of it
        self.assertEqual(given.figures(_day_window(date(2026, 11, 20))), {})
```

The helper `_labelled_session() -> tuple[split.Attribution, list[Span]]` builds, with `support.scenario` as
`_attributed_two_sessions` does, the one session of the comment on 2026-11-19 in `Etc/UTC`: prompts at 09:01, 09:06,
09:11, 09:16, 09:21, 09:26, and 09:30, and one output at 09:02, so the minimum attention of the first prompt and the
six signal gaps give 09:00 to 09:30, 30 minutes, with one turn; the annotation of that session with
`labels={"team": "Invented A"}` (`_note`); and the manual entry from 10:00 to 10:20, mode `additional`, with no label
(`_entry`). It gives the attribution and the window of the day. `test_scenarios.py` imports `cost`, `configuration`,
and `Decimal`.

The helper `_session_with_a_duration() -> tuple[split.Attribution, list[Span]]` builds the session of
`_labelled_session`, whose annotation also gives `project="acme/alpha"`, the manual entry from 10:00 to 10:20 with
`project="acme/alpha"`, and two manual entries without an interval (ADR 0034) written by hand as the command writes
them: `schema_version` 3, `day` `2026-11-19`, `project` `"acme/beta"`, `labels={"team": "Invented B"}`, no `start`,
`end`, or `manual_mode`; the first holds `timestamp` `2026-11-20T09:00:00.000Z` and `duration` 2700, the second, of
another event identifier and written at 09:10, holds `duration` 900. `support.scenario` takes the three entries; the
attribution takes the person of `_person` with the label key `team`.
`_day_window(day: date) -> list[Span]` gives the window of a local day in `Etc/UTC`, as the window of
`_labelled_session`.

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Nothing to build:** the scenarios run the code of T2.6–T2.19. A scenario that fails shows a fault of the
  code or of the hand computation; a fault of the page is flagged in the report of the task, never resolved here.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.** Gate G4 (end of Milestone 2): the owner says whether to push the branch; the six jobs of
  the workflow pass before T3.1. The run of the benchmark by hand on the store of one year, with the subscription, is
  Step 5 of T2.17; T5.4 runs it again for criterion 1.

## Milestone 3 — P2.3: the writers of the rows of the person

Gates: G4 after T3.2 — the owner says whether to push the branch after the milestone; the six jobs of the workflow pass
before the next task.

### Task T3.1: `configuration`, `cli` — `config add price`

**Spec:** `command-line.md` › Configuration entries (`price`), › Form (a decimal, a currency, the split of
`<left>=<right>`, a key given twice); `configuration.md` › Writes (quoted keys and inline tables), › Format (the row
`[[price]]`; a price takes any number of decimals); ADR 0028.
**Covers:** behaviours A2a-38, A2c-22 (the part `config add price`); debt —; criteria C9; depends on T1.4, T2.11, T2.20,
D16, D30 (a key given twice; closes R3-F09); marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/arguments.py`,
  `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/__init__.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_configuration.py`, `tests/test_cli.py`,
  `tests/fixtures/expected/en/help_config-add.txt`, `tests/fixtures/expected/it/help_config-add.txt`

**Interfaces:**
- Produces: `ENTRY_KEYS["price"] = ("provider", "model", "currency", "from", "input_length_above", "tokens",
  "requests", "price_factors")`; `EntryValue = str | Mapping[str, "EntryValue"]` and `append_entry(store_folder: Path,
  lock_path: Path, entry: str, values: Mapping[str, EntryValue]) -> dict[str, EntryValue]` (an inline table of quoted
  keys for a mapping, `_inline_table(value: Mapping[str, EntryValue]) -> str`); in `cli/arguments.py` the options
  `--model`, `--input-length-above`, `--token-price`, `--request-price`, `--multiplier` of `config add` (the last three
  repeatable) and the readers `read_decimal(text: str) -> str` (a decimal with any number of decimals, D16, on
  `is_decimal`; the text stays as typed), `read_price(text: str) -> tuple[str, str]` (`<name>=<decimal>`, split at the
  last `=`, the decimal read through `read_decimal`) and `read_multiplier(text: str) -> tuple[str, str, str]`
  (`<price factor>=<value>:<decimal>`: the factor before the first `=`, the decimal after the last `:`, read through
  `read_decimal`); `_CONFLICT_KEYS["price"]` in `configuration/writes.py`, the key of a price: `(provider, model,
  input_length_above, first)` in the types of `PriceRow`; `_price_values(options: argparse.Namespace) -> dict[str,
  EntryValue]` in `cli/store_actions.py`, which also holds `_REQUIRED["price"] = ("provider", "model", "currency",
  "from")`, the dests `model`, `input_length_above`, `token_price`, `request_price`, and `multiplier` added to
  `_OPTION_KEYS`, and one mapping from the dest of an option to the key of the entry, `_ENTRY_KEY_OF_OPTION: dict[str,
  str]`
  (`token_price`→`tokens`, `request_price`→`requests`, `multiplier`→`price_factors`; any other dest is its own
  key), which the conflict check of `_values` reads, and its inverse, `_OPTION_OF_ENTRY_KEY: dict[str, str]`, made
  from the first (the key of an entry to the option that gives it: `tokens`→`token_price`, `requests`→`request_price`,
  `price_factors`→`multiplier`), which the remap of a wrong value in `config_add` reads.
  `entry_text(entry: str, values: Mapping[str, object]) -> str` (`cli/__init__.py`) shows a text as it is and a value
  that is a mapping or a list as JSON text (`json.dumps(value, ensure_ascii=False)`): the rule of `_show_text` for a
  parameter, so that `config add` and `config show` print the same table.
- Uses: `basic_string`, `_entry_text`, `_CHECKS`, `WrongValue` (`configuration/writes.py`); `is_currency`,
  `is_decimal`, `is_whole_number`, `PriceRow` (T1.4); `_CONFLICT_KEYS`, `DatedFactConflict` (T0.8); `_values`,
  `_dated`, `_OPTION_KEYS`, `_REQUIRED`, `_entries` (`cli/store_actions.py`); `--provider`, `--currency`, `--from` of
  `config add` (T2.11).

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py, TestStoreActions
def test_config_add_price_writes_quoted_keys_and_reads_back(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        code, shown, error = run_action(world, [
            "config", "add", "price", "--provider", "provider-a.example", "--model", "model-a",
            "--currency", "EUR", "--from", "2026-12-01", "--token-price", "input=4",
            "--token-price", "output=20.125", "--request-price", "web_search=0.01",
            "--multiplier", "speed=fast:2", "--multiplier", "speed=standard:1",
            "--multiplier", 'region=a"b=c:1.5', "--json"], build_context(world))
        self.assertEqual(code, 0, error)
        envelope = json.loads(shown)
        self.assertEqual(envelope["tokens"], {"input": "4", "output": "20.125"})
        self.assertEqual(envelope["price_factors"],
                         {"speed": {"fast": "2", "standard": "1"}, "region": {'a"b=c': "1.5"}})
        text = (world.store / PERSON_FILE).read_text(encoding="utf-8")
        self.assertIn('price_factors = { "speed" = { "fast" = "2", "standard" = "1" }, '
                      '"region" = { "a\\"b=c" = "1.5" } }', text)
        row = configuration.read_person_configuration(world.store).prices[-1]   # criterion 8
        self.assertEqual((row.provider, row.model, row.currency, row.first.isoformat()),
                         ("provider-a.example", "model-a", "EUR", "2026-12-01"))
        self.assertEqual((row.tokens, row.requests, row.price_factors),
                         (envelope["tokens"], envelope["requests"], envelope["price_factors"]))

def test_config_show_lists_the_prices(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        # a cost source first: the price is listed after the cost sources
        code, _, error = run_action(world, [
            "config", "add", "cost-source", "--name", "Metered A", "--type", "metered",
            "--provider", "provider-a.example", "--from", "2026-11-15", "--json"], context)
        self.assertEqual(code, 0, error)
        # the text of `config add`: a table as JSON text, not the repr of a dict
        code, shown, error = run_action(world, [
            "config", "add", "price", "--provider", "provider-a.example", "--model", "model-a",
            "--currency", "EUR", "--from", "2026-12-01", "--input-length-above", "200000",
            "--token-price", "input=4", "--request-price", "web_search=0.01",
            "--multiplier", "speed=fast:2"], context)
        self.assertEqual(code, 0, error)
        self.assertIn('tokens={"input": "4"}', shown)
        self.assertIn('price_factors={"speed": {"fast": "2"}}', shown)
        code, shown, error = run_action(world, ["config", "show", "--json"], context)
        self.assertEqual(code, 0, error)
        entries = json.loads(shown)["entries"]
        self.assertEqual([one["entry"] for one in entries[-2:]], ["cost_source", "price"])
        self.assertEqual(entries[-1],
                         {"entry": "price", "provider": "provider-a.example", "model": "model-a",
                          "currency": "EUR", "from": "2026-12-01", "input_length_above": 200000,
                          "tokens": {"input": "4"}, "requests": {"web_search": "0.01"},
                          "price_factors": {"speed": {"fast": "2"}}, "layer": "person"})
        code, shown, error = run_action(world, ["config", "show"], context)
        self.assertEqual(code, 0, error)
        # the text of `config show`: the same table
        self.assertIn("\nprice provider=provider-a.example model=model-a currency=EUR"
                      " from=2026-12-01"
                      " input_length_above=200000 tokens={\"input\": \"4\"}"
                      " requests={\"web_search\": \"0.01\"}"
                      " price_factors={\"speed\": {\"fast\": \"2\"}} person\n", shown)

def test_config_add_price_refuses_what_the_spec_refuses(self) -> None:
    # each line: exit 2 and the file unchanged
    # none of --token-price, --request-price, --multiplier -> missing_argument naming the three
    # --token-price input=4,5; --multiplier speed=fast -> wrong_value naming the option
    # --input-length-above 2e5; --input-length-above -1 -> wrong_value naming --input-length-above
    # --currency eur -> wrong_value naming --currency
    # a key given twice (D30) -> wrong_value, values the option and the second value as typed:
    #   --token-price input=4 --token-price input=5 -> {"key": "--token-price", "value": "input=5"}
    #   --request-price web_search=0.01 --request-price web_search=0.02 -> "--request-price"
    #   --multiplier speed=fast:2 --multiplier speed=fast:3 -> {"key": "--multiplier",
    #     "value": "speed=fast:3"}; speed=fast:2 with speed=standard:1 is no key given twice
# exit 1, dated_fact_conflict: the provider, the model, the start, and input_length_above of a
#   row of the file stop the second entry, and the file is unchanged; one case gives
#   --input-length-above 200000 to both: the texts of the command line meet the int and the date
#   of the row
def test_config_add_price_with_the_key_and_start_of_a_row_stops(self) -> None:
```

In `tests/test_configuration.py`: `append_entry` with a nested mapping writes one line for each key of the entry and an
inline table of quoted keys for each mapping, and the file reads back; a control character in a key is escaped as in a
basic string. The conflict of two prices is checked by `append_entry` itself, under the lock:

```python
# tests/test_configuration.py
def test_append_refuses_a_price_with_the_key_and_start_of_a_row(self) -> None:
    with support.TemporaryFolder() as work:
        path = work / "configuration.toml"
        path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n',
                        encoding="utf-8")
        first = {"provider": "provider-a.example", "model": "model-a", "currency": "EUR",
                 "from": "2026-12-01", "input_length_above": "200000",
                 "tokens": {"input": "4"}}
        configuration.append_entry(work, work / "lock", "price", first)
        before = path.read_bytes()
        with self.assertRaises(configuration.DatedFactConflict):
            configuration.append_entry(work, work / "lock", "price",
                                       {**first, "currency": "USD", "tokens": {"input": "5"}})
        self.assertEqual(path.read_bytes(), before)
        # no input_length_above: another key, so the entry is appended
        configuration.append_entry(work, work / "lock", "price",
                                   {key: value for key, value in first.items()
                                    if key != "input_length_above"})
        self.assertEqual(len(configuration.read_person_configuration(work).prices), 2)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the row** (`configuration.md` › Writes; ADR 0028). `append_entry` takes nested values: a text
  value is a basic string, a mapping is an inline table whose keys are quoted keys with the escapes of `basic_string`;
  each value is checked before the file changes, and the file is read again after the append, as for every entry. The
  checks of `price`: `provider` and `model` a non-empty text, `currency` by `is_currency` (D15), `from` a day,
  `input_length_above` by `is_whole_number` (T1.4), each price and each multiplier by `is_decimal` with any number of
  decimals (D16: only a fee and a declared cost hold at most six). `_price_values` builds `tokens` and `requests` from
  the repeatable values, and `price_factors` from the multipliers, one inline table for each factor; a second value for
  one token category, request type, or value of a factor stops with `WrongValue` that names its option and the second
  value as typed (`f"{name}={decimal}"`, `f"{factor}={value}:{decimal}"`; D30, `command-line.md` › Form); none of the
  three options stops with `MissingArgument`. `store_actions.py` adds `_REQUIRED["price"]`, the five dests to
  `_OPTION_KEYS`, and `_ENTRY_KEY_OF_OPTION`: the conflict check of `_values` takes an option as unread when the key
  that the mapping gives for its dest is not in `ENTRY_KEYS[entry]` (so `--token-price` with the entry `model-provider`
  stops with `ConflictingArguments`, T3.2); its inverse, `_OPTION_OF_ENTRY_KEY`, is made from it, and the remap in
  `config_add` reads it: a wrong value of `tokens`, `requests`, or `price_factors` is turned back into the option that
  gave it. The split follows `command-line.md` › Form: the name of a token category or of a request type is free text on
  the left, so `--token-price` and `--request-price` split at the last `=`; the value of a factor is free text on the
  right, so `--multiplier` splits at the first `=` and its decimal follows the last `:`. `read_decimal`, on
  `is_decimal`, reads the decimal of both, and the value stays as typed. `_CONFLICT_KEYS["price"]` (T0.8) keys a
  price by `(provider, model, input_length_above, first)` in the types of `PriceRow`: its callable reads a row of the
  file and the new values alike, `from` as a date and `input_length_above` as an int, `None` when absent, so that
  the texts of the command line meet the fields of a row; `append_entry` runs it under the lock on the rows of the
  file and the new one, and a pair stops with `DatedFactConflict` before the write. `_values` runs no such check.
  `config show` (`_entries`) lists each price after the cost sources, in the order of the rows of
  `configuration.md` › Format, with its keys in the order of the entry: `provider`, `model`, `currency`, `from` as a
  day, `input_length_above` as the whole number of the row when it holds one, and its three tables as JSON objects;
  `layer` is `person` (a `DEFAULT` decision: `command-line.md` › Commands and › JSON documents give the document of
  `config show` and no text form of a table). `entry_text` shows a mapping or a list as JSON text, so the line of
  `config add` and the line of `config show` print the same table.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`. The two expected files
  `help_config-add.txt` gain the lines of the new options.
- [ ] **Step 5: Checkpoint.**

### Task T3.2: `configuration`, `cli` — `config add model-provider`

**Spec:** `command-line.md` › Configuration entries (`model-provider`); `configuration.md` › Format (the row
`[[model_provider]]`; a provider identifier; the key of a provider row is its model), › Writes; ADR 0028.
**Covers:** behaviours A2a-39, A2b-32 (with T3.1), A2c-22 (the part `config add model-provider`); debt —; criteria C9;
depends on T3.1; marks [gate] G4.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/store_actions.py`,
  `tests/test_configuration.py`, `tests/test_cli.py`

**Interfaces:**
- Produces: `ENTRY_KEYS["model_provider"] = ("model", "provider", "from")`; `_CHECKS["model_provider"]` (`model` and
  `provider` a non-empty text, `from` a day); `_REQUIRED["model_provider"] = ("model", "provider", "from")`;
  `_CONFLICT_KEYS["model_provider"]` (`configuration/writes.py`), the key of a provider row: `(model, first)`.
- Uses: `ProviderRow`, `PersonConfiguration.providers` (T1.4); `_CONFLICT_KEYS`, `DatedFactConflict` (T0.8);
  `append_entry` (T3.1); `_entries` (`cli/store_actions.py`); the options `--model` (T3.1), `--provider`, and
  `--from` (T2.11) of `config add`.

- [ ] **Step 1: Write the failing tests**:

```python
# tests/test_cli.py, TestStoreActions
def test_config_add_model_provider_reads_back(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        code, shown, error = run_action(world, [
            "config", "add", "model-provider", "--model", "model-a",
            "--provider", "provider-a.example", "--from", "2026-12-01", "--json"], context)
        self.assertEqual(code, 0, error)
        self.assertEqual(json.loads(shown)["entry"], "model_provider")
        row = configuration.read_person_configuration(world.store).providers[-1]   # criterion 8
        self.assertEqual((row.model, row.provider, row.first.isoformat()),
                         ("model-a", "provider-a.example", "2026-12-01"))
        # one model and one start again
        code, shown, _ = run_action(world, [
            "config", "add", "model-provider", "--model", "model-a",
            "--provider", "provider-b.example", "--from", "2026-12-01", "--json"], context)
        self.assertEqual((code, json.loads(shown)["error"]["code"]), (1, "dated_fact_conflict"))

def test_config_show_lists_the_model_providers(self) -> None:
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        context = build_context(world)
        # a price first: the provider row is listed after the prices
        code, _, error = run_action(world, [
            "config", "add", "price", "--provider", "provider-a.example", "--model", "model-a",
            "--currency", "EUR", "--from", "2026-12-01", "--token-price", "input=4",
            "--json"], context)
        self.assertEqual(code, 0, error)
        code, _, error = run_action(world, [
            "config", "add", "model-provider", "--model", "model-a",
            "--provider", "provider-a.example", "--from", "2026-12-01", "--json"], context)
        self.assertEqual(code, 0, error)
        code, shown, error = run_action(world, ["config", "show", "--json"], context)
        self.assertEqual(code, 0, error)
        entries = json.loads(shown)["entries"]
        self.assertEqual([one["entry"] for one in entries[-2:]], ["price", "model_provider"])
        self.assertEqual(entries[-1],
                         {"entry": "model_provider", "model": "model-a",
                          "provider": "provider-a.example", "from": "2026-12-01",
                          "layer": "person"})
        code, shown, error = run_action(world, ["config", "show"], context)
        self.assertEqual(code, 0, error)
        self.assertIn("\nmodel_provider model=model-a provider=provider-a.example from=2026-12-01"
                      " person\n", shown)

# missing_argument, exit 2
def test_config_add_model_provider_needs_its_three_keys(self) -> None:
# --token-price: conflicting_arguments
def test_config_add_model_provider_takes_no_price_option(self) -> None:

# tests/test_configuration.py
def test_append_refuses_a_model_provider_with_the_model_and_start_of_a_row(self) -> None:
    with support.TemporaryFolder() as work:
        path = work / "configuration.toml"
        path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n',
                        encoding="utf-8")
        first = {"model": "model-a", "provider": "provider-a.example", "from": "2026-12-01"}
        configuration.append_entry(work, work / "lock", "model_provider", first)
        before = path.read_bytes()
        with self.assertRaises(configuration.DatedFactConflict):
            configuration.append_entry(work, work / "lock", "model_provider",
                                       {**first, "provider": "provider-b.example"})
        self.assertEqual(path.read_bytes(), before)
        # another start: the entry is appended
        configuration.append_entry(work, work / "lock", "model_provider",
                                   {**first, "from": "2026-12-02"})
        self.assertEqual(len(configuration.read_person_configuration(work).providers), 2)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Write the row** (`configuration.md` › Writes). The entry joins `ENTRY_KEYS`, `_CHECKS`, and `_REQUIRED`;
  its options exist already. The spec gives the form of a provider identifier (the registered domain of the API
  endpoint, in lower case) and names no check of it in › Writes, so `config add` checks a non-empty text only.
  `_CONFLICT_KEYS["model_provider"]` (T0.8) keys a provider row by `(model, first)`, `from` read as a date from a row
  of the file and from the new values alike; `append_entry` runs it under the lock on the provider rows of the file and
  the new one, and a pair stops with `DatedFactConflict` before the write. `config show` (`_entries`) lists each
  provider row after the prices, in the order of the rows of `configuration.md` › Format, with `model`, `provider`,
  and `from` as a day; `layer` is `person`.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.** Gate G4 (end of Milestone 3): the owner says whether to push the branch; the six jobs of
  the workflow pass before T4.1.

## Milestone 4 — the first version of each entry and the warning for a machine that cannot read it

Gates: G4 after T4.2 — the owner says whether to push the branch after the milestone; the six jobs of the workflow pass
before the next task.

### Task T4.1: `configuration` — `first_version`: the first version of each entry; the case `[[work_item_rule]]`

**Spec:** `configuration.md` › Format ("Keys and entries of a later phase are valid in every version of the ledger and
have no effect before their phase, except `[[work_item_rule]]`, which is valid from 0.1.2. The program holds the first
version that accepts each entry: 0.1.2 for `[[work_item_rule]]` and 0.1.0 for every other entry"); `GLOSSARY.md` ›
Work-item rule; ADR 0030, ADR 0033, ADR 0035.
**Covers:** behaviours A2a-18; debt —; criteria —; depends on T1.4a (the entry `[[work_item_rule]]`), D31, D38;
marks —.

**Files:**
- Modify: `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`,
  `tests/test_configuration.py`

**Interfaces:**
- Produces: `FIRST_VERSIONS: dict[str, str]` and `first_version(entry: str) -> str` (the value of `FIRST_VERSIONS`, else
  `"0.1.0"`) in `configuration/person.py`, both in the import and the `__all__` of `configuration/__init__.py`:
  `FIRST_VERSIONS = {"work_item_rule": "0.1.2"}`.

- [ ] **Step 1: Write the failing tests**:

```python
def test_the_first_version_of_each_entry(self) -> None:
    self.assertEqual(configuration.FIRST_VERSIONS, {"work_item_rule": "0.1.2"})
    for entry in ("work_item_rule", "time_zone", "day_start", "project", "work_item",
                  "identity_rule", "category_rule", "label_key", "cost_source", "price",
                  "model_provider", "invented_entry"):
        self.assertEqual(configuration.first_version(entry),
                         "0.1.2" if entry == "work_item_rule" else "0.1.0", entry)
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Hold the first version of each entry** (`configuration.md` › Format). `FIRST_VERSIONS` holds the one
  entry whose first version is above 0.1.0, `work_item_rule`, the case: its reader is the one T1.4a wrote, and every
  other entry gives `0.1.0` through `first_version` (ADR 0030, ADR 0033, ADR 0035). Versions 0.1.0 and 0.1.1 stop on
  the entry, which they do not know, and the warning of T4.2 reads this table.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T4.2: `configuration`, `cli`, `store`, `language` — `config add` warns `machine_cannot_read_entry`

**Spec:** `configuration.md` › Format (the sentences on `machine_cannot_read_entry`: the newest event of a machine, a
machine with no event, a development version); `command-line.md` › Configuration entries, › JSON documents
(`machine_cannot_read_entry`), › Exit codes (the warning keeps exit code 0); `event-schema.md` › Fields
(`writer_version`); ADR 0030.
**Covers:** behaviours A2a-19, A2b-34, A2c-24; debt —; criteria C6; depends on T4.1, T1.4a
(`config add work-item-rule`), T0.16 (`Decoded.known`), D21, D31; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/store/segments.py`,
  `src/ai_effort_ledger/store/__init__.py`, `src/ai_effort_ledger/cli/store_actions.py`,
  `src/ai_effort_ledger/cli/output.py`, `src/ai_effort_ledger/language.py`, `tests/test_store.py`,
  `tests/test_cli.py`, `tests/test_language.py`, `docs/spec/configuration.md` (the sentence of D21 in › Format)

**Interfaces:**
- Produces: `newest_writer_versions(store_folder: Path) -> dict[str, str]` in `store/segments.py`, in
  `__all__`: for each machine of the store that holds a line whose `Decoded.known` holds a `writer_version`, the
  `writer_version` of the last such line of its newest segment, read from `Decoded.known` (state `"event"` or
  `"left_out"`; T0.16): a broken line does not count, nor a left-out line whose `writer_version` has another form
  (`known` drops it), and a line of a newer schema version counts whether it decodes as `"event"` or is `"left_out"`;
  the segments of a machine in the order of their names (D21: the order of the appends; no index); `_unreadable_by(
  entry: str, store_folder: Path) -> list[dict]` in `cli/store_actions.py`; the code `machine_cannot_read_entry`
  (`machine`, `machine_label` only when the store holds one, `version`, `entry`) in `language`, with two texts: the
  text of the code names `{machine}`, and the variant `machine_cannot_read_entry_with_label` of `TEXT_VARIANTS` names
  `{machine_label}`; `cli/output.py::_text_key` takes, for a warning, the variant `<code>_with_label` when
  `TEXT_VARIANTS` holds it and the values hold `machine_label`, else the code. `Decoded` and the states of
  `decode_line` do not change.
- Uses: `segment_names`, `read_lines` (`store/segments.py`); `decode_line`, `Decoded.known` (T0.16), `version_key`
  (`events`); `machine_labels` (`store/files.py`); `first_version` (T4.1); `config_add` (`cli/store_actions.py`);
  `TEXT_VARIANTS` (`language`); `_text_key`, `_with_text` (`cli/output.py`).

- [ ] **Step 1: Write the failing tests**:

```python
def test_newest_writer_versions_read_the_last_event_of_each_machine(self):   # tests/test_store.py
    # machine A: segment 2026-10 with an event of 0.1.2, segment 2026-11 with events of 0.1.0 then
    # 0.1.1 and a last line that is broken; machine B: one event of 0.1.2.dev0; machine C: a folder
    # with no segment; machine D: a line of 0.1.1, then a line of the schema version
    # events.SCHEMA_VERSION + 1, by 0.1.3 and of a kind that this ledger knows; machine E: a line
    # of 0.1.1, then a line of events.SCHEMA_VERSION + 1, by 0.1.3 and of a kind that this ledger
    # does not know (`left_out`): both newer lines are the last one that is not broken, so each
    # machine is named with its true version; machine F: a line of 0.1.1, then a line of a kind
    # that this ledger does not know whose `writer_version` is the number 1 (`left_out`, and
    # `known` drops the field): that line does not count
    self.assertEqual(store.newest_writer_versions(store_folder),
                     {MACHINE_A: "0.1.1", MACHINE_B: "0.1.2.dev0",
                      MACHINE_D: "0.1.3", MACHINE_E: "0.1.3", MACHINE_F: "0.1.1"})

def test_the_machines_that_cannot_read_an_entry(self) -> None:          # tests/test_cli.py
    with support.TemporaryFolder() as base:
        world = build_world(base)
        set_up(world, world.store, recorded=str(world.store))
        # the store also holds the events of two other machines, written by hand: one of 0.1.1 with
        # the label
        # "Invented laptop", one of 0.1.2.dev0 without a label; and an empty segment folder of a
        # third machine
        warned = store_actions._unreadable_by("work_item_rule", world.store)
        self.assertEqual([one["code"] for one in warned], ["machine_cannot_read_entry"] * 2)
        self.assertEqual([one["values"]["version"] for one in warned], ["0.1.1", "0.1.2.dev0"])
        self.assertEqual(warned[0]["values"]["machine_label"], "Invented laptop")
        self.assertEqual({one["values"]["entry"] for one in warned}, {"work_item_rule"})
        # the machine of the world holds no event (setup writes none): no warning for it; the two
        # machines are
        # named so that the identifier of the 0.1.1 one sorts first

# config add label-key: no such warning
def test_an_entry_of_0_1_0_warns_for_no_machine(self) -> None:

def test_config_add_work_item_rule_warns_a_machine_of_0_1_1(self) -> None:   # tests/test_cli.py
    # the store of `test_the_machines_that_cannot_read_an_entry`: one machine of 0.1.1, one of
    # 0.1.2.dev0 (`OTHER_MACHINE`); here the store metadata of the latter,
    # `machines/<OTHER_MACHINE>.toml`, is a text that is not TOML
    code, shown, error = run_action(world, ["config", "add", "work-item-rule", "--branch",
                                            "feat-*", "--json"], build_context(world))
    self.assertEqual(code, 0, error)                      # a warning keeps exit code 0
    warned = [one for one in json.loads(shown)["warnings"]
              if one["code"] == "machine_cannot_read_entry"]
    self.assertEqual([(one["values"]["version"], one["values"]["entry"]) for one in warned],
                     [("0.1.1", "work_item_rule"), ("0.1.2.dev0", "work_item_rule")])
    # the warning of `machine_labels` joins the outcome beside those of the machines
    self.assertEqual([(one["code"], one["values"]) for one in json.loads(shown)["warnings"]
                      if one["code"] == "machine_label_unreadable"],
                     [("machine_label_unreadable",
                       {"path": f"machines/{OTHER_MACHINE}.toml"})])

# tests/test_cli.py (`output` of `ai_effort_ledger.cli` is imported)
def test_machine_cannot_read_entry_names_the_label_or_the_machine(self) -> None:
    values = {"machine": OTHER_MACHINE, "version": "0.1.1", "entry": "work_item_rule"}
    for language in ("en", "it"):
        with self.subTest(language=language):
            bare = output._with_text(
                {"code": "machine_cannot_read_entry", "values": values}, language)
            labelled = output._with_text(
                {"code": "machine_cannot_read_entry",
                 "values": {**values, "machine_label": "Invented laptop"}}, language)
            self.assertIn(OTHER_MACHINE, bare["message"])
            self.assertIn("Invented laptop", labelled["message"])
            # the JSON keys of a warning do not change with its text
            self.assertEqual((set(bare), set(labelled)), ({"code", "values", "message"},) * 2)
            self.assertEqual(labelled["code"], "machine_cannot_read_entry")
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Warn after the append** (`configuration.md` › Format). `events.py` does not change: `decode_line`
  keeps its states, and `Decoded.known` (T0.16) holds, for an event and for a left-out line, the fields whose value
  passes its `ENCODINGS` check. `newest_writer_versions` lists the segments of each machine, takes the newest by name,
  and reads its lines from the end until one has a `known` that holds `writer_version` (a machine whose newest segment
  holds none reads the one before it), reading `known["writer_version"]`: a broken line has no `known`, a left-out line
  whose `writer_version` has another form has none in `known`, and neither counts; a line of a newer schema version
  counts whether it decodes as `"event"` or is `"left_out"`; a machine with no such line is absent, so it gives no
  warning.
  `_unreadable_by` changes nothing: the true version of such a machine (0.1.3 in the store test) is above the first
  version of every entry, so it gives no warning. `_unreadable_by` compares each version with `first_version(entry)`
  through `version_key`, so a development version comes before the release of its number (`0.1.2.dev0` is named for
  `[[work_item_rule]]`); each machine below it gives one warning with its label (`machine_labels`; `machine_label`
  absent when the store holds none) and the version, in the order of the machine identifiers. `config_add` adds the
  warnings to its outcome after the append, those of the machines and those of `machine_labels`, which `_unreadable_by`
  hands on beside its own (`machine_label_unreadable`, once for each store metadata that the ledger cannot read;
  `command-line.md` › Commands); they change no exit code. The code joins `language` with its text in each language,
  which names `{machine}`, and its variant `machine_cannot_read_entry_with_label` joins `TEXT_VARIANTS` with a text in
  each language that names `{machine_label}`: a warning shows the label, or the identifier when the store holds none.
  `cli/output.py::_text_key` reads the variant for a warning as it does for a stop error, but from its values: the
  variant `<code>_with_label` when `TEXT_VARIANTS` holds it and the values hold `machine_label`; a warning carries no
  `text_key`, so its JSON keys do not change, and a stop error keeps its `text_key`.
  `tests/test_language.py::test_every_text_is_a_code_or_a_variant_of_one` holds both variants in its equality with
  `TEXT_VARIANTS`, checks `set(TEXT_VARIANTS.values()) <= STOP_CODES | WARNING_CODES`, and its docstring says that
  each variant is the second text of a stop code or of a warning code. The test through `config add work-item-rule`
  is here, since T1.4a brings the command before this task.
  Last, the sentence of D21 in `configuration.md` › Format, after the sentence that ends "by its events alone": "The
  newest event of a machine is the last complete line of its newest segment: a broken line does not count and a line of
  a newer schema version counts, because it holds its fields; it is read from the store without the local index; newest
  is latest in the order of appends."
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.** Gate G4 (end of Milestone 4): the owner says whether to push the branch; the six jobs of
  the workflow pass before T5.1.


## Milestone 5 — End of the phase

Gates of this milestone: G5 at T5.4 (a run of the benchmark on a laptop, for criterion 1); G4 after T5.5 (the owner says
whether to push the branch; on yes, the six jobs of the workflow pass before T6.1).

### Task T5.1: `setup`, `cli`, `language` — step 6 shows the plugin and the path of the installed command

**Spec:** `command-line.md` › Setup (the paragraph that starts "From the release that ends Phase 2"), › JSON documents
(`setup`); `ingestion.md` › Frequency (the hook and its option `ledger_command`); `architecture.md` › Release; ADR 0026.

**Covers:** behaviours A2b-44; debt —; criteria C7, P1-9; depends on T0.34; marks —.

**Files:**
- Modify: `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/setup_actions.py`,
  `src/ai_effort_ledger/language.py`, `tests/test_setup.py`, `tests/test_language.py`,
  `tests/fixtures/expected/en/setup_first.txt`, `tests/fixtures/expected/it/setup_first.txt`,
  `tests/fixtures/expected/en/setup_second.txt`, `tests/fixtures/expected/it/setup_second.txt`

**Interfaces:**
- Produces: `setup.PluginCommands(NamedTuple)` with `add_marketplace: str`, `install: str`,
  `executable: str | None`; `setup.plugin_commands(executable: Path | None) -> PluginCommands`, whose `executable` is
  `str(executable)` or `None`; the constants `setup.PLUGIN_NAME`, `setup.MARKETPLACE_NAME`, and
  `setup.MARKETPLACE_SOURCE` of `setup.py`; `SetupResult.plugin: PluginCommands | None = None`, a last field (D13);
  the label keys `plugin_commands` and `installed_command`; the note key `plugin_install`, a fixed text: `language.note`
  keeps its two parameters.
- Uses: `SetupContext.executable` and `Context.executable` (T0.26), `run_setup`, `_text_of`, `label`.

- [ ] **Step 1: Write the failing tests**:

```python
def test_setup_shows_the_plugin_commands(self) -> None:        # tests/test_setup.py, RunSetup
    with support.TemporaryFolder() as base:
        world = build_world(base)
        result = setup.run_setup(options_for(world), build_context(world))
        self.assertEqual(result.plugin, setup.PluginCommands(
            f"claude plugin marketplace add {setup.MARKETPLACE_SOURCE}",
            f"claude plugin install {setup.PLUGIN_NAME}@{setup.MARKETPLACE_NAME}",
            str(EXECUTABLE)))

def test_setup_without_an_absolute_executable_shows_no_path(self) -> None:
    # a context whose executable is None (T0.26 found no absolute path):
    # plugin.executable is None

def test_marketplace_source_pins_no_ref(self) -> None:         # no "#" in MARKETPLACE_SOURCE

def test_plugin_names_are_those_of_the_repository_files(self) -> None:
    # PLUGIN_NAME equals "name" of plugin/.claude-plugin/plugin.json;
    # MARKETPLACE_NAME equals "name" of .claude-plugin/marketplace.json
```

  In `tests/test_language.py`, `test_the_plugin_commands_of_setup_in_both_languages`, on the model of
  `test_the_retention_advice_of_setup_in_both_languages`, holds the two labels and the note in both languages.
  `test_the_retention_advice_of_setup_in_both_languages` (`tests/test_language.py:460`) pins `NOTE_KEYS`: its set
  gains `plugin_install`. In `tests/test_reports_output.py`,
  `MachineOutputTests.test_setup_first_shows_the_created_configuration` and
  `test_setup_second_shows_what_it_changed` read the new lines: edit the four expected text files first, so that the
  two tests fail; their JSON twins do not change.

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Show the plugin in step 6.** `plugin_commands(executable)` builds the two commands of Claude Code in
  their form for a shell, as the dated note of T0.34 records them: `claude plugin marketplace add <MARKETPLACE_SOURCE>`,
  with no tag because the default branch pins the latest release (`architecture.md` › Release), and `claude plugin
  install <PLUGIN_NAME>@<MARKETPLACE_NAME>`; the field `executable` is `str(executable)` when T0.26 found an absolute
  path of the installed command, and `None` when the parameter `executable` is `None`, a case where step 6 already warns
  `installed_command_not_found` (T0.26). `run_setup` returns the value in the last field of `SetupResult`. `_text_of`
  appends after the lines of the scheduled ingestion: the label `plugin_commands`, the two commands, the note
  `plugin_install` (the person runs them; the ledger never writes the settings of Claude Code), and, only when
  `executable` is not `None`, the label `installed_command` with the path, which the person gives to the plugin option
  `ledger_command` when the `PATH` of Claude Code does not hold the command (`command-line.md` › Setup). The JSON
  document of `setup` does not change: its keys are those of `command-line.md` › JSON documents.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Checkpoint.**

### Task T5.1a: `README.md`, tests — the worked example and the samples of the reports

**Spec:** `architecture.md` › Tests ("Report tests: the text and JSON output of the commands, in English and Italian,
against expected files"; the privacy test), › Project structure; `command-line.md` › Output ("A report for a person
(Phase 2), the output of `report timesheet`, `report day`, `report period`, `timesheet show`, and `frozen show`, has
three parts, in this order"; "In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration
errors, and the notes are parts of the document, and the command writes none of them on standard error"), › Form
("`report timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase
2)"); `GLOSSARY.md` › Summary, › Method, › Output format, › Fixture, › Report test; `CLAUDE.md` › Privacy.
**Covers:** behaviours —; debt —; criteria —; depends on T1.15, T1.15a, T1.15b, T1.17, T2.17; marks —.

**Files:**
- Modify: `README.md`, `docs/spec/architecture.md` (› Project structure: its rows `tests` and `docs`)
- Create: `tests/samples.py`, `tests/test_samples.py`, `docs/samples/worked_example/timesheet-show.txt`,
  `docs/samples/worked_example/report-day.{txt,md,html}`,
  `docs/samples/worked_example/report-timesheet.{txt,md,html}`,
  `docs/samples/actual_cost/report-period.{txt,md,html}`,
  `docs/samples/frozen_period_report/frozen-show.{txt,md,html}`
- Modify tests: `tests/support.py` (the builder `_build_worked_example`; `FIXTURE_NAMES`, `FIXTURE_PERIODS`,
  `FIXTURE_SESSIONS`), `tests/test_reports_output.py` (`STORE_EVENTS`, `STORE_STATES`)

**Interfaces:**
- Produces: `Sample(NamedTuple)` with `store: str`, `words: tuple[str, ...]`, and `formats: tuple[str, ...]`, and
  `SAMPLES: tuple[Sample, ...]` (`tests/samples.py`); `outputs_of(sample: Sample) -> dict[str, str]`, which builds the
  store of the sample in a temporary home and runs the words of the sample through `main` in each of its formats;
  `write(root: Path) -> list[Path]`, which writes the file of each format of each sample under `root` and gives their
  paths; `SAMPLE_FOLDER`, the folder `docs/samples/` of the repository; the builder `_build_worked_example` of
  `support._BUILDERS`.
- Uses: `fixture_store`, `normalize`, `run_main`, `TemporaryFolder`, `FIXTURE_DAY_ONE`, `FIXTURE_PERIODS`
  (`tests/support.py`); `cli.main`; the builders of `actual_cost` (T2.17) and of `frozen_period_report` (T1.17).

- [ ] **Step 1: The fixture store `worked_example`.** A new fixture store (`tests/support.py`), on the model of
  `parallel_agents` and `declared_day`, with the scenario of the store and its figures by hand in the docstring of
  `fixture_store`: one day, `FIXTURE_DAY_ONE`, with two sessions at the same hours, `session-alpha` in `alpha` and
  `session-beta` in `beta`, so that the person has a parallel ratio above 1; in `session-alpha`, one permission that
  the person grants a minute after the decision request — a `tool_use` of the assistant and its `tool_result` in a
  `user` record whose `permissionDecision.source` starts with `user` (`claude-code-adapter.md` › Records and events),
  on the model of the fixture `permission_person` —, so that the day holds blocked time; one manual entry in mode
  `additional`, a meeting of one hour for `beta` at an hour with no measured human time, so that no
  `manual_entry_overlap` comes (`metrics.md` › Human time); and one timesheet confirmation that the builder writes
  with `timesheet confirm --set`, each declared value not lower than the human time with manual entries of its
  project, so that the day is a declared day and `report day` warns nothing (`declared_value_below_measured`). Its
  builder `_build_worked_example` joins `_BUILDERS`; its name joins `FIXTURE_NAMES`, with its period in
  `FIXTURE_PERIODS`, its sessions in `FIXTURE_SESSIONS`, and its row in `STORE_EVENTS` and `STORE_STATES`
  (`tests/test_reports_output.py`), as T1.17 adds a store: the tests that loop over `FIXTURE_NAMES` read it as the
  others. Every text is invented (`CLAUDE.md` › Privacy). The task closes issue #3 of the repository: sample reports
  before an install.
- [ ] **Step 2: Write the failing tests**:

```python
# tests/test_samples.py
class SampleTests(unittest.TestCase):
    def test_the_files_of_docs_samples_are_those_that_the_script_writes(self) -> None:
        # samples.write(<a temporary folder>) gives the thirteen paths of samples.SAMPLES; each
        # file equals the file of samples.SAMPLE_FOLDER at the same path below the folder, and
        # docs/samples/ holds no other file

    def test_the_worked_example_of_the_readme_is_the_sample(self) -> None:
        # each fenced block of README.md that follows a line "<!-- sample: <path> -->" equals the
        # file at that path under docs/samples/, which exists
```

```python
# tests/test_reports_output.py (ReportOutputTests)
def test_the_worked_example_holds_parallel_agents_blocked_time_and_a_confirmation(self) -> None:
    # `report day <FIXTURE_DAY_ONE>` on `worked_example`, --json: state "declared"; the
    # parallel_ratio of person above 1; blocked_time of person above 0; no warning
```

- [ ] **Step 3: Run and see them fail.**
- [ ] **Step 4: Write the script `tests/samples.py`.** Its name does not match the `test*.py` pattern of `unittest`,
  as `tests/benchmark.py` (`architecture.md` › Tests): no test runs it as a test. It puts its own folder first in
  `sys.path`, so that `python -I tests/samples.py` imports `support` as the tests do. `outputs_of` builds the store
  of the sample in a temporary home — `support.fixture_store(name, home)`, as a test does —, runs the words of the
  sample through `support.run_main` with `--language en` and, on a reader, with `--format <format>`, and returns the
  output of each format through `support.normalize` with the home as the root: in `text`, the lines of the standard
  error, then the standard output, as a terminal shows a warning with its report; in `markdown` and in `html`, the
  standard output alone, and a standard error that is not empty stops the script (`command-line.md` › Output). A run
  that does not end with exit code 0 stops the script. `SAMPLES` holds five rows: `worked_example` with `timesheet
  show <day>` (`text` alone: the command takes no `--format`), `report day <day>`, and `report timesheet --from <day>
  --to <day>`; `actual_cost` (T2.17) with `report period --from --to` over the period of the store, which holds the
  three cost sources; and `frozen_period_report` (T1.17) with `frozen show <id>` of its frozen `report period`. A
  file is `<store>/<command>.<kind>` under the folder, where `<command>` joins the first two words of the command by
  a dash and `<kind>` is `txt`, `md`, or `html`: thirteen files, in English alone (`CLAUDE.md` › Language and terms:
  documentation is in English). `write(root)` writes them under `root` and gives their paths; `python -I
  tests/samples.py` writes them under `docs/samples/` of the repository and prints the paths. The folder holds no
  file written by hand. The script runs by hand before a release (T6.2 Step 1), and whenever a test of
  `tests/test_samples.py` fails after a change of a text that the task of the change intended.
- [ ] **Step 5: Run the script; read the files before they land.** The implementer reads each of the thirteen files
  against the rule of the three parts, as T1.15a Step 5 does, and against `CLAUDE.md` › Privacy: the text is that of
  the fixture stores, which is invented; no path of a temporary folder, no name of a project of the person, no
  version of `tzdata` (`support.normalize`). A file that breaks the rule is a fault of the text of its command, not
  of the file: the code is corrected, with a test, and the file is written again by the script, then read again; a
  file that breaks the rule never lands. The reviewer of the task reads the files again before the task is accepted.
- [ ] **Step 6: Write the worked example of `README.md`**, in › Use after the paragraph of `report timesheet`: a
  heading "A worked example", two or three sentences that tell the day in the terms of `GLOSSARY.md` — two agents
  at work at the same time, a permission that the person answers, a meeting as a manual entry, and the timesheet
  confirmation, which makes the day a declared day —, then the output of `timesheet show <day>` and that of `report
  day <day>` with its three parts, the summary, the tables, and the method, each as a fenced block that follows a
  line `<!-- sample: <path under docs/samples/> -->`, which `test_the_worked_example_of_the_readme_is_the_sample`
  keeps equal to the file. A last sentence points to `docs/samples/` for `report timesheet`, `report period`, and
  `frozen show`, in text, Markdown, and HTML — a browser prints the HTML to PDF (D40) —,
  made by `python -I tests/samples.py` from the fixture stores, whose text is invented. The table of › Documents
  gains a row for `docs/samples/`. No personal value, no real folder, no internal project name (`CLAUDE.md` ›
  Privacy).
- [ ] **Step 7: One sentence in the specification.** `architecture.md` › Project structure: the row `tests/` names
  `tests/samples.py`, which writes the samples of the reports, and the row `docs/` names `docs/samples/`, the sample
  reports that the script writes from the fixture stores (Phase 2).
- [ ] **Step 8: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 9: Checkpoint.** The report of the task holds, for the owner, the comment in English that closes
  issue #3: the folder, its files, and the command that writes them. The owner closes the issue when the samples are
  on `master`, with the release.

### Task T5.2: `tests` — a fixture store gives each code of Phase 2, in its list and with its exit code

**Spec:** `command-line.md` › JSON documents (the table of Phase 2 and the paragraph after it), › Exit codes;
`configuration.md` › Matching (the work-item rule); `product.md` › Phase 2 (criterion 6); `architecture.md` › Tests
(report tests, fixture stores); ADR 0033.

**Covers:** behaviours A2b-09; debt —; criteria C6; depends on T5.1, T1.1, T1.4b, T1.8, T1.10, T1.14, T2.12, T2.16,
T2.17, T4.2, D31; marks —.

**Files:**
- Create: `tests/test_codes.py`
- Modify: `tests/support.py` (the guard of `fixture_store`; the builders of the fixture stores that no earlier task
  wrote; `FIXTURE_PERIODS`, `FIXTURE_SESSIONS`), `tests/test_reports_output.py` (`STORE_EVENTS`, `STORE_STATES`)

- [ ] **Step 1: Write the test** with the table of the ten codes; each row names the code, the fixture store that
  gives it, the words of the command, the list that holds the code, and the exit code of `command-line.md` › Exit codes:

```python
PHASE_CODES = (
    "cost_source_conflict", "work_item_rule_conflict", "model_without_price",
    "model_without_provider",
    "output_without_cost_source", "billing_period_open", "billing_period_mixed_currency",
    "configuration_entry_unknown", "machine_cannot_read_entry", "imported_cost_unknown",
)
"""The codes of the table of Phase 2 of command-line.md › JSON documents, by hand."""

CODES = (
    # code, fixture store, words of the command, the list that holds it, exit code
    ("cost_source_conflict", "<store of T2.12>", ("report", "period", "--month", "<month>"),
     "configuration_errors", 3),
    ("work_item_rule_conflict", "<store of Step 3>", ("report", "day", "<day>"),
     "configuration_errors", 3),
    ("model_without_price", "<store of T1.10>", ("report", "period", "--month", "<month>"),
     "warnings", 3),
    # ... one row by code, as the table of Step 1 of this task names them
)

class PhaseCodeTests(support.FixtureStores):
    STORES = tuple(store for _, store, *_ in CODES)       # only the stores of the table

    def test_each_code_of_phase_2_is_in_the_table(self) -> None:
        self.assertEqual(sorted(code for code, *_ in CODES), sorted(PHASE_CODES))

    def test_each_code_comes_from_its_fixture_store(self) -> None:
        for code, store, words, held_in, expected in CODES:
            with self.subTest(code=code):
                if words[:2] == ("config", "add"):
                    # `config add` writes into its store: a copy of that store, built afresh
                    with support.TemporaryFolder() as home:
                        context = support.fixture_store(store, home)
                        with contextlib.chdir(home):
                            code_read, out, _ = support.run_main(context, *words, "--json")
                else:
                    with contextlib.chdir(self._homes[store]):
                        code_read, out, _ = support.run_main(
                            self._contexts[store], *words, "--json")
                self.assertEqual(code_read, expected)
                self.assertIn(code, [item["code"] for item in json.loads(out)[held_in]])
```

  The rows, with the task whose case each store holds:

  | Code | Task of the case | Command | List | Exit code |
  |---|---|---|---|---|
  | `cost_source_conflict` | T2.12 | `report period` | `configuration_errors` | 3 |
  | `work_item_rule_conflict` | T1.4b | `report day` | `configuration_errors` | 3 |
  | `model_without_price` | T1.10 | `report period` | `warnings` | 3 |
  | `model_without_provider` | T1.14 | `report period` | `warnings` | 3 |
  | `output_without_cost_source` | T2.12 | `report period` | `warnings` | 0 |
  | `billing_period_open` | T2.17 | `report period` | `warnings` | 0 |
  | `billing_period_mixed_currency` | T2.16 | `report period` | `warnings` | 0 |
  | `configuration_entry_unknown` | T1.1 | `report day` | `warnings` | 0 |
  | `machine_cannot_read_entry` | T4.2 | `config add` | `warnings` | 0 |
  | `imported_cost_unknown` | T2.12 | `report period` | `warnings` | 0 |

- [ ] **Step 2: Run and see it fail**: a store that no builder knows stops the class in `setUpClass`.
- [ ] **Step 3: Give each code its store.** A store that an earlier task of the table already built for its
  own tests is used; a code with no store gets one. Every store of the table is a store of a code, no scenario
  store, so it stays out of `FIXTURE_NAMES`, the names of the scenario stores that every class with the default
  `STORES` of `support.FixtureStores` builds (lines of `HEAD`: `tests/support.py:704, 1405`): two tests of
  `tests/test_reports_output.py` assert, for every name there, no configuration error and exit code 0 of `report day`
  (`tests/test_reports_output.py:281, 598`), which a store of a code need not give. Each store of the table is
  a builder `_build_<name>` in `support._BUILDERS`, and `fixture_store` accepts the name of every builder of
  `_BUILDERS`: its guard reads `_BUILDERS`, no longer `FIXTURE_NAMES` (`tests/support.py:1144`, a line of `HEAD`).
  Each store gains its entry in the four tables that the report tests read by the name of a store: `FIXTURE_PERIODS`
  and `FIXTURE_SESSIONS` (`tests/support.py`), `STORE_EVENTS` and `STORE_STATES` (`tests/test_reports_output.py`);
  written by hand with invented text. Each store gives a provider row and a price row for every model it uses, except
  the two stores whose case is the missing row (`model_without_price`, `model_without_provider`): another of those two
  warnings in a store changes the exit code that its row expects (`command-line.md` › Exit codes). A store whose row
  expects 0 gives no configuration error and no code that makes the figures incomplete (`command-line.md` › Exit
  codes); the rows of one task take a store each when their exit codes differ. The entry of the cost source of type
  `imported` is written by hand in its store, because `config add cost-source` takes no `imported`
  (`configuration.md` › To be confirmed). T1.4b tests `work_item_rule_conflict` in `tests/test_attribution.py` and
  builds no fixture store, so this task builds one: it holds a session on the branch `feat-sample` and two work-item
  rules that match it, neither more specific (`branch = "feat-*"` and `branch = "*-sample"`;
  `configuration.md` › Matching): a configuration error, so exit code 3, and the event keeps no work item from the
  rules. A code that its store does not give is a defect of the module that should give it: the fix goes into the code
  of that module, with a test in its test file; a fix that touches more than one module stops the task for the owner.
- [ ] **Step 4: Run the full suite** and `python -I tests/style.py`. The class sets `STORES` to the stores of the table,
  and the stores of the codes are in no `FIXTURE_NAMES`: the classes with the default `STORES` build and read the names
  of `FIXTURE_NAMES` alone, so none builds them; a class reaches a store of the codes only by naming it in its `STORES`
  or by building a copy with `support.fixture_store`. The three tests of `tests/test_reports_output.py` that loop over
  `support.FIXTURE_NAMES` pass unchanged: `test_each_fixture_store_builds` and `test_states_of_the_fixture_days`, of
  `FixtureStoreTests`, and `test_report_day_classes_add_up_to_the_human_time_of_every_holder`, of `ReportOutputTests`.
- [ ] **Step 5: Checkpoint.**

### Task T5.3: `tests` — report tests of every command and option of Phase 2; the privacy test over schema version 3

**Spec:** `architecture.md` › Tests (report tests: "the text and JSON output of the commands, in English and Italian,
against expected files"; privacy test); `command-line.md` › Commands, › Configuration entries, › Form ("`report
timesheet`, `report day`, `report period`, and `frozen show` take `--format text|markdown|html` (Phase 2)"), › Output
("In the output formats `markdown` and `html` (Phase 2) the warnings, the configuration errors, and the notes are parts
of the document"), › Reports, › Frozen reports, › JSON documents, › Exit codes; `event-schema.md` › Fields, › Encoding;
`product.md` › Phase 1 (criterion 9), › Phase 2 (criteria 2, 4, 5); `GLOSSARY.md` › Output format, › Report test; ADR
0003, ADR 0012, ADR 0023, ADR 0034.
**Covers:** behaviours —; debt Q-56; criteria C2, C4, C5, C9, P1-9; depends on T5.2, T3.2, T2.4a, T2.7a, T1.15b, D28,
D30, D31; marks —. O-5: the rows of `declared add manual-entry --day --duration`, its stops, and `report day` on a day
that holds the entry.

**Files:**
- Create: the expected files, text and JSON, that no earlier task wrote for the rows of Step 1 (the words of the
  command joined by `-`): `tests/fixtures/expected/en/<command>_<store>.txt`,
  `tests/fixtures/expected/en/<command>_<store>.json`, `tests/fixtures/expected/it/<command>_<store>.txt`,
  `tests/fixtures/expected/it/<command>_<store>.json`; and, for a new command,
  `tests/fixtures/expected/en/help_<command>.txt` and `tests/fixtures/expected/it/help_<command>.txt`
- Modify: `tests/test_reports_output.py`, `tests/test_privacy.py`, `tests/support.py` (fixture stores that report
  tests of this task read and no earlier task built)

- [ ] **Step 1: Write the expected files by hand**, text and JSON, English and Italian, with the fixed `now`, `new_uid`,
  and `version` of the fixture stores, for each command and option of Phase 2: only the files that no earlier task wrote
  — the help files of `report period`, `declared add usage`, `report timesheet`, `report day`, and `frozen show` are
  those of T1.12 (changed by T2.19 and by T1.15b for `--format`), T2.4, and T0.0a (changed by T1.15b), the files of
  `config add work-item-rule` those of T1.4a, and the files of Markdown and HTML of the readers those of T1.15b, which
  this task only runs.
  The task writes a builder `_build_<name>` for each row whose task built none; the builder of the row of O-5 gives
  its store `now` 2026-11-24, a measured day, and `config add label-key` first (its commands take `--label`). A
  command that writes into a store runs on a fixture store of its own (`architecture.md` › Tests); `config add` runs
  on a machine that the test prepares, in a world of its own for each run, as `StoreOutputTests._assert_config_add`
  does on `HEAD`:

  | Command and options | Task of the case |
  |---|---|
  | `report period --from --to`, `--week <day>`, `--month <YYYY-MM>`, each on a period that holds declared usage and a subscription; `--by-label <label key>`; `--freeze` with `--note` (then `frozen_id`); a period that stops with `wrong_value` on `--to` (exit 2) | the stores of T1.12–T1.15, T2.17, T2.19, and T5.2 |
  | `report timesheet`, `report day`, `report period`, and `frozen show` with `--format markdown` and with `--format html`, each on the fixture store of T1.15b; `--format` with `--json` stops with `conflicting_arguments` (exit 2), and a value outside the three with `wrong_value` (exit 2): the two stops are those of `tests/test_cli.py` | T1.15b (its files and its tests, which this task only runs) |
  | `report period` with `--first-day-of-week`, and the four commands of Phase 1 that compute figures with it | T1.2 |
  | `frozen list`, `frozen show <id>` of a frozen `report period` (with `differences`), `frozen remove <id>` | T1.17, T1.18 |
  | `declared add annotation --label`, `declared add manual-entry --label`; a key outside the allow-list, and one label key given twice (exit 2) | T2.3 |
  | `declared add usage` with each of its options; `--tokens` without `--model`, `--cost` without `--currency`, and one token category given twice (exit 2) | T2.4 |
  | `declared list <day>` over declared usage; `declared retract <event_uid>` of one | T2.5 |
  | `declared add manual-entry --day --duration` with `--project`, `--label`, and `--note`; a zero `--duration` and one longer than its day (`wrong_value`, exit 2), `--day` without `--duration` (`missing_argument`, exit 2), `--duration` with `--from` (`conflicting_arguments`, exit 2), a `--day` after today (`day_after_today`, exit 1); then `declared list` of its `day` and `report day` of that day, with the note `durations_in_no_activity_class` | T2.4a, T2.5, T2.7a |
  | `config add label-key`, `cost-source` (subscription with a renewal day; metered), `price` (`--token-price`, `--request-price`, `--multiplier`, `--input-length-above`; one key of each given twice, exit 2), `model-provider`; each followed by `config show`, which reads the entry back (criterion 8) | a machine that the test prepares, of its own for each run; the tasks of the cases: T2.2, T2.11, T3.1, T3.2, and T1.4a for `work-item-rule`, whose files this task only runs |
  | `ingest --detach`: the text, and the document with `detached` true and no `sources` | T0.31 |
  | `setup` that warns `installed_command_not_found` and goes on; `schedule create` that stops with it (exit 1) | T0.26 |
  | `schedule show` with `cron_line` where only cron exists | T0.25 |
  | `--help` of `report period`, `declared add usage`, `declared add` (its kinds), and the main help (the commands in the order of `command-line.md` › Commands) | — (no file to write: the help files are those of T0.0a and of the tasks that add the commands) |

- [ ] **Step 2: Write the tests.** One method of `ReportOutputTests` or `WriteOutputTests` by row, through
  `_assert_output` or `_assert_pair`; a row of `HELP_COMMANDS` by new command. `_assert_pair` stays the one place
  that runs a command and compares its output, and gains `code: int = 0`: when `code` is not 0, the run asserts that
  exit code, the JSON run compares its envelope (`error` with its keys) with `<name>.json`, and the text run asserts
  an empty standard output and compares its standard error (the one `error:` line) with `<name>.txt`;
  `_assert_output` passes `code` through. Each row of Step 1 that stops names its exit code (1 or 2), so every row
  of `PHASE_OUTPUTS` keeps its text and JSON files. This task writes no file of Markdown and no file of HTML: the
  option `--format` is covered by the files of T1.15b, which `FORMAT_OUTPUTS` names and the tests of T1.15b of
  `tests/test_reports_output.py` run with `kinds=("md", "html")` of `_assert_pair` (`architecture.md` › Tests: report
  tests of the text and JSON output); the rows of this task that stop write none, since `--format` meets a stop in
  `tests/test_cli.py` alone. A store of a code (T5.2: out of `FIXTURE_NAMES`, a builder of
  `support._BUILDERS`) that a row reads is built by its test through `self._fresh(<name>)`, which this step moves
  from `WriteOutputTests` into `support.FixtureStores` (`tests/support.py`, in Files), so a method of either class
  builds it; no class names it in `STORES`. A test that keeps the table whole:

```python
PHASE_OUTPUTS = ("<command>_<store>", ...)      # the names of Step 1, by hand
FORMAT_OUTPUTS = ("<name of a reader>", ...)    # the names of T1.15b: Markdown and HTML

def test_each_output_of_phase_2_has_its_files(self) -> None:
    for name in PHASE_OUTPUTS:
        for language in ("en", "it"):
            for kind in ("txt", "json"):
                self.assertTrue((EXPECTED / language / f"{name}.{kind}").is_file(), name)
    for name in FORMAT_OUTPUTS:
        for language in ("en", "it"):
            for kind in ("md", "html"):
                self.assertTrue((EXPECTED / language / f"{name}.{kind}").is_file(), name)
```

- [ ] **Step 3: Run; fix the code where a test fails.** An expected file changes only when a computation by hand from
  the definition of the store shows it wrong, or when a sentence of the specification supports it.
- [ ] **Step 4: Extend the privacy test** (`tests/test_privacy.py`). `TestPrivacy.setUpClass` runs
  `config add label-key --key <an invented key>` before its five commands, because they take a label key and the
  allow-list is empty by default; then it also writes, through the commands and with invented text,
  declared usage with a model and a label, an annotation with a label, a manual entry with a label,
  and a manual entry without an interval with a label (ADR 0034). The five tests change nothing: since T0.2,
  `test_store_lines_hold_schema_fields_only` asserts the lowest schema version of the kind of each line and its fields,
  and its fields stay inside `events.FIELDS` and each line still decodes as an event; the tests scan the files and the
  events as before, now over a store that holds the events of schema version 3 and the texts of labels and notes that
  the person wrote.
- [ ] **Step 5: Run the full suite** and `python -I tests/style.py`.
- [ ] **Step 6: Checkpoint.**

### Task T5.4: `tests` — the benchmark of Phase 2: the store of one year and criterion 1

**Spec:** `architecture.md` › Tests (the benchmark); `product.md` › Phase 2 (criterion 1); `metrics.md` › Cost (the
division of the fee of a billing period), › Calendar time; ADR 0013.

**Covers:** behaviours A2c-21; debt —; criteria C1; depends on T5.3, T1.7a, T1.14, T2.17, D11, D23; marks [gate] (G5).

**Files:**
- Create: `tests/test_benchmark.py`
- Modify: `tests/benchmark.py`

**Interfaces:**
- Produces: neither function of the probe: `prepare_store` comes from T1.7a and `write_phase_two_configuration` from
  T1.14, extended by T2.17. The printed result of the script names the two times of criterion 1 — the report of one
  day and `report period --month` — and says that the store holds the configuration of Phase 2.
- Uses: `benchmark.prepare_store(root: Path, days: int, sessions: int, lines: int) -> PreparedStore` and the
  NamedTuple `benchmark.PreparedStore(context, lines, first, last)`, whose `first` and `last` are the first and the
  last instant of the logs, on the clock of `context.now` (T1.7a);
  `benchmark.write_phase_two_configuration(context: cli.Context, first: datetime, last: datetime) -> None` (T1.14;
  T2.17); `_commands(month, period)` and `_period_month(today: date, days: int) -> str` (T1.14), `_timed`, `_month`
  (`tests/benchmark.py`); `cli.main`, `Context`.

- [ ] **Step 1: Write the test** in `tests/test_benchmark.py`, a regression test: the functions that it runs are those
  of T1.7a, T1.14, and T2.17, so it passes before the change of this task. It runs the builders of the script at a tiny
  size, as `_probe` does before its timed commands — `prepare_store`, then `write_phase_two_configuration`, each once
  —, never the timed probe itself, and touches only its temporary folder:

```python
class PhaseTwoStoreTests(unittest.TestCase):
    def test_the_month_of_the_store_divides_the_fee(self) -> None:
        # a regression test: it passes before the change of this task
        with tempfile.TemporaryDirectory(prefix="ai_effort_ledger_benchmark_test_") as name:
            root = Path(name)
            prepared = benchmark.prepare_store(root, 3, 1, 20)      # the builders, at a tiny size
            context = prepared.context
            benchmark.write_phase_two_configuration(context, prepared.first, prepared.last)
            benchmark._timed(["ingest"], context)
            today = context.now.date()
            month = benchmark._commands(
                benchmark._month(today), benchmark._period_month(today, 3))[-1][1]
            _, code, out, _ = benchmark._timed(month, context)
        self.assertEqual(month[:3], ["report", "period", "--month"])
        # the month that the report reads holds the last day of the logs (yesterday)
        self.assertEqual(month[3], f"{today - timedelta(days=1):%Y-%m}")
        self.assertEqual(code, 0)
        document = json.loads(out)
        codes = [warning["code"] for warning in document["warnings"]]
        for code in ("output_without_cost_source", "model_without_price",
                     "model_without_provider"):
            self.assertNotIn(code, codes)
        # one total, not null: the fee of the billing period is divided
        self.assertTrue(document["actual_cost_totals"])
```

- [ ] **Step 2: Run it and see it pass**: a regression test passes before the change of its task.
- [ ] **Step 3: Change the script.** The script holds, from T1.7a, T1.14, and T2.17, what criterion 1 names:
  `prepare_store` builds the store of `<n>` days of invented native logs, with one work item annotated over its whole
  period when `<n>` is more than 30, and with one work-item rule that every session matches (D37);
  `write_phase_two_configuration` writes, with invented values and the provider `provider-a.example`, the provider
  row and the price row of the model of the invented logs as text in the person configuration of the probe (T1.14),
  and only the cost source of type `subscription`, billed by the year, through `cli.main` (T2.17);
  `_commands(month, period)` ends with `report period --month <period>`, the month that `_period_month` gives, and
  takes the last day of the logs (yesterday) for the timesheet and the report of one day (T1.14). This task writes no
  row a second time. The printed result names the two
  times of criterion 1 and says that the store holds the configuration of Phase 2. The store of one year is
  `python -I tests/benchmark.py --days 365` (D23): the same ten sessions a day, so about 3,650,000 lines. The
  module docstring says that no test runs the probe and that `tests/test_benchmark.py` runs its builders at a tiny
  size.
- [ ] **Step 4: Run and see it pass**, then the full suite and `python -I tests/style.py`.
- [ ] **Step 5: Gate G5.** Ask the owner to run `python -I tests/benchmark.py` and `python -I tests/benchmark.py
  --days 365` on a laptop, and to give the seconds. Criterion 1: the report of one day on the store of one year takes
  at most twice the time it takes on the store of 30 days, and `report period --month` on the store of one year takes
  less than 30 seconds. The seconds stay in the session until the dated note of T6.1. A missed target: measure with
  `cProfile`, fix in the module that the measurement names, with a test, and run again. When the month still misses the
  target, stop the task: the owner decides between a fix on a branch and the index format with cost columns that D11
  keeps as the fallback. The task ends here.
- [ ] **Step 6: Checkpoint** after the gate.

### Task T5.5: Acceptance walk of Phase 2

**Spec:** `product.md` › Phase 2 (acceptance criteria; End of the phase), › Phases; `CLAUDE.md` › Documents, › Privacy.

**Covers:** behaviours —; debt Q-60 (the rule of the walk); criteria C1–C7, C9, and C10; depends on T5.4, T5.1a;
marks [gate] G4.

**Files:**
- Modify: `README.md`

- [ ] **Step 0: Ask for the effort.** Recommend `/effort xhigh` to the owner for the acceptance walk, which is the final
  verification pass before the release, and wait for the owner to set it before Step 1. It is the first of the
  exceptions that `## Execution` lists.
- [ ] **Step 1: Walk each of the nine criteria** through the table of `## Execution` of this plan: from the page of the
  criterion, through the pages between, to its tasks and to the tests that they name, as the code and the tests are at
  the end of the phase. For each row, run the named tests and read the page. A criterion is met when each of its
  clauses has a passing test, or, for criterion 1, the seconds that the owner gave at G5. A third outcome beside met
  and gap: a criterion waits for T6.1 or T6.2 when one of its clauses is held only by the dated notes of T6.1 or by
  the hand check of T6.2 (criteria 1, 5, and 7); it goes into a list of its own, which is not the list of the gaps. A
  gap goes into a list for the owner with the page, the task, and the test that is missing; this task resolves none
  (Q-60).
- [ ] **Step 2: Check the `To be confirmed` sections** of the eight files of `docs/spec/`. Every open point of Phase 2
  that waits for no evidence is closed; the open point of the plugin closed after G2, when T0.34 Step 6 deleted its
  item and edited `ingestion.md` and `architecture.md` as the owner ruled; an open point that waits for evidence
  stays open and names its evidence (`product.md` › Phase 2 › End of the phase).
- [ ] **Step 3: Check the divergences** flagged during the phase: each has its dated line in `~/.claude/escalations.md`
  and its item in the `To be confirmed` section of its spec, and no task resolved one. The list goes to the owner with
  the list of Step 1.
- [ ] **Step 4: Update `README.md`**: the plugin of the ledger and the two commands of Claude Code that `setup` shows;
  the GUI launcher on Windows; `report period`, `declared add usage`, the form `declared add manual-entry --day
  --duration` (ADR 0034), and the new entries of `config add`, with `work-item-rule` and the work item that it gives
  from the branch (ADR 0033); in › Use, one sentence on the machines that share a store: update the ledger on every
  machine that shares the store before `config add work-item-rule` and before the first event of schema version 3,
  because a ledger at 0.1.0 or 0.1.1 does not know the entry and stops every command with `configuration_unreadable`
  (exit code 1), and warns `newer_schema_version` (exit code 3) for such an event, and `config add` of 0.1.2 warns
  `machine_cannot_read_entry` for each machine of the store whose newest event is older; the renames of ADR 0032, each
  old name of 0.1.1 beside its new name, and the key given twice that stops (`--set` kept the last value in 0.1.1); in
  › Install, one item for an upgrade on Windows: after the upgrade, run `schedule create --time <time>` once, which
  replaces the entry that runs the console command (ADR 0031); without `--time` the time goes back to
  12:00. The worked example of T5.1a, with its row of the table of › Documents, stays as it is. The version in
  › Install stays until T6.2. No personal value, no real folder, no internal project name (`CLAUDE.md` › Privacy).
- [ ] **Step 5: Run the full suite and `python -I tests/style.py`.**
- [ ] **Step 6: Report the walk to the owner**, in Italian: each criterion with its verdict, the lists of Steps 1 and 3.
- [ ] **Step 7: Checkpoint.** Gate G4 (the last gate of Milestone 5): ask the owner whether to push the branch; on
  yes, push and check that the six jobs of the workflow pass before T6.1.

### Task T5.6: `README.md`, `docs/guide/` — the documentation of the solution for the person who arrives

**Spec:** `product.md` › Objective, › Persons, › Non-goals, › Phases, › Phase 2 (the idea, what the ledger gives, and
what stays out of its figures); `GLOSSARY.md` (each term in its exact words; the words under _Avoid_);
`architecture.md` › Project structure (its row `docs`); `command-line.md` › Commands, › Setup, › Timesheet, ›
Reports, › Frozen reports, › Output; `CLAUDE.md` › Language and terms, › Documents, › Privacy.
**Covers:** behaviours —; debt —; criteria —; depends on T5.1a, T5.5; marks —.

**Files:**
- Modify: `README.md`, `tests/samples.py`, `tests/test_samples.py`, `docs/spec/architecture.md` (› Project
  structure: its row `docs`)
- Modify: `docs/samples/` (the files of the new rows of `SAMPLES`, and the files that the script writes again: Step 3)
- Create: `docs/guide/how-it-works.md`, `docs/guide/workflows.md`
- Create, only when the owner rules a license at Step 6: the file of the license, at the root of the repository

**Interfaces:**
- Produces: no public name of the package; `SAMPLES` (`tests/samples.py`) gains a row by sample that the guide shows
  and the thirteen files of T5.1a do not hold; `tests/test_samples.py` gains the class `DocumentTests` and, in
  `SampleTests`, `test_each_sample_of_the_guide_is_its_file`.
- Uses: `SAMPLES`, `outputs_of`, `write`, `SAMPLE_FOLDER` (`tests/samples.py`); `named_words` (`tests/style.py`).

- [ ] **Step 1: Read the product as it is at T5.5.** Read `README.md` as Step 4 of T5.5 left it, `command-line.md`,
  `product.md`, `GLOSSARY.md`, and the pages that they name. Then fix the list of the workflows of the guide, each
  with its commands — the commands of `command-line.md` and no other: the timesheet of a day (`setup`, the scheduled
  ingestion, `timesheet show today`, `timesheet confirm today`); the report of a period and its output formats
  (`report period`, `report day`, `report timesheet`, `--format`); the declared day (`declared add manual-entry`,
  `timesheet confirm`); the frozen reports (`--freeze`, `frozen list`, `frozen show`, `frozen remove`); the plugin of
  Claude Code (the two commands that step 6 of `setup` shows, the hook, `ingest --detach`); and the removal
  (`schedule remove`, the uninstall, the folders that stay). A command or an option that the page does not name is
  not shown. A sentence of a page that the code contradicts is a divergence: the task flags it and stops there
  (`## Global Constraints`).

- [ ] **Step 2: Write the failing test, then the three documents.** Write `DocumentTests` in `tests/test_samples.py`
  and see it fail: the two pages of the guide do not exist.

```python
class DocumentTests(unittest.TestCase):
    def test_the_documents_use_the_words_of_the_glossary(self) -> None:
        # README.md and the two pages of docs/guide/, outside a code span and a fenced block:
        # no word and no sequence of words that GLOSSARY.md marks _Avoid_, which
        # style.named_words reads as tests/style.py reads them; no line of prose over
        # 120 columns
```

  Then write them in English at the level B2: short sentences in the active voice, the common word, each technical
  term in the words of `GLOSSARY.md` and explained once at its first use, and no word under _Avoid_. Every example is
  invented (`CLAUDE.md` › Privacy): neutral names such as `D:\Work\Product`, no text of a prompt, a response, a tool
  input, or code, and no personal path.
  - `README.md` is the page of arrival, rewritten in this order: what the ledger is (one paragraph); the idea it was
    born from, in the words of `product.md` › Objective; what it gives; how it works, in five sentences and one
    diagram; the quick start (three commands, and what the person sees: a sample); the workflows, one line each with
    a link to its section of the guide; what is not measured (`product.md` › Non-goals, and the work that leaves no
    native log until the person declares it); the documents for going deeper; the status. Each sentence that Step 4
    of T5.5 wrote stays, in the part that holds its subject: the plugin and its two commands, the GUI launcher, the
    commands and entries of Phase 2, the machines that share a store, the renames of ADR 0032, and the upgrade on
    Windows. The worked example of T5.1a stays in the page, with its two samples and their markers. The place of a
    sample is the line `<!-- sample: <path under docs/samples/> -->` and the fenced block that follows it, which
    Step 3 fills. The table of › Documents gains `docs/guide/`. The line of install stays the one place that names
    the address of the repository.
  - `docs/guide/how-it-works.md` holds: the idea; the words that the person meets — the terms of `GLOSSARY.md` that
    the documents use, each in one plain sentence —; the path of a piece of work from the native log to the report,
    as one flowchart; and what is read and where it stays, in the words of the person: the folders of native logs
    that the ledger reads, the store folder, the machine-local data folder, the local index, and what no store holds.
  - `docs/guide/workflows.md` holds one section by workflow, in the order of Step 1, each with its diagram, its exact
    commands, and its output as a sample.
  The documents for going deeper are the specifications, `GLOSSARY.md`, the ADRs, and the notes of research: linked
  from the table of › Documents and never repeated. In `architecture.md` › Project structure, the row `docs/` names
  `docs/guide/`, beside the samples that T5.1a names. See `test_the_documents_use_the_words_of_the_glossary` pass.

- [ ] **Step 3: The samples and their test.** Write the test of the guide, in `SampleTests`, and see it fail: the
  files of the new samples do not exist, and a marker with no fenced block after it fails the test as a block that
  differs.

```python
    def test_each_sample_of_the_guide_is_its_file(self) -> None:
        # each fenced block of the two pages of docs/guide/ that follows a line
        # "<!-- sample: <path> -->" equals the file at that path under docs/samples/, which
        # exists; a marker with no block after it fails as a block that differs
```

  `SAMPLES` gains a row by sample that the guide shows and the thirteen files of T5.1a do not hold, on the model of
  its five rows: a file is `<store>/<command>.<kind>` under `docs/samples/`, as Step 4 of T5.1a says. Run
  `python -I tests/samples.py`; read each new file against the rule of the three parts and against
  `CLAUDE.md` › Privacy, as Step 5 of T5.1a does; put each file into the fenced block that follows its marker; then
  see the tests of `tests/test_samples.py` pass. A command whose output the script cannot produce on a fixture store,
  such as `setup`, is shown as a command alone: nothing shown is typed by hand.

- [ ] **Step 4: The diagrams.** The diagrams are Mermaid inside the Markdown: GitHub draws them in the repository,
  with no dependency and no build (`CLAUDE.md` › Core). One on the page of arrival: how the ledger works, from the
  native logs of the agent tools through the ingestion and the store to the reports and the timesheet. In
  `docs/guide/how-it-works.md`, one flowchart: the path of a piece of work from the native log to the report. In
  `docs/guide/workflows.md`, one diagram by workflow, a flowchart or a sequence diagram. The words of a diagram are
  those of `GLOSSARY.md`, though the test of Step 2 reads no fenced block. A page in HTML or an image in SVG enters
  only where Mermaid cannot say the thing, and a site served by GitHub Pages is a decision of the owner, not of the
  task: the Backlog task of this task names both, for the owner.

- [ ] **Step 5: Three fresh readers.** The clearness of the text is measured as R3 measures a report (Step 6 of
  T1.15): give the three documents to three fresh subagents, one by kind of reader — a person who works with agent
  tools and does not know the ledger, a supervisor, a manager —, each in a new session that reads neither
  `GLOSSARY.md` nor a page of `docs/spec/` nor any other file of the repository: each gets the three files, copied
  under `X\reports\` (`X` is the folder `exec\` of the workspace of the execution, as Step 6 of T1.15 names it; a
  record of the workspace, never tracked), no store and no native log, and seven questions on the text — What is
  the ledger? What idea was it born from, and what is it for? What does it give? How does it work? How is it used?
  Which workflows does it offer, and what does it not measure? Where does one go deeper? —, and answers from the
  documents alone, quoting the words that each answer rests on and writing "the text does not say" where it does
  not. Before they run, write the key: the right answer of each question from the pages. The key, the answers, and
  the verdict on each go into a file under `X\reports\`. A wrong answer changes the text, never a sample; the three
  readers read the changed documents again, and the step ends when each answer is right or when only a change
  against the specifications would make it right: that answer stays in the file and goes to the owner with the
  report of the task. The master launches the three readers, never the writer of the task: each on a light model,
  with the three files and no tool that reads the repository.

- [ ] **Step 6: The panel of the metadata of the repository.** The metadata is prepared for the visibility of the
  owner, and the owner answers in one panel, a question outside a gate that `## Execution` lists among its
  exceptions: the description, at most 350 characters; the topics — lower case, a hyphen between two words —, with
  the candidates `ai`, `timesheet`, `effort-tracking`, `developer-productivity`, `claude-code`, `token-usage`,
  `python`, and `cli`, which are names on GitHub and not terms of the ledger; the badge of the workflow of GitHub
  Actions in `README.md`, by a link that names no address, because the line of install stays the one place that
  names it; a license — no file of license is in the tree, and a public repository without one keeps every right,
  so the owner chooses it, and the file enters with the task when he rules one —; and the image of presentation,
  which the panel proposes and the owner uploads. The description and the topics change the public page of the
  repository: the implementer prepares them, and the owner applies them or says yes to the exact command
  (`gh repo edit`), a command of the network that the owner runs. Then the full suite and `python -I tests/style.py`.

- [ ] **Step 7: Checkpoint, with the comment of the issue.** The report of the task holds, for the owner, the draft
  in English of the comment that closes issue #3 of the repository: what the page of arrival and the guide hold, and
  where the samples are; it names no person besides the owner, and the owner closes the issue with it after the task
  lands. One commit on the branch of the execution, with the documents, the samples, the tests, the row of
  `architecture.md`, and the Backlog task file of the task.

## Milestone 6 — Release 0.1.2

Gates of this milestone: G8 before T6.1 (the squash into `master`, on the word of the owner) and at T6.3 (the tag and
its push); G6 at T6.1; G7 at T6.2. No gate G4: the commits of a release are on `master`, and the owner pushes them.

### Task T6.1: Release steps 1–2 — the tests, the note of the benchmark, the shipped rows of the release

**Spec:** `architecture.md` › Release (steps 1–2), › Tests (the benchmark); `metrics.md` › Cost (the shipped rows and
their date); `product.md` › Phase 2 (criteria 1, 5); ADR 0007, ADR 0028.

**Covers:** behaviours A2c-12; debt —; criteria C1, C5; depends on T5.5, T5.6, D22; marks [gate] (G8 at Step 0, G6).

**Files:**
- Modify: `src/ai_effort_ledger/cost/shipped.py` (T1.11), `tests/test_cost.py` when a test reads the rows of the
  release
- Create: `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`, `docs/research/shipped-rows-v0.1.2-<YYYY-MM>.md`

- [ ] **Step 0: Gate G8.** The squash of the branch of the execution into `master` is the owner's (`## Global
  Constraints`). The task runs on `master` after the squash, and waits here until the owner says that the squash is
  done.
- [ ] **Step 1: Run the tests**: the full suite, `python -I tests/style.py`, and the workflow on the squash commit; ask
  the owner to push `master`, and wait: the six jobs of the workflow run on the push.
- [ ] **Step 2: Gate G6.** The owner gives the dated note of the shipped prices, from primary sources, and the rows that
  ship (D22). The controller prepares the note from the price pages of Anthropic and of Z.ai, read on the day of the
  release: the models of each provider with the price of each token category and of each request type, the multiplier of
  each value of each price factor (for Anthropic also `inference_geo` `not_available`, which takes the multiplier of
  `global`), the date of the read or the earlier date that a page states, and the provider identifiers `anthropic.com`
  and `z.ai`. The ledger itself reads no page (`product.md` › Non-goals).
- [ ] **Step 3: Write the shipped rows** in `cost` from the note, each valid from its date. The tests of T1.11 that
  read the shipped rows of the module pass on them; when T1.11 wrote no test that reads the rows themselves, add one
  to `tests/test_cost.py` on the shape of every row: a provider identifier in lower case, a currency of three capital
  letters, a date, and one price at least. A row that fails is corrected from the note. Then the full suite and
  `python -I tests/style.py`.
- [ ] **Step 4: Run the benchmark on a laptop** and write `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`: the seconds
  of the five commands on the store of 30 days and on the store of one year, and the processor. The owner runs
  `python -I tests/benchmark.py` and `python -I tests/benchmark.py --days 365` on the code of the release — the squash
  commit on `master` with the rows of Step 3 —; the seconds of G5 are not reused, because the note of a release holds
  the run of that release (`architecture.md` › Release, step 2). The targets are those of criterion 1 and of criterion
  10 of Phase 1. A missed target stops the release (T6.2–T6.4): the owner decides between a fix on a branch and a
  ruling that accepts the seconds of the note. The step is the second stop of gate G6.
- [ ] **Step 5: Checkpoint**: the one commit of T6.1 on `master`, with the shipped rows of Step 3, the two notes of
  Step 4, and the Backlog task file of the task.

### Task T6.2: Release step 3 — the version 0.1.2, the check on the machine, the check of criterion 7 by hand

**Spec:** `architecture.md` › Release (steps 3 and 4), › Runtime (a version with a development mark), › Project
structure; `command-line.md` › Setup, › Commands (`ingest` with `--detach`); `product.md` › Phase 2 (criterion 7);
`hidden-window-2026-12.md` › 9; ADR 0026; ADR 0032 › Consequences and ADR 0033 (the notes of release 0.1.2);
`ingestion.md` › Store (a Linux environment; O-2).

**Covers:** behaviours A2c-36; debt —; criteria C7; depends on T6.1, T0.0b, T0.4, T0.34, T5.1a, D28, D30, D31, D36;
marks [gate] (G7). O-2: Step 2 repeats with the release the check of the two systems on one store folder.

**Files:**
- Modify: `pyproject.toml`, `plugin/.claude-plugin/plugin.json` (the `version`), `README.md` (› Install),
  `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`, `docs/spec/architecture.md` (› Release, step 4: the sentence of
  D36), and only when a clause of Step 2 fails, `docs/spec/ingestion.md` (› To be confirmed; T0.0b Step 6)
- Modify, only when one changes in Step 1: `docs/samples/` (the files that the script of the samples writes again;
  T5.1a)
- Create, or update when T0.0b wrote it in the same month: only when a clause of Step 2 fails,
  `docs/research/wsl-store-folder-check-<YYYY-MM>.md` (T0.0b Step 6)

- [ ] **Step 1: Set the release version** `0.1.2`, without the development mark, in `pyproject.toml`, in the `version`
  of `plugin/.claude-plugin/plugin.json`, and in each version of `README.md` › Install — the sentence and the two
  commands —; the sentence on the first release, `v0.1.0`, does not change. Run `uv pip install -e .` in `.venv`, then
  `tests/test_package.py`, `tests/test_plugin.py`, the full suite, and `python -I tests/style.py`. Then run
  `python -I tests/samples.py` by hand (T5.1a): the files of `docs/samples/` are written again on the code of the
  release, and the samples that a person reads before the install are those of the release; a file that changes shows
  a text that the samples did not show, and it is read again against the rule of the three parts before it lands, in
  the commit of Step 6.
- [ ] **Step 2: Prepare the commands of the owner and run the check of the two systems on one store folder.** A check
  on the computer of the owner has two runners (`## Execution`): the implementer builds the world in temporary homes,
  runs every step that needs none of the three that the owner runs, reads the stores, and puts the world back; the
  owner runs, at the gate, the commands of release step 3 (they change the store and the scheduled entry of the
  machine of the owner: `architecture.md` › Release, step 3), the install of Claude Code in the distribution (a
  command of the network) and the two sessions of Claude Code, each from a file of commands that the implementer
  prepares, every command able to run as it is written, and gives each yes or no of the list. The check of release
  step 3 runs on the machine of the owner as the specification defines it, apart from the temporary home of Step 3:
  it is the one check of the plan that changes the store and the scheduled entry of the person, for minutes, and
  puts them back. The implementer prepares one file of commands for the owner, to run on the laptop: the file holds
  every command that the owner runs at the gate — the commands of release step 3; the install of Claude Code in
  the distribution when the put-back of T0.34 Step 4 removed it; and the two sessions of Step 3 —, and the owner
  runs them at Step 3. The commands of release step 3 are: install the version; on a temporary store over the
  real folders of native logs, `ingest` finds new events; with `setup --schedule yes` and `--time` a few minutes
  ahead, `schedule show` names the entry of the scheduled ingestion, and the ingestion runs at its time; then
  put the machine back as it was (`setup --store <the store folder of the person>`, with the schedule as it was,
  or `schedule remove`), and delete the temporary store folder by hand. On Windows the check also covers the
  GUI launcher (D3): `ai-effort-ledgerw` is beside the command in the folder of the tool, `schedule show` names
  it in the command of the entry, and the ingestion at its time opens no window. The implementer runs the check
  of the two systems on one store folder again with the release (O-2), from its own shell as T0.0b: the world of
  T0.0b Step 3 with the wheel of the release version of Step 1 and no `AI_EFFORT_LEDGER_DEVELOPMENT`, each command
  into the distribution through the `env` form of T0.0b Step 3 without that variable; the native logs are written
  again as T0.0b Step 3 says. It runs the eight clauses of T0.0b Step 4, where clause (1) reads: `version` in the
  environment shows `0.1.2`. The environment stays for the session of Step 3 and is put back after it: the put-back
  of T0.0b Step 5 runs at the end of Step 3, and the clause of T0.34 Step 3 (the copy of `ingest --detach` outlives
  the session of Claude Code that started it), which needs that session, is checked there. A clause that fails is
  flagged as T0.0b Step 6 says and stops the release for the owner: the first stop of gate G7.
- [ ] **Step 3: Gate G7.** The owner runs the commands of the file of Step 2, as each is written: the
  commands of release step 3, then the check of criterion 7 by hand, in two sessions of Claude Code,
  one on the host and one in the Linux environment; the install of Claude Code in the distribution, when
  the put-back of T0.34 Step 4 removed it, comes before the session of the environment. The implementer
  builds the world of the check before the owner runs, reads the stores when the sessions ended, and puts
  the world back. The world is the whole world of T0.34 Step 2 (D8), with the release version of Step 1 in place of
  the version with the development mark. On the host, the shell of every command of the check and the shell that
  starts Claude Code carry the temporary home of T0.34 Step 3 as its note records it: `USERPROFILE`, `LOCALAPPDATA`,
  and `APPDATA` set to new folders under one temporary folder, as T0.0b Step 3 does on each system, or, when Claude
  Code did not start under a temporary `USERPROFILE`, the real `USERPROFILE` with the temporary `LOCALAPPDATA` and
  `APPDATA` (D8); the `setup` writes its machine configuration into the
  machine-local folder of that home: no file of the person changes, so no copy of the machine configuration file
  (`machine.toml`, `architecture.md` › Files of a machine) is made, and none is restored. A temporary configuration
  folder of Claude Code (`CLAUDE_CONFIG_DIR` set to a new empty folder `<temp>`); a temporary store made by
  `setup --store <temporary store> --schedule no --native-logs claude-code=<temp>/projects`, which records the folder
  of the session whether or not it exists yet. The person configuration of the temporary store takes a short settle
  time: the single value `settle_time` (`configuration.md` › Format), such as `"1min"`, in place of the default
  `"4h"`. The line `settle_time = "1min"` stands at the top of the person configuration, before its first table.
  The plugin comes from the working tree with no marketplace. Claude Code starts from a shell whose `PATH` puts the
  folder of the scripts of the `.venv` first, and `ai-effort-ledger version` in that shell shows `0.1.2`, the release
  version of Step 1, before the session, so the session calls the release version and no other install. One session
  starts with `claude --plugin-dir <folder>`, where `<folder>` is the folder `plugin/` of the working tree, and the
  plugin loads from that folder for that session (`claude-code-plugin-2026-11.md` › 2). At the end of the session, the
  store holds the complete events of the session with no scheduled ingestion, and the hook returns before the ingestion
  ends. After the settle time, a plain `ingest`: the count of events of the session grows, because an event that was not
  complete yet, such as the last response, enters at the first ingestion after the settle time (the third clause).
  In the Linux environment, the session is that of T0.34 Step 3 in the distribution, on the world of Step 2 that
  stays for it, and it takes the route of the host, the plugin from the working tree with no marketplace (T0.34, the
  test install, keeps that of the marketplace: `GLOSSARY.md` › Test install). The session starts with
  `claude --plugin-dir /mnt/<drive>/<tree>/plugin`, where `/mnt/<drive>` is the folder where the environment mounts
  the drive of the host and `<tree>` is the working tree on it (`ingestion.md` › Store). Claude Code is installed in
  the distribution as T0.34 Step 3 says: by the owner, at the version of the host, a command of the network. Each
  command into the distribution has the `env` form of T0.0b Step 3 with the two additions of T0.34 Step 3
  (`CLAUDE_CONFIG_DIR=<wsl-home>/claude` and a `PATH` in full), without the development variable;
  `ai-effort-ledger version` in that shell shows `0.1.2` before the session, so the session calls the release version
  and no other install. Record, as yes or no: after that session ended, the `last_detached.json` of the machine-local
  data folder of the environment holds `detached: true`, then the document of the copy with the new events, so the
  copy of `ingest --detach` outlived the session of Claude Code that started it. UNVERIFIED, and no note
  holds it, until this step runs it for the first time: that `--plugin-dir` loads from a `/mnt/<drive>`
  path in a Linux environment (T0.34 Step 3 keeps the route of the marketplace). When the plugin does not
  load there, the session takes the route that gate G2 confirmed, as T0.34 Step 3 says: the plugin from
  the marketplace, installed with `--config ledger_command=<the absolute path of the command>`; the two
  `claude plugin` commands of that route are in the file of Step 2 too, run only in that case, and the
  note of Step 4 records the route that held. The load of `--plugin-dir` is no clause of this step: when it
  fails, nothing stops the release for it. After G2, each session takes the plugin option `ledger_command`
  as `ingestion.md` then says. A clause of this step that fails stops the release for the owner. Then
  the put-back by the implementer: no `setup` of the person runs; the temporary homes (the host, the environment), the
  temporary store and the temporary configuration folder are deleted, as the put-backs of T0.34 Step 4 and of T0.0b
  Step 5 say. The check reads counts of events of the session alone: the temporary store holds the test session alone,
  because its machine configuration, the one in the temporary home, lists one folder of native logs; the scheduled
  ingestion of the person, which reads its own machine configuration (`platform/scheduler.py:168, 281, 308`), writes
  nothing into the temporary store and reads no test session. No text of the session leaves the machine
  (`CLAUDE.md` › Privacy).
- [ ] **Step 4: Record in the note of step 2** (the benchmark note) that the checks held, on which operating systems,
  that the check of the two systems on one store folder held with the release (Step 2), that the count of events of
  the session grew at the plain `ingest` of Step 3, and that, in the Linux environment, the copy
  of `ingest --detach` outlived the session of Claude Code that started it (Step 3), and the
  route of the plugin that held there, without their numbers. No commit here: the checkpoint
  of Step 6 is the one commit of T6.2.
- [ ] **Step 5: Write the notes of release 0.1.2** for the owner (ADR 0032 › Consequences: "the README and the notes of
  release 0.1.2 list each rename"). They list: each rename of ADR 0032, the name of 0.1.1 beside the name of 0.1.2 —
  `annotate` → `declared add annotation`, `entry add` → `declared add manual-entry`, `entries <day>` → `declared list
  <day>`, `retract <event_uid>` → `declared retract <event_uid>`, `timesheet <day>` → `timesheet show <day>` —, that an
  old name stops with exit code 2 and has no alias, and that `report timesheet`, `report day`, `ingest`, and the
  scheduler entries keep their names; the new kind `declared add usage`, and the form `declared add manual-entry --day
  --duration` (ADR 0034); that a repeatable option that gives one key twice stops with `wrong_value` (`--set` of 0.1.1
  kept the last value); the new entry `[[work_item_rule]]` (`config add work-item-rule`, ADR 0033), which 0.1.0 and
  0.1.1 cannot read;
  that the ledger is updated on every machine that shares the store before `config add work-item-rule` and before the
  first event of schema version 3: a ledger at 0.1.0 or 0.1.1 does not know the entry and stops every command with
  `configuration_unreadable` (exit code 1), and warns `newer_schema_version` (exit code 3) for such an event, and
  `config add` of 0.1.2 warns `machine_cannot_read_entry` for each machine of the store whose newest event is older;
  the other commands and entries of Phase 2 that T5.5 Step 4 lists in `README.md`; that `docs/samples/` holds sample
  reports before an install, in text, Markdown, and HTML, made from the fixture stores (T5.1a); and, on
  Windows, after the upgrade, run `schedule create --time <time>` once: it replaces the entry that runs the console
  command (ADR 0031), and without `--time` the time goes back to 12:00. Invented names only (`CLAUDE.md` › Privacy).
- [ ] **Step 5a: Write the sentence of D36** in `architecture.md` › Release, step 4, which names the tag and no notes:
  the notes of a release are the body of its annotated tag, whose subject names the version; the plan of a phase
  prepares the notes, and the person publishes them with the tag. The text of Step 5 goes in a file outside the
  repository, and the owner places it in the tag at T6.3.
- [ ] **Step 6: Checkpoint**: `python -I tests/style.py` again after Step 5a, then the one commit of T6.2 on `master`
  — the version of Step 1, the files of `docs/samples/` that Step 1 changed, the note of Step 4, the sentence of D36
  of Step 5a, and the Backlog task file of the task —, which T6.3 tags.

### Task T6.3: Release steps 4–5 — the tag `v0.1.2`, the next version `0.1.3.dev0`

**Spec:** `architecture.md` › Release (steps 4–5), › Runtime (versions); `pyproject.toml`.

**Covers:** behaviours —; debt —; criteria —; depends on T6.2; marks [gate] (G8).

**Files:**
- Modify: `pyproject.toml`, `plugin/.claude-plugin/plugin.json` (the `version`)

- [ ] **Step 1: Gate G8.** The owner pushes the commit of T6.2 on `master`; read the workflow on GitHub: its six jobs
  pass on the release commit. Then the owner tags that commit `v0.1.2`, with the notes of T6.2 Step 5, and pushes the
  tag.
- [ ] **Step 2: Tell the owner** that an install pinned to a tag moves only with a second install:
  `uv tool install git+<repository URL>@v0.1.2`, or `pipx install git+<repository URL>@v0.1.2`; `uv tool upgrade`
  does not move it.
- [ ] **Step 3: Set the next version** `0.1.3.dev0` in `pyproject.toml` and in the `version` of
  `plugin/.claude-plugin/plugin.json`; `README.md` › Install keeps `v0.1.2`. Run `uv pip install -e .` in `.venv`,
  then `tests/test_package.py` and the full suite.
- [ ] **Step 4: Checkpoint**: the one commit of T6.3 on `master`, with the next version of Step 3 and the Backlog
  task file of the task; the owner pushes it with the commit of T6.4 (T6.4 Step 3).

### Task T6.4: Release step 6 — the pin of the plugin moves to the tag

**Spec:** `architecture.md` › Release (step 6), › Project structure; `ingestion.md` (its body: what T0.34 Step 6
wrote there after G2, as the owner ruled, in place of the open item of the plugin — the `git-subdir` source pinned
with `ref` and `sha`).

**Covers:** behaviours A2c-37; debt —; criteria C7; depends on T6.3, D7; marks —.

**Files:**
- Modify: `.claude-plugin/marketplace.json`

- [ ] **Step 1: Move the pin** in `.claude-plugin/marketplace.json`: `ref` to the tag `v0.1.2`, and `sha` to the full
  hash of the commit that the tag names — the commit of T6.2, which `git rev-parse v0.1.2^{commit}` gives, never the
  commit of the next version. The plugin entry stays a `git-subdir` source of `plugin/`, as the test install of T0.34
  confirmed it.
- [ ] **Step 2: Run the tests that read the plugin files** (those of T0.33) and `python -I tests/style.py`;
  `tests/test_plugin.py` is one of them. Its rule holds here and on the release commit of T6.2: `ref` is the branch of
  the execution, or the tag of a release not above the version of `pyproject.toml`; `sha` is a full hash.
- [ ] **Step 3: Checkpoint**: the one commit of T6.4 on `master`, with the pin of Step 1 and the Backlog task file
  of the task; ask the owner to push `master` (the commits of T6.3 and T6.4), and wait: the six jobs of the workflow
  pass.
- [ ] **Step 4: Ask the owner, in one panel with the exact list**, whether to delete the branches that the squash
  merged, local and remote, and any worktree of them (`feat-phase-2-implementation`). On yes, the implementer deletes
  the local branch and its worktrees; the owner deletes the remote branch, because a command of the network of git is
  never the act of an implementer. The step comes after
  Step 3: until that commit, `master` pins `ref` to the branch and `sha` to its commit, and the deletion of the branch
  leaves that commit unreachable.

## Tests by task

The tests of each task by name, made from the tasks above: the test files of its Files block, and the test
functions of its code blocks. A task of process has none. "none in a code block" marks a task whose tests
the text describes only.

| Task | Test files | Tests |
|---|---|---|
| T0.0 | — | none in a code block |
| T0.0a | `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/test_store_machines.py` | `test_the_help_lists_the_commands_in_the_order_of_the_table`, `test_an_old_name_is_an_unknown_name`, `test_a_project_given_twice_in_set` |
| T0.0b | `tests/test_store_machines.py` | `test_two_machines_on_one_store_folder_read_whole_what_the_other_wrote` |
| T0.1 | `tests/test_events.py` | `test_event_uid_that_is_not_text_is_broken`, `test_instant_that_the_calendar_does_not_hold_is_broken`, `test_an_entry_without_duration_is_broken`, `test_a_purged_session_without_tool_or_session_id_is_broken` |
| T0.2 | `tests/test_events.py`, `tests/test_adapter_claude_code.py`, `tests/test_privacy.py`, `tests/test_reports_output.py` | `test_lowest_version_follows_the_fields`, `test_each_event_takes_its_lowest_schema_version` |
| T0.3 | `tests/test_platform.py` | `test_ioreg_output_with_a_byte_outside_the_code_page_degrades` |
| T0.4 | `tests/test_platform.py`, `tests/test_package.py`, `tests/test_cli.py` | `test_windows_entry_runs_the_gui_launcher_beside_the_program`, `test_main_writes_nothing_and_gives_its_exit_code`, `test_the_running_context_asks_nothing_without_a_standard_input`, `test_gui_script_runs_main` |
| T0.5 | `tests/test_repository.py` | `test_every_worktree_takes_the_root_of_the_common_head`, `test_variable_on_the_line_of_its_header_is_read`, `test_value_on_the_line_of_its_header_is_read_the_git_way`, `test_bracket_inside_a_value_is_no_header`, `test_config_that_starts_with_a_byte_order_mark_is_read`, `test_each_pack_is_read_once_by_walk` |
| T0.6 | `tests/test_language.py` | `test_two_italian_texts_use_the_glossary_terms` |
| T0.7 | `tests/test_configuration.py`, `tests/test_cli.py` | `test_a_category_outside_the_eight_is_unreadable`, `test_a_relative_folder_in_a_rule_is_unreadable`, `test_a_to_before_its_from_is_unreadable`, `test_config_add_refuses_a_relative_folder_and_a_reversed_range` |
| T0.8 | `tests/test_configuration.py`, `tests/test_days.py`, `tests/test_cli.py` | `test_append_refuses_a_start_the_list_holds`, `test_config_add_twice_with_one_start_stops`, `test_config_show_reads_the_person_file_once`, `test_each_entry_that_config_add_writes_reads_back` |
| T0.9 | `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_cli.py`, `tests/test_language.py` | `test_two_launch_folders_with_the_same_events_give_one_event_by_key`, `test_copies_that_differ_keep_the_events_of_both`, `test_a_copy_that_holds_the_other_warns_nothing`, `test_the_names_of_the_launch_folders_decide_nothing`, `test_two_projects_folders_of_claude_desktop_are_two_folders`, `test_a_made_identifier_after_the_difference_can_count_twice`, `test_two_events_under_one_made_identifier_make_the_copies_differ`, `test_three_copies_give_one_warning_by_pair`, `test_a_copy_stopped_in_a_response_gives_place_to_the_whole_copy`, `test_a_whole_response_beside_its_stopped_copy_warns_nothing`, `test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other`, `test_two_different_events_with_the_same_records_make_the_copies_differ`, `test_one_selected_copy_selects_every_copy_of_its_session`, `test_one_copy_changes_nothing`, `test_two_launch_folders_with_the_same_events`, `test_the_copy_that_gains_events_holds_the_other`, `test_two_launch_folders_that_differ`, `test_copies_that_gain_events_of_their_own`, `test_two_recorded_folders_count_for_the_folder_of_each_copy`, `test_two_recorded_folders_that_differ`, `test_a_copy_stopped_in_a_response_gives_the_whole_response`, `test_a_copy_stopped_while_a_subagent_runs_is_behind_the_other`, `test_two_different_events_with_the_same_records_differ`, `test_two_projects_folders_of_claude_desktop_count_for_the_recorded_folder`, `test_the_active_copy_holds_back_the_events_of_the_session`, `test_the_response_of_the_copy_with_more_lines_is_complete_by_that_copy`, `test_a_made_identifier_is_complete_by_the_file_of_its_own_copy`, `test_a_reading_without_copies_counts_for_the_first_copy`, `test_the_two_warnings_of_one_session_identifier_give_their_exit_codes`, `test_ingest_of_one_session_in_two_recorded_folders_exits_0`, `test_ingest_of_copies_that_differ_exits_3`, `test_ingest_of_a_stopped_copy_beside_its_whole_copy_exits_0`, `test_two_texts_of_one_session_identifier_use_the_glossary_terms` |
| T0.10 | `tests/test_adapter_claude_code.py` | `test_invalid_records_are_merged_by_line_and_capped_by_file` |
| T0.11 | `tests/test_adapter_claude_code.py` | `test_desktop_limit_is_the_shortest_value_above_zero`, `test_tool_result_with_an_interruption_text_gives_no_interruption` |
| T0.12 | `tests/test_adapter_claude_code.py`, `tests/test_metrics.py`, `tests/test_scenarios.py` | `test_a_record_without_invocation_takes_the_last_one_shown` |
| T0.13 | `tests/test_index.py` | `test_the_queries_of_a_period_read_the_indexes`, `test_a_scan_that_names_no_key_reads_the_table` |
| T0.13a | `tests/test_cli.py`, `tests/test_attribution.py`, `tests/test_index.py` | `test_shown_identifiers_by_the_last_part_or_the_last_parts_of_the_path`, `test_repository_identities_come_through_the_index_on_the_identity`, `test_a_purged_copy_gives_no_repository_identity`, `test_project_takes_the_name_that_a_report_shows`, `test_a_shown_name_of_two_projects_stops_with_ambiguous_name`, `test_a_value_that_nothing_resolves_stays_as_typed`, `test_the_name_of_an_entry_wins_over_a_shown_name`, `test_an_older_file_gains_the_index_on_the_identity` |
| T0.14 | `tests/test_index.py` | `test_confirmations_of_many_days_reads_in_chunks` |
| T0.15 | `tests/test_ingestion.py` | `test_held_back_events_enter_at_the_first_ingestion_after_the_settle_time` |
| T0.16 | `tests/test_events.py`, `tests/test_selection.py`, `tests/test_index.py` | `test_a_left_out_line_keeps_the_fields_it_shows_in_known`, `test_a_newer_line_far_from_the_report_gives_no_warning`, `test_a_period_with_no_session_reads_no_newer_line`, `test_a_newer_line_read_at_any_instant_or_in_the_margin_warns`, `test_a_left_out_line_keeps_its_columns` |
| T0.18 | `tests/test_attribution.py` | `test_an_additional_entry_that_loses_to_another_entry_warns`, `test_an_additional_entry_that_loses_twice_warns_once` |
| T0.19 | `tests/test_declared.py` | `test_the_comparison_sums_the_values_that_the_report_shows` |
| T0.20 | `tests/test_reports.py` | `test_the_measures_take_the_seconds_that_the_timesheet_shows` |
| T0.21 | `tests/test_declared.py`, `tests/test_reports.py`, `tests/test_reports_output.py` | `test_the_documents_hold_the_totals_of_the_day` |
| T0.22 | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_store_machines.py` | `test_a_declared_day_holds_the_declared_value_of_each_holder` |
| T0.23 | `tests/test_reports.py`, `tests/test_frozen_files.py`, `tests/test_reports_output.py` | `test_differences_locate_the_project_of_a_work_item`, `test_a_frozen_work_item_without_project_matches_by_identifier`, `test_changed_shows_the_version_and_leaves_out_the_language`, `test_the_declared_value_of_each_holder_of_a_day_differs`, `test_a_day_declared_after_the_freeze_gives_its_declared_values_with_now_alone`, `test_a_day_measured_after_the_freeze_keeps_the_frozen_declared_values`, `test_a_frozen_day_of_an_earlier_version_gives_no_row_of_the_declared_value`, `test_a_project_declared_after_the_freeze_gives_its_declared_value_with_now_alone`, `test_an_entry_keeps_its_declared_value_on_a_day_declared_after_the_freeze`, `test_a_frozen_work_item_without_project_is_read` |
| T0.24 | `tests/test_reports.py`, `tests/test_frozen_files.py` | `test_shows_use_the_separator_of_the_language` |
| T0.25 | `tests/test_platform.py`, `tests/test_setup.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | `test_carries_percent_after_an_even_run_of_backslashes` |
| T0.26 | `tests/test_cli.py`, `tests/test_setup.py`, `tests/test_language.py` | `test_schedule_create_stops_when_no_absolute_path_exists`, `test_schedule_show_stops_where_only_cron_exists_and_no_absolute_path_exists`, `test_setup_where_only_cron_exists_and_no_absolute_path_exists_warns` |
| T0.27 | `tests/test_reports_output.py` | `test_config_add_of_a_project`, `test_config_add_of_a_work_item`, `test_config_add_of_a_category_rule` |
| T0.28 | `tests/test_reports_output.py` | `test_report_timesheet_of_a_retracted_day`, `test_report_day_of_a_retracted_day` |
| T0.29 | `tests/test_adapter_claude_code.py` | none in a code block |
| T0.30 | `tests/test_platform_detached.py` | `test_a_detached_copy_runs_without_its_caller`, `test_a_start_the_system_refuses_fails_with_the_error`, `test_a_refused_breakaway_starts_again_without_the_flag`, `test_a_second_refusal_is_detach_failed` |
| T0.31 | `tests/test_cli.py`, `tests/test_language.py`, `tests/test_reports_output.py`, `tests/test_platform_detached.py` | `test_ingest_detach_starts_the_copy_and_returns`, `test_ingest_detach_starts_the_gui_launcher_on_windows_beside_the_executable`, `test_ingest_detach_starts_the_executable_on_windows_with_no_gui_launcher`, `test_ingest_detach_starts_the_executable_on_macos_and_linux`, `test_ingest_detach_gives_the_copy_the_store_folder_resolved`, `test_ingest_detach_writes_last_detached_for_the_run_and_its_copy`, `test_ingest_detach_needs_setup_and_a_release_version`, `test_ingest_detach_refused_start_is_detach_failed`, `test_ingest_detach_without_absolute_path_stops_and_starts_no_copy`, `test_ingest_detach_copy_writes_its_document_to_the_file`, `test_ingest_detach_returns_before_the_copy_ends` |
| T0.32 | `tests/test_ingestion_detach.py` | `test_the_copy_waits_for_the_lock_of_a_scheduled_ingestion` |
| T0.33 | `tests/test_plugin.py` | `test_the_hook_runs_ingest_detach_in_exec_form`, `test_the_marketplace_pins_the_plugin_to_a_commit` |
| T0.34 | — | none in a code block |
| T0.35 | — | none in a code block |
| T0.36 | — | none in a code block |
| T0.37 | — | none in a code block |
| T0.38 | `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_privacy.py` | `test_turn_origin_without_origin_gives_the_event_of_the_ruling`, `test_each_ruled_record_type_gives_what_the_ruling_says`, `test_answer_of_a_question_gives_one_decision`, `test_turn_origin_of_a_record_with_a_result_gives_its_notification`, `test_unknown_turn_origin_of_a_record_with_a_result_warns`, `test_unknown_structure_of_origin_warns_on_a_record_with_a_result`, `test_is_meta_keeps_the_notification_of_a_machine_origin`, `test_context_copy_of_a_subagent_keeps_the_main_copy`, `test_copy_that_names_its_own_file_stays`, `test_copies_differing_only_where_no_event_reads_do_not_warn`, `test_event_fields_are_the_fields_the_adapter_reads`, `test_copy_of_a_response_line_gives_its_usage`, `test_copy_of_a_response_line_gives_a_price_factor`, `test_price_factor_of_copies_follows_the_order_of_the_files`, `test_copy_of_a_response_that_comes_before_its_row_gives_its_usage`, `test_a_result_of_two_calls_links_the_subagent_to_the_first_call`, `test_a_field_that_one_copy_lacks_makes_the_copies_differ`, `test_a_later_copy_of_a_response_line_does_not_change_the_stored_response`, `test_the_copy_of_a_response_line_counts_for_the_response`, `test_the_copy_of_a_line_of_a_response_without_an_id_counts_for_it` |
| T1.1 | `tests/test_configuration.py`, `tests/test_language.py`, `tests/test_cli.py` | `test_a_key_inside_an_entry_is_left_out_and_the_rule_applies`, `test_an_entry_the_version_does_not_know_is_left_out_whole`, `test_a_single_value_is_left_out_at_its_key_line`, `test_a_key_of_the_report_table_is_left_out_at_its_key_line`, `test_a_table_the_version_does_not_know_is_left_out_whole`, `test_the_same_unknown_key_in_two_entries_warns_twice`, `test_the_warnings_come_in_the_order_of_the_lines_of_the_file`, `test_a_top_level_first_day_of_week_is_left_out`, `test_a_wrong_form_in_a_known_key_is_still_unreadable`, `test_later_phase_entries_give_no_warning`, `test_every_entry_reader_leaves_out_a_key_the_format_does_not_name`, `test_a_left_out_key_warns_in_text_and_json_and_keeps_the_exit_code`, `test_every_action_warns_for_a_key_left_out_of_the_person_configuration` |
| T1.2 | `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports.py`, `tests/test_language.py` | `test_first_day_of_week_reads_a_number_or_the_name_of_a_day`, `test_a_first_day_of_week_outside_the_week_is_unreadable_at_its_key_line`, `test_the_default_is_monday`, `test_the_option_overrides_the_person_configuration`, `test_a_first_day_of_week_that_is_no_day_is_a_wrong_value`, `test_changed_compares_only_the_members_both_records_hold` |
| T1.3 | `tests/test_days.py`, `tests/test_configuration.py`, `tests/test_cli.py` | `test_a_week_starts_on_the_first_day_of_the_week`, `test_a_month_gives_its_days`, `test_the_iso_week_shows_for_one_whole_monday_week_only`, `test_a_month_value_is_a_year_and_a_month_of_the_calendar` |
| T1.4 | `tests/test_configuration.py`, `tests/test_events.py` | `test_price_rows_read_with_their_tables`, `test_a_row_written_as_config_add_writes_it_reads_the_same`, `test_a_price_row_without_a_table_is_unreadable`, `test_a_price_row_with_a_value_of_a_wrong_form_is_unreadable`, `test_provider_rows_read`, `test_two_rows_of_one_key_and_one_start_are_a_dated_fact_conflict` |
| T1.4a | `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | `test_work_item_rules_read_in_the_order_of_the_file`, `test_a_work_item_rule_without_a_condition_is_unreadable`, `test_a_work_item_rule_with_a_value_of_a_wrong_form_is_unreadable`, `test_config_add_work_item_rule_needs_a_condition`, `test_config_add_work_item_rule_refuses_a_project`, `test_config_show_lists_the_work_item_rules`, `test_config_add_of_a_work_item_rule` |
| T1.4b | `tests/test_attribution.py`, `tests/test_language.py`, `tests/test_cli.py` | `test_a_rule_without_work_item_gives_the_branch`, `test_the_most_specific_rule_wins`, `test_two_rules_neither_more_specific_are_a_conflict`, `test_no_work_item_without_a_project_or_a_branch`, `test_an_annotation_with_a_work_item_replaces_the_one_of_the_rule`, `test_an_annotation_with_a_project_and_no_work_item_removes_it`, `test_an_annotation_with_labels_alone_keeps_it`, `test_the_timesheet_proposal_takes_the_work_item_of_a_rule` |
| T1.5 | `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_scenarios.py` | `test_token_usage_sums_each_category_by_model`, `test_token_parts_are_not_categories`, `test_summed_token_usage_adds_the_tables`, `test_token_usage_by_bucket_adds_up_to_the_person` |
| T1.6 | `tests/test_index.py`, `tests/test_selection.py`, `tests/test_configuration.py` | `test_events_of_kinds_at_any_instant`, `test_events_between_holds_its_start_and_leaves_its_end_out`, `test_intervals_between_takes_its_kinds`, `test_the_query_of_the_branches_reads_the_index_on_the_branch`, `test_an_older_file_gains_the_index_on_the_branch`, `test_the_history_of_a_work_item_comes_from_the_whole_store`, `test_the_confirmations_and_the_declared_usage_of_the_work_item_join`, `test_an_event_of_an_interval_takes_the_identity_in_effect_before_it`, `test_the_whole_history_of_a_work_item_that_only_a_rule_gives`, `test_a_rule_with_a_work_item_selects_by_its_pattern`, `test_a_rule_without_a_work_item_selects_its_branch_alone`, `test_a_rule_that_no_branch_narrows_selects_every_session`, `test_newer_is_true_for_a_newer_line_that_the_history_reads`, `test_a_pattern_and_its_glob_match_the_same_texts` |
| T1.7 | `tests/test_declared.py`, `tests/test_scenarios.py` | `test_calendar_time_counts_the_days_from_the_first_to_the_last`, `test_work_days_come_from_the_events_of_work_alone`, `test_manual_entries_count_by_the_days_of_their_interval`, `test_a_later_confirmation_without_the_work_item_gives_the_work_item_no_day`, `test_the_active_buckets_hold_a_day_of_work_in_the_period`, `test_calendar_time_across_a_change_of_time_zone` |
| T1.7a | `tests/test_declared.py`, `tests/test_cli.py` | `test_day_figures_without_the_idle_gaps`, `test_the_figures_of_a_period_without_the_idle_gaps_equal_the_others` |
| T1.8 | `tests/test_cost.py`, `tests/test_language.py` | `test_the_provider_of_a_model_comes_from_its_exact_identifier`, `test_a_model_served_by_two_providers_in_two_periods`, `test_the_shipped_row_applies_again_outside_the_row_of_the_person`, `test_each_model_identifier_in_use_with_no_provider_is_named_once`, `test_two_provider_rows_of_one_model_from_one_day_stop` |
| T1.9 | `tests/test_cost.py`, `tests/test_language.py` | `test_the_list_price_cost_of_an_output`, `test_a_price_factor_of_empty_text_counts_as_absent`, `test_a_value_of_a_price_factor_without_a_multiplier_has_no_price`, `test_a_token_category_with_a_count_of_zero_needs_no_price`, `test_a_category_with_a_count_above_zero_and_no_price_is_unknown`, `test_the_input_length_picks_the_row_with_the_highest_threshold`, `test_a_row_with_a_threshold_prices_alone`, `test_the_row_of_the_person_wins_while_valid_in_the_currency_of_the_shipped_row`, `test_a_row_of_the_person_in_another_currency_replaces_the_shipped_row`, `test_each_model_with_something_unpriced_is_named_once_with_what_has_no_price`, `test_an_output_before_the_first_shipped_day_has_no_price`, `test_an_output_without_a_provider_has_an_unknown_cost_and_both_warnings` |
| T1.10 | `tests/test_cost.py`, `tests/test_cli.py` | `test_a_figure_sums_its_known_costs_and_is_unknown_when_they_total_zero`, `test_costs_in_different_currencies_never_combine`, `test_the_figures_of_the_buckets_add_up_to_the_person`, `test_the_rows_come_in_code_point_order_and_the_row_without_a_currency_last`, `test_an_output_without_a_row_is_a_row_with_no_currency_and_an_unknown_cost`, `test_the_two_cost_warnings_give_the_exit_code_3` |
| T1.11 | `tests/test_cost.py`, `tests/test_privacy.py` | `test_a_shipped_row_is_valid_from_its_day`, `test_the_shipped_rows_form_dated_lists_without_a_conflict`, `test_the_shipped_rows_give_the_multiplier_one_to_each_neutral_value`, `test_no_expected_file_names_a_shipped_model` |
| T1.12 | `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/test_language.py` | `test_report_period_takes_one_of_its_three_forms`, `test_the_note_of_report_period_needs_its_freeze`, `test_period_of_reads_the_three_forms`, `test_a_first_day_after_the_last_is_a_wrong_value_naming_to` |
| T1.13 | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py` | `test_the_parts_add_up_to_the_person_over_a_period`, `test_the_reports_of_two_periods_add_up_to_their_union`, `test_agent_time_is_divided_among_the_buckets_of_each_day`, `test_the_week_shows_for_one_whole_monday_week_only`, `test_calendar_time_is_for_work_items_only`, `test_every_work_item_row_of_the_document_has_its_calendar`, `test_the_person_holds_the_share_of_unknown_invocation_of_the_period`, `test_a_conflict_of_a_session_outside_the_period_does_not_stop_the_report`, `test_a_reversed_period_of_report_period_names_to`, `test_a_manual_entry_of_a_newer_schema_version_is_one_warning_in_the_json_document` |
| T1.14 | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py` | `test_the_list_price_cost_adds_up_like_the_tokens`, `test_a_cost_is_decimal_text_without_an_exponent`, `test_an_output_that_no_row_prices_is_a_row_with_no_currency`, `test_only_report_period_computes_cost`, `test_a_dated_fact_conflict_of_a_price_row_stops_the_report`, `test_a_model_without_price_gives_the_exit_code_3_through_main`, `test_a_model_with_no_provider_gives_the_exit_code_3_and_its_warning` |
| T1.15 | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`, `tests/test_store.py` | `test_a_cost_shows_two_decimals_rounded_half_up`, `test_the_text_of_a_period_has_three_parts_in_order`, `test_the_summary_gives_the_period_and_each_figure_of_the_person_as_its_tables_do`, `test_the_summary_names_what_leaves_a_figure_incomplete_unknown_or_provisional`, `test_three_columns_derive_the_third_from_the_two_of_json`, `test_a_cost_left_unknown_shows_unknown_never_zero`, `test_the_person_row_of_the_list_price_cost_holds_one_total_for_each_currency`, `test_the_method_reads_the_machines_of_the_segments_of_the_record`, `test_the_method_holds_its_notes_and_its_lines_in_order`, `test_the_italian_text_uses_the_terms_of_the_glossary`, `test_the_machine_of_a_segment_is_the_second_part_of_its_name` |
| T1.16 | `tests/test_reports.py`, `tests/test_frozen_files.py` | `test_the_record_holds_the_rows_of_the_person`, `test_a_changed_price_row_is_a_row_of_changed`, `test_the_record_holds_the_work_item_rules`, `test_a_changed_work_item_rule_is_a_row_of_changed`, `test_a_record_of_0_1_1_shows_no_change_for_the_members_it_does_not_hold`, `test_a_frozen_report_of_0_1_1_compares_with_a_report_of_now` |
| T1.17 | `tests/test_frozen_files.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | `test_the_document_of_report_period_is_read_by_a_version_that_does_not_know_it`, `test_a_frozen_report_period_without_a_key_it_always_writes_is_refused`, `test_report_period_freeze_keeps_its_document`, `test_frozen_list_shows_the_period_of_a_frozen_report_period`, `test_frozen_show_recomputes_the_period_on_its_from_and_to`, `test_a_report_of_another_action_does_not_compare_with_a_frozen_period`, `test_a_period_compares_only_with_the_latest_frozen_period_of_the_same_days` |
| T1.15a | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_frozen_files.py`, `tests/test_language.py` | `test_the_text_of_a_timesheet_has_three_parts_in_order`, `test_the_summary_of_report_day_gives_the_day_and_the_figures_of_the_person`, `test_the_summary_of_timesheet_show_gives_the_total_and_the_proposed_total`, `test_the_summary_of_frozen_show_is_that_of_the_frozen_report`, `test_the_document_of_report_timesheet_holds_the_figures_of_its_summary`, `test_the_method_of_a_day_report_holds_its_notes_and_the_machines_read`, `test_a_frozen_timesheet_without_the_figures_of_its_summary_is_read` |
| T1.15b | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`, `tests/test_language.py` | `test_the_sections_are_the_one_source_of_the_three_renderings`, `test_markdown_and_html_hold_every_warning_and_error_in_the_summary`, `test_the_html_works_offline_and_escapes_the_names_of_the_person`, `test_the_html_names_the_language_of_the_output`, `test_text_is_the_format_in_use_when_the_option_is_absent`, `test_format_with_json_stops_with_the_exit_code_for_wrong_use`, `test_an_output_format_out_of_the_three_stops_with_wrong_value`, `test_markdown_and_html_write_nothing_on_the_standard_error`, `test_report_timesheet_in_markdown_and_html`, `test_report_day_in_markdown_and_html`, `test_report_period_in_markdown_and_html`, `test_frozen_show_in_markdown_and_html` |
| T1.18 | `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | `test_the_differences_of_a_period_hold_no_day`, `test_a_row_of_list_price_cost_is_located_by_model_and_currency`, `test_a_work_item_of_a_period_is_located_by_its_project_and_its_identifier`, `test_a_figure_that_one_period_document_alone_holds_is_a_difference`, `test_the_text_of_a_period_difference_shows_costs_and_durations_in_their_forms`, `test_report_period_shows_the_differences_against_its_frozen_period`, `test_a_period_that_no_frozen_period_holds_shows_no_differences` |
| T1.19 | `tests/test_scenarios.py` | `test_the_multiplier_of_a_value_multiplies_every_token_price`, `test_the_output_above_the_threshold_takes_the_row_with_the_threshold`, `test_an_output_at_the_threshold_takes_the_row_without_one`, `test_the_row_of_the_person_wins_between_its_dates`, `test_calendar_time_and_active_days_cover_the_whole_history`, `test_the_rule_gives_the_branch_and_the_annotation_wins`, `test_calendar_time_and_active_days_of_the_two_work_items`, `test_each_model_and_currency_adds_up_over_the_buckets_and_the_days` |
| T2.1 | `tests/test_events.py`, `tests/test_index.py` | `test_declared_usage_takes_the_lowest_version_3`, `test_version_3_reads_a_declared_usage`, `test_an_unknown_kind_of_version_3_is_broken`, `test_reader_ignores_a_field_held_without_its_companion`, `test_companion_rule_leaves_the_phase_1_kinds_alone`, `test_schema_version_3_is_known_and_versions_1_and_2_are_read`, `test_another_version_of_the_ledger_builds_the_index_again` |
| T2.2 | `tests/test_configuration.py`, `tests/test_cli.py` | `test_label_keys_are_the_allow_list_in_the_order_of_the_file`, `test_label_key_of_another_form_is_unreadable`, `test_config_add_label_key_with_an_equals_sign_exits_2`, `test_config_show_lists_the_label_keys` |
| T2.3 | `tests/test_cli.py` | `test_label_splits_at_its_first_equals`, `test_annotation_takes_labels_checked_against_the_allow_list`, `test_manual_entry_takes_labels_and_stays_at_version_1`, `test_annotation_without_a_label_keeps_no_labels_field` |
| T2.4 | `tests/test_cli.py`, `tests/test_events.py`, `tests/test_language.py`, `tests/test_reports_output.py` | `test_cost_currency_and_token_usage_read_in_their_forms`, `test_declared_add_usage_writes_it_with_an_interval`, `test_declared_add_usage_with_a_day_and_without_an_interval`, `test_declared_add_usage_without_an_interval_and_without_a_day`, `test_declared_add_usage_for_the_unattributed_bucket`, `test_declared_add_usage_refuses_what_the_spec_refuses` |
| T2.4a | `tests/test_events.py`, `tests/test_cli.py`, `tests/test_index.py` | `test_a_manual_entry_takes_its_form_from_its_fields`, `test_the_lowest_version_of_the_two_forms_of_a_manual_entry`, `test_declared_add_manual_entry_with_a_day_and_a_duration`, `test_the_duration_of_a_manual_entry_fits_in_its_local_day`, `test_declared_add_manual_entry_stops_on_its_two_forms` |
| T2.5 | `tests/test_cli.py`, `tests/test_reports.py`, `tests/test_index.py` | `test_declared_list_shows_declared_usage_and_declared_retract_takes_it`, `test_declared_list_shows_a_manual_entry_without_an_interval_under_its_day`, `test_manual_entries_of_reads_the_entries_without_an_interval_by_their_day` |
| T2.6 | `tests/test_selection.py` | `test_declared_usage_with_and_without_an_interval` |
| T2.7 | `tests/test_declared.py`, `tests/test_selection.py` | `test_declared_usage_with_an_interval_divides_over_its_local_days`, `test_equal_remainders_go_to_the_earlier_day`, `test_declared_usage_without_an_interval_is_one_part_on_the_day_of_its_timestamp`, `test_a_day_with_a_change_of_daylight_saving_takes_its_real_length`, `test_a_journey_to_the_west_gives_the_day_before_its_second_part`, `test_declared_usage_is_an_event_of_work`, `test_a_manual_entry_without_an_interval_is_work_of_its_day` |
| T2.7a | `tests/test_selection.py`, `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_declared.py`, `tests/test_reports.py`, `tests/test_language.py`, `tests/test_cli.py` | `test_a_manual_entry_without_an_interval_adds_its_duration_to_its_day`, `test_a_manual_entry_without_an_interval_adds_its_duration_at_each_idle_gap`, `test_a_manual_entry_without_an_interval_is_a_duration_of_its_day`, `test_a_duration_counts_in_the_window_that_holds_the_start_of_its_day`, `test_manual_entries_without_an_interval_by_their_day`, `test_report_day_divides_the_human_time_less_the_durations_between_the_classes`, `test_report_period_reads_a_manual_entry_without_an_interval` |
| T2.7b | `tests/test_declared.py`, `tests/test_scenarios.py`, `tests/test_cli.py` | `test_the_manual_entries_combine_by_their_mode_at_each_idle_gap` |
| T2.8 | `tests/test_declared.py`, `tests/test_attribution.py`, `tests/test_reports.py`, `tests/test_cli.py` | `test_declared_values_hold_the_parts_of_the_period`, `test_declared_usage_takes_one_attribution`, `test_period_document_holds_the_declared_values`, `test_a_project_that_only_declared_usage_names_has_a_row`, `test_the_declared_agent_time_of_two_one_day_documents_adds_up_in_the_document`, `test_declared_values_change_no_activity_class`, `test_report_period_gives_the_calendar_of_a_work_item_of_declared_usage_alone` |
| T2.9 | `tests/test_cost.py` | `test_declared_tokens_are_priced_by_the_row_without_a_threshold`, `test_a_category_without_a_price_leaves_the_cost_unknown`, `test_a_model_without_a_provider_is_named`, `test_a_part_without_a_model_has_no_list_price_cost_and_one_without_tokens_costs_zero` |
| T2.10 | `tests/test_configuration.py`, `tests/test_reports.py` | `test_cost_sources_read_by_their_type`, `test_cost_source_that_the_reader_cannot_accept_is_unreadable`, `test_a_metered_source_with_the_keys_of_a_subscription_warns_and_pays_as_metered`, `test_an_imported_source_reads_with_the_keys_that_are_known`, `test_a_renewal_day_reads_before_or_after_from`, `test_the_record_holds_the_cost_sources`, `test_a_record_without_cost_sources_is_no_change`, `test_a_changed_cost_source_is_a_row_of_changed` |
| T2.11 | `tests/test_cli.py`, `tests/test_configuration.py` | `test_config_add_cost_source_by_type`, `test_config_show_lists_the_cost_sources`, `test_config_add_cost_source_refuses_what_the_spec_refuses`, `test_config_add_cost_source_with_a_name_the_file_holds_stops`, `test_append_refuses_a_cost_source_with_the_name_of_a_source` |
| T2.12 | `tests/test_cost.py`, `tests/test_language.py` | `test_each_output_is_paid_by_the_one_cost_source`, `test_two_cost_sources_that_match_are_a_configuration_error`, `test_an_imported_source_pays_with_an_unknown_actual_cost`, `test_an_imported_source_that_pays_only_outside_the_report_gives_no_notice`, `test_the_actual_cost_of_a_metered_source_is_the_list_price_of_what_it_pays`, `test_a_declared_part_with_a_model_and_no_cost_is_matched_by_its_day`, `test_two_cost_sources_of_one_name_stop_with_dated_fact_conflict`, `test_no_cost_source_at_all_names_each_model_once` |
| T2.13 | `tests/test_cost.py` | `test_monthly_periods_return_to_the_renewal_day`, `test_yearly_periods_and_a_short_february`, `test_the_period_that_holds_from_can_start_before_it`, `test_without_a_renewal_day_the_periods_start_from_from`, `test_no_period_lies_before_the_one_that_holds_from`, `test_no_period_lies_after_the_one_that_holds_to` |
| T2.14 | `tests/test_index.py`, `tests/test_selection.py` | `test_agent_outputs_between_reads_the_cost_fields_only`, `test_billing_usage_covers_the_periods_outside_the_report`, `test_an_output_of_a_session_that_crosses_the_first_day_of_the_report_is_left_out`, `test_a_newer_line_of_a_billing_period_outside_the_report_warns`, `test_a_newer_tool_call_in_the_window_of_the_billing_period_gives_no_warning` |
| T2.15 | `tests/test_cost.py` | `test_the_fee_divides_in_proportion_to_list_price_cost`, `test_units_go_by_largest_remainder_and_the_earlier_instant_first`, `test_a_price_with_many_decimals_keeps_the_proportion_exact`, `test_the_allocated_costs_add_up_to_the_fee`, `test_a_part_of_declared_usage_counts_from_the_start_of_its_part`, `test_a_part_of_declared_usage_without_an_interval_ties_at_its_timestamp`, `test_an_open_period_gives_provisional_costs` |
| T2.16 | `tests/test_cost.py`, `tests/test_language.py` | `test_usage_without_a_price_has_an_unknown_allocated_cost`, `test_no_usage_of_known_cost_leaves_every_allocation_unknown`, `test_a_known_total_of_zero_with_unpriced_usage_gives_zero_and_unknown`, `test_more_than_one_currency_in_a_period_is_a_mixed_currency`, `test_a_known_cost_of_zero_with_no_currency_is_no_currency`, `test_a_period_without_usage_gives_its_fee_to_the_unattributed_bucket_by_day`, `test_the_fee_without_usage_divides_by_the_length_of_each_local_day`, `test_the_days_of_the_fee_are_those_inside_the_interval_of_the_source`, `test_only_usage_of_known_cost_zero_gives_the_fee_to_the_unattributed_bucket`, `test_an_open_period_makes_the_unattributed_fee_provisional` |
| T2.17 | `tests/test_cost.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`, `tests/test_cli.py` | `test_actual_cost_figures_by_bucket_cost_source_and_currency`, `test_the_buckets_add_up_to_the_person_for_each_row`, `test_totals_never_cross_currencies`, `test_an_open_period_marks_its_figures_provisional_and_warns`, `test_an_unknown_cost_is_none_never_zero`, `test_the_unattributed_fee_of_a_period_without_usage_is_a_row_of_the_unattributed_bucket`, `test_actual_cost_figures_key_the_rows_by_the_key_that_the_caller_gives`, `test_the_actual_cost_texts_of_a_billing_period_without_usage_add_up_to_its_fee`, `test_the_actual_cost_texts_of_a_whole_billing_period_add_up_to_its_fee`, `test_a_row_of_actual_cost_is_located_by_cost_source_and_currency`, `test_report_period_divides_a_billing_period_that_crosses_the_report`, `test_declared_usage_of_a_model_shows_its_list_price_cost`, `test_a_declared_usage_with_a_model_and_no_tokens_adds_no_list_price_row`, `test_report_period_routes_two_cost_sources_of_one_usage_to_configuration_errors` |
| T2.18 | `tests/test_attribution.py` | `test_the_labels_of_annotations_apply_in_timestamp_order_key_by_key`, `test_a_manual_entry_gives_its_labels_to_the_human_time_it_attributes`, `test_an_annotation_labels_agent_events_and_a_manual_entry_does_not`, `test_a_timesheet_entry_carries_no_label`, `test_a_manual_entry_without_labels_keeps_the_texts_of_the_annotations`, `test_a_manual_entry_without_an_interval_gives_its_labels_to_its_duration` |
| T2.19 | `tests/test_attribution.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | `test_the_groups_add_up_to_the_figures_without_the_key`, `test_an_overlapping_entry_moves_its_human_time_into_its_group`, `test_an_additional_entry_without_labels_adds_to_the_group_of_no_text`, `test_blocked_time_goes_to_the_group_of_its_decision_request`, `test_period_document_writes_the_groups_in_code_point_order_no_text_last`, `test_the_groups_add_up_to_the_report_in_whole_seconds`, `test_a_group_with_a_text_holds_no_declared_human_time`, `test_report_period_by_label_refuses_a_key_outside_the_allow_list`, `test_frozen_show_refuses_a_label_key_that_the_allow_list_no_longer_holds` |
| T2.20 | `tests/test_scenarios.py` | `test_the_fee_of_a_period_that_starts_before_from`, `test_the_actual_cost_of_two_periods_adds_up_to_their_union`, `test_a_billing_period_without_usage`, `test_a_fee_without_usage_inside_the_interval_of_the_source`, `test_an_interval_across_midnight_with_a_model_and_a_work_item`, `test_without_an_interval_or_a_model_for_the_unattributed_bucket`, `test_for_a_project_only`, `test_a_declared_cost_is_the_actual_cost_of_its_bucket`, `test_a_change_of_time_zone_inside_the_interval`, `test_the_groups_add_up_to_the_report_without_the_key`, `test_a_duration_beside_measured_human_time_and_an_interval` |
| T3.1 | `tests/test_configuration.py`, `tests/test_cli.py` | `test_config_add_price_writes_quoted_keys_and_reads_back`, `test_config_show_lists_the_prices`, `test_config_add_price_refuses_what_the_spec_refuses`, `test_config_add_price_with_the_key_and_start_of_a_row_stops`, `test_append_refuses_a_price_with_the_key_and_start_of_a_row` |
| T3.2 | `tests/test_configuration.py`, `tests/test_cli.py` | `test_config_add_model_provider_reads_back`, `test_config_show_lists_the_model_providers`, `test_config_add_model_provider_needs_its_three_keys`, `test_config_add_model_provider_takes_no_price_option`, `test_append_refuses_a_model_provider_with_the_model_and_start_of_a_row` |
| T4.1 | `tests/test_configuration.py` | `test_the_first_version_of_each_entry` |
| T4.2 | `tests/test_store.py`, `tests/test_cli.py`, `tests/test_language.py` | `test_newest_writer_versions_read_the_last_event_of_each_machine`, `test_the_machines_that_cannot_read_an_entry`, `test_an_entry_of_0_1_0_warns_for_no_machine`, `test_config_add_work_item_rule_warns_a_machine_of_0_1_1`, `test_machine_cannot_read_entry_names_the_label_or_the_machine` |
| T5.1 | `tests/test_setup.py`, `tests/test_language.py` | `test_setup_shows_the_plugin_commands`, `test_setup_without_an_absolute_executable_shows_no_path`, `test_marketplace_source_pins_no_ref`, `test_plugin_names_are_those_of_the_repository_files` |
| T5.1a | `tests/test_samples.py`, `tests/test_reports_output.py` | `test_the_files_of_docs_samples_are_those_that_the_script_writes`, `test_the_worked_example_of_the_readme_is_the_sample`, `test_the_worked_example_holds_parallel_agents_blocked_time_and_a_confirmation` |
| T5.2 | `tests/test_codes.py`, `tests/test_reports_output.py` | `test_each_code_of_phase_2_is_in_the_table`, `test_each_code_comes_from_its_fixture_store` |
| T5.3 | `tests/test_reports_output.py`, `tests/test_privacy.py` | `test_each_output_of_phase_2_has_its_files` |
| T5.4 | `tests/test_benchmark.py` | `test_the_month_of_the_store_divides_the_fee` |
| T5.5 | — | none in a code block |
| T5.6 | `tests/test_samples.py` | `test_the_documents_use_the_words_of_the_glossary`, `test_each_sample_of_the_guide_is_its_file` |
| T6.1 | `tests/test_cost.py` | none in a code block |
| T6.2 | — | none in a code block |
| T6.3 | — | none in a code block |
| T6.4 | — | none in a code block |

## Tests by criterion

The map of `## Execution` by its tests: for each row of the map, each task with the tests that the row
names for it, else the files of the row that the task itself changes, else a check by hand; a task that the
Tests column of the row does not name is listed with the test functions of its code blocks (see Tests by task).

| Criterion | Task | Tests |
|---|---|---|
| C1 The benchmark | T0.13 | `test_the_queries_of_a_period_read_the_indexes` |
| C1 The benchmark | T1.6 | `test_the_history_of_a_work_item_comes_from_the_whole_store`, `test_newer_is_true_for_a_newer_line_that_the_history_reads` |
| C1 The benchmark | T1.7a | `test_day_figures_without_the_idle_gaps`, `test_the_figures_of_a_period_without_the_idle_gaps_equal_the_others` |
| C1 The benchmark | T1.14 | `tests/benchmark.py` |
| C1 The benchmark | T2.14 | `test_billing_usage_covers_the_periods_outside_the_report`, `test_agent_outputs_between_reads_the_cost_fields_only` |
| C1 The benchmark | T2.17 | a check by hand (see the map) |
| C1 The benchmark | T5.4 | `test_the_month_of_the_store_divides_the_fee` |
| C1 The benchmark | T6.1 | a check by hand (see the map) |
| C2 Sums of a period | T1.3 | `tests/test_days.py` |
| C2 Sums of a period | T1.5 | `test_token_usage_by_bucket_adds_up_to_the_person` |
| C2 Sums of a period | T1.10 | `test_the_figures_of_the_buckets_add_up_to_the_person` |
| C2 Sums of a period | T1.12 | `tests/test_cli.py` |
| C2 Sums of a period | T1.13 | `test_the_parts_add_up_to_the_person_over_a_period`, `test_the_reports_of_two_periods_add_up_to_their_union` |
| C2 Sums of a period | T1.14 | `test_the_list_price_cost_adds_up_like_the_tokens` |
| C2 Sums of a period | T1.15 | `tests/test_reports.py`, `tests/test_reports_output.py` |
| C2 Sums of a period | T2.8 | `tests/test_reports.py` |
| C2 Sums of a period | T2.17 | `test_the_buckets_add_up_to_the_person_for_each_row` |
| C2 Sums of a period | T2.20 | `test_the_actual_cost_of_two_periods_adds_up_to_their_union` |
| C2 Sums of a period | T5.3 | `test_each_output_of_phase_2_has_its_files` |
| C3 Divisions add up | T2.6 | `tests/test_selection.py` |
| C3 Divisions add up | T2.7 | `tests/test_declared.py` |
| C3 Divisions add up | T2.8 | `test_the_declared_agent_time_of_two_one_day_documents_adds_up_in_the_document` |
| C3 Divisions add up | T2.14 | `tests/test_selection.py` |
| C3 Divisions add up | T2.15 | `tests/test_cost.py` |
| C3 Divisions add up | T2.16 | `tests/test_cost.py` |
| C3 Divisions add up | T2.17 | `test_the_actual_cost_texts_of_a_whole_billing_period_add_up_to_its_fee`, `test_the_actual_cost_texts_of_a_billing_period_without_usage_add_up_to_its_fee` |
| C3 Divisions add up | T2.20 | `tests/test_scenarios.py` |
| C4 Groups of a label key | T2.3 | `test_label_splits_at_its_first_equals`, `test_annotation_takes_labels_checked_against_the_allow_list` |
| C4 Groups of a label key | T2.18 | `tests/test_attribution.py` |
| C4 Groups of a label key | T2.19 | `test_the_groups_add_up_to_the_figures_without_the_key` |
| C4 Groups of a label key | T2.20 | `test_the_groups_add_up_to_the_report_without_the_key` |
| C4 Groups of a label key | T5.3 | `tests/test_reports_output.py` |
| C5 Scenarios by hand | T1.4b | `tests/test_attribution.py` |
| C5 Scenarios by hand | T1.6 | `test_events_of_kinds_at_any_instant`, `test_events_between_holds_its_start_and_leaves_its_end_out`, `test_intervals_between_takes_its_kinds`, `test_the_query_of_the_branches_reads_the_index_on_the_branch`, `test_an_older_file_gains_the_index_on_the_branch`, `test_the_history_of_a_work_item_comes_from_the_whole_store`, `test_the_confirmations_and_the_declared_usage_of_the_work_item_join`, `test_an_event_of_an_interval_takes_the_identity_in_effect_before_it`, `test_the_whole_history_of_a_work_item_that_only_a_rule_gives`, `test_a_rule_with_a_work_item_selects_by_its_pattern`, `test_a_rule_without_a_work_item_selects_its_branch_alone`, `test_a_rule_that_no_branch_narrows_selects_every_session`, `test_newer_is_true_for_a_newer_line_that_the_history_reads`, `test_a_pattern_and_its_glob_match_the_same_texts` |
| C5 Scenarios by hand | T1.7 | `test_calendar_time_counts_the_days_from_the_first_to_the_last`, `test_work_days_come_from_the_events_of_work_alone`, `test_manual_entries_count_by_the_days_of_their_interval`, `test_a_later_confirmation_without_the_work_item_gives_the_work_item_no_day`, `test_the_active_buckets_hold_a_day_of_work_in_the_period`, `test_calendar_time_across_a_change_of_time_zone` |
| C5 Scenarios by hand | T1.9 | `test_the_list_price_cost_of_an_output`, `test_a_price_factor_of_empty_text_counts_as_absent`, `test_a_value_of_a_price_factor_without_a_multiplier_has_no_price`, `test_a_token_category_with_a_count_of_zero_needs_no_price`, `test_a_category_with_a_count_above_zero_and_no_price_is_unknown`, `test_the_input_length_picks_the_row_with_the_highest_threshold`, `test_a_row_with_a_threshold_prices_alone`, `test_the_row_of_the_person_wins_while_valid_in_the_currency_of_the_shipped_row`, `test_a_row_of_the_person_in_another_currency_replaces_the_shipped_row`, `test_each_model_with_something_unpriced_is_named_once_with_what_has_no_price`, `test_an_output_before_the_first_shipped_day_has_no_price`, `test_an_output_without_a_provider_has_an_unknown_cost_and_both_warnings` |
| C5 Scenarios by hand | T1.11 | `test_a_shipped_row_is_valid_from_its_day`, `test_the_shipped_rows_form_dated_lists_without_a_conflict`, `test_the_shipped_rows_give_the_multiplier_one_to_each_neutral_value`, `test_no_expected_file_names_a_shipped_model` |
| C5 Scenarios by hand | T1.13 | `test_the_parts_add_up_to_the_person_over_a_period`, `test_the_reports_of_two_periods_add_up_to_their_union`, `test_agent_time_is_divided_among_the_buckets_of_each_day`, `test_the_week_shows_for_one_whole_monday_week_only`, `test_calendar_time_is_for_work_items_only`, `test_every_work_item_row_of_the_document_has_its_calendar`, `test_the_person_holds_the_share_of_unknown_invocation_of_the_period`, `test_a_conflict_of_a_session_outside_the_period_does_not_stop_the_report`, `test_a_reversed_period_of_report_period_names_to`, `test_a_manual_entry_of_a_newer_schema_version_is_one_warning_in_the_json_document` |
| C5 Scenarios by hand | T1.19 | `tests/test_scenarios.py` |
| C5 Scenarios by hand | T2.4 | `test_cost_currency_and_token_usage_read_in_their_forms`, `test_declared_add_usage_writes_it_with_an_interval`, `test_declared_add_usage_with_a_day_and_without_an_interval`, `test_declared_add_usage_without_an_interval_and_without_a_day`, `test_declared_add_usage_for_the_unattributed_bucket`, `test_declared_add_usage_refuses_what_the_spec_refuses` |
| C5 Scenarios by hand | T2.4a | `tests/test_events.py`, `tests/test_cli.py` |
| C5 Scenarios by hand | T2.5 | `tests/test_index.py`, `tests/test_cli.py` |
| C5 Scenarios by hand | T2.6 | `test_declared_usage_with_and_without_an_interval` |
| C5 Scenarios by hand | T2.7 | `tests/test_declared.py`, `tests/test_selection.py` |
| C5 Scenarios by hand | T2.7a | `tests/test_declared.py`, `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_selection.py`, `tests/test_reports.py` |
| C5 Scenarios by hand | T2.7b | `tests/test_declared.py`, `tests/test_scenarios.py` |
| C5 Scenarios by hand | T2.8 | `test_declared_values_hold_the_parts_of_the_period`, `test_declared_usage_takes_one_attribution`, `test_period_document_holds_the_declared_values`, `test_a_project_that_only_declared_usage_names_has_a_row`, `test_the_declared_agent_time_of_two_one_day_documents_adds_up_in_the_document`, `test_declared_values_change_no_activity_class`, `test_report_period_gives_the_calendar_of_a_work_item_of_declared_usage_alone` |
| C5 Scenarios by hand | T2.9 | `test_declared_tokens_are_priced_by_the_row_without_a_threshold`, `test_a_category_without_a_price_leaves_the_cost_unknown`, `test_a_model_without_a_provider_is_named`, `test_a_part_without_a_model_has_no_list_price_cost_and_one_without_tokens_costs_zero` |
| C5 Scenarios by hand | T2.12 | `test_each_output_is_paid_by_the_one_cost_source`, `test_two_cost_sources_that_match_are_a_configuration_error`, `test_an_imported_source_pays_with_an_unknown_actual_cost`, `test_an_imported_source_that_pays_only_outside_the_report_gives_no_notice`, `test_the_actual_cost_of_a_metered_source_is_the_list_price_of_what_it_pays`, `test_a_declared_part_with_a_model_and_no_cost_is_matched_by_its_day`, `test_two_cost_sources_of_one_name_stop_with_dated_fact_conflict`, `test_no_cost_source_at_all_names_each_model_once` |
| C5 Scenarios by hand | T2.13 | `test_monthly_periods_return_to_the_renewal_day`, `test_yearly_periods_and_a_short_february`, `test_the_period_that_holds_from_can_start_before_it`, `test_without_a_renewal_day_the_periods_start_from_from`, `test_no_period_lies_before_the_one_that_holds_from`, `test_no_period_lies_after_the_one_that_holds_to` |
| C5 Scenarios by hand | T2.15 | `test_the_fee_divides_in_proportion_to_list_price_cost`, `test_units_go_by_largest_remainder_and_the_earlier_instant_first`, `test_a_price_with_many_decimals_keeps_the_proportion_exact`, `test_the_allocated_costs_add_up_to_the_fee`, `test_a_part_of_declared_usage_counts_from_the_start_of_its_part`, `test_a_part_of_declared_usage_without_an_interval_ties_at_its_timestamp`, `test_an_open_period_gives_provisional_costs` |
| C5 Scenarios by hand | T2.16 | `test_usage_without_a_price_has_an_unknown_allocated_cost`, `test_no_usage_of_known_cost_leaves_every_allocation_unknown`, `test_a_known_total_of_zero_with_unpriced_usage_gives_zero_and_unknown`, `test_more_than_one_currency_in_a_period_is_a_mixed_currency`, `test_a_known_cost_of_zero_with_no_currency_is_no_currency`, `test_a_period_without_usage_gives_its_fee_to_the_unattributed_bucket_by_day`, `test_the_fee_without_usage_divides_by_the_length_of_each_local_day`, `test_the_days_of_the_fee_are_those_inside_the_interval_of_the_source`, `test_only_usage_of_known_cost_zero_gives_the_fee_to_the_unattributed_bucket`, `test_an_open_period_makes_the_unattributed_fee_provisional` |
| C5 Scenarios by hand | T2.18 | `tests/test_attribution.py` |
| C5 Scenarios by hand | T2.19 | `test_the_groups_add_up_to_the_figures_without_the_key`, `test_an_overlapping_entry_moves_its_human_time_into_its_group`, `test_an_additional_entry_without_labels_adds_to_the_group_of_no_text`, `test_blocked_time_goes_to_the_group_of_its_decision_request`, `test_period_document_writes_the_groups_in_code_point_order_no_text_last`, `test_the_groups_add_up_to_the_report_in_whole_seconds`, `test_a_group_with_a_text_holds_no_declared_human_time`, `test_report_period_by_label_refuses_a_key_outside_the_allow_list`, `test_frozen_show_refuses_a_label_key_that_the_allow_list_no_longer_holds` |
| C5 Scenarios by hand | T2.20 | `tests/test_scenarios.py` |
| C5 Scenarios by hand | T5.3 | `test_each_output_of_phase_2_has_its_files` |
| C5 Scenarios by hand | T6.1 | a check by hand (see the map) |
| C6 Codes from fixture stores | T1.1 | `tests/test_configuration.py` |
| C6 Codes from fixture stores | T1.4 | `tests/test_configuration.py` |
| C6 Codes from fixture stores | T1.4b | `tests/test_attribution.py` |
| C6 Codes from fixture stores | T1.8 | `tests/test_cost.py` |
| C6 Codes from fixture stores | T1.10 | `tests/test_cost.py` |
| C6 Codes from fixture stores | T2.1 | `tests/test_events.py`, `tests/test_index.py` |
| C6 Codes from fixture stores | T2.12 | `tests/test_cost.py` |
| C6 Codes from fixture stores | T2.16 | `tests/test_cost.py` |
| C6 Codes from fixture stores | T2.17 | `tests/test_cli.py` |
| C6 Codes from fixture stores | T4.2 | `tests/test_cli.py` |
| C6 Codes from fixture stores | T5.2 | `test_each_code_comes_from_its_fixture_store`, `test_each_code_of_phase_2_is_in_the_table` |
| C7 Plugin and hook | T0.0b | `test_two_machines_on_one_store_folder_read_whole_what_the_other_wrote` |
| C7 Plugin and hook | T0.30 | `test_a_detached_copy_runs_without_its_caller`, `test_a_start_the_system_refuses_fails_with_the_error`, `test_a_refused_breakaway_starts_again_without_the_flag`, `test_a_second_refusal_is_detach_failed` |
| C7 Plugin and hook | T0.31 | `tests/test_cli.py` |
| C7 Plugin and hook | T0.32 | `test_the_copy_waits_for_the_lock_of_a_scheduled_ingestion` |
| C7 Plugin and hook | T0.33 | `test_the_hook_runs_ingest_detach_in_exec_form`, `test_the_marketplace_pins_the_plugin_to_a_commit` |
| C7 Plugin and hook | T0.34 | a check by hand (see the map) |
| C7 Plugin and hook | T5.1 | `test_setup_shows_the_plugin_commands`, `test_setup_first_shows_the_created_configuration` |
| C7 Plugin and hook | T6.2 | a check by hand (see the map) |
| C7 Plugin and hook | T6.4 | `test_the_hook_runs_ingest_detach_in_exec_form`, `test_the_marketplace_pins_the_plugin_to_a_commit` |
| C9 `config add` reads back | T0.8 | `test_append_refuses_a_start_the_list_holds`, `test_config_add_twice_with_one_start_stops`, `test_config_show_reads_the_person_file_once`, `test_each_entry_that_config_add_writes_reads_back` |
| C9 `config add` reads back | T0.27 | `tests/test_reports_output.py` |
| C9 `config add` reads back | T1.4 | `test_price_rows_read_with_their_tables`, `test_a_row_written_as_config_add_writes_it_reads_the_same`, `test_a_price_row_without_a_table_is_unreadable`, `test_a_price_row_with_a_value_of_a_wrong_form_is_unreadable`, `test_provider_rows_read`, `test_two_rows_of_one_key_and_one_start_are_a_dated_fact_conflict` |
| C9 `config add` reads back | T1.4a | `test_work_item_rules_read_in_the_order_of_the_file`, `test_config_add_of_a_work_item_rule` |
| C9 `config add` reads back | T2.2 | `test_label_keys_are_the_allow_list_in_the_order_of_the_file`, `test_label_key_of_another_form_is_unreadable`, `test_config_add_label_key_with_an_equals_sign_exits_2`, `test_config_show_lists_the_label_keys` |
| C9 `config add` reads back | T2.10 | `test_cost_sources_read_by_their_type`, `test_cost_source_that_the_reader_cannot_accept_is_unreadable`, `test_a_metered_source_with_the_keys_of_a_subscription_warns_and_pays_as_metered`, `test_an_imported_source_reads_with_the_keys_that_are_known`, `test_a_renewal_day_reads_before_or_after_from`, `test_the_record_holds_the_cost_sources`, `test_a_record_without_cost_sources_is_no_change`, `test_a_changed_cost_source_is_a_row_of_changed` |
| C9 `config add` reads back | T2.11 | `test_config_add_cost_source_by_type`, `test_config_show_lists_the_cost_sources`, `test_config_add_cost_source_refuses_what_the_spec_refuses`, `test_config_add_cost_source_with_a_name_the_file_holds_stops`, `test_append_refuses_a_cost_source_with_the_name_of_a_source` |
| C9 `config add` reads back | T3.1 | `test_config_add_price_writes_quoted_keys_and_reads_back`, `test_config_show_lists_the_prices`, `test_config_add_price_refuses_what_the_spec_refuses`, `test_config_add_price_with_the_key_and_start_of_a_row_stops`, `test_append_refuses_a_price_with_the_key_and_start_of_a_row` |
| C9 `config add` reads back | T3.2 | `test_config_add_model_provider_reads_back`, `test_config_show_lists_the_model_providers`, `test_config_add_model_provider_needs_its_three_keys`, `test_config_add_model_provider_takes_no_price_option`, `test_append_refuses_a_model_provider_with_the_model_and_start_of_a_row` |
| C9 `config add` reads back | T5.3 | `tests/test_reports_output.py` |
| C10 Contract of Phase 1 | T0.0a | `tests/test_reports_output.py`, `tests/test_store_machines.py` |
| C10 Contract of Phase 1 | T0.1 | `test_event_uid_that_is_not_text_is_broken`, `test_instant_that_the_calendar_does_not_hold_is_broken`, `test_an_entry_without_duration_is_broken`, `test_a_purged_session_without_tool_or_session_id_is_broken` |
| C10 Contract of Phase 1 | T0.2 | `test_lowest_version_follows_the_fields`, `test_each_event_takes_its_lowest_schema_version` |
| C10 Contract of Phase 1 | T0.3 | `test_ioreg_output_with_a_byte_outside_the_code_page_degrades` |
| C10 Contract of Phase 1 | T0.4 | `test_windows_entry_runs_the_gui_launcher_beside_the_program`, `test_main_writes_nothing_and_gives_its_exit_code`, `test_the_running_context_asks_nothing_without_a_standard_input`, `test_gui_script_runs_main` |
| C10 Contract of Phase 1 | T0.5 | `test_every_worktree_takes_the_root_of_the_common_head`, `test_variable_on_the_line_of_its_header_is_read`, `test_value_on_the_line_of_its_header_is_read_the_git_way`, `test_bracket_inside_a_value_is_no_header`, `test_config_that_starts_with_a_byte_order_mark_is_read`, `test_each_pack_is_read_once_by_walk` |
| C10 Contract of Phase 1 | T0.6 | `test_two_italian_texts_use_the_glossary_terms` |
| C10 Contract of Phase 1 | T0.7 | `test_a_category_outside_the_eight_is_unreadable`, `test_a_relative_folder_in_a_rule_is_unreadable`, `test_a_to_before_its_from_is_unreadable`, `test_config_add_refuses_a_relative_folder_and_a_reversed_range` |
| C10 Contract of Phase 1 | T0.8 | `test_append_refuses_a_start_the_list_holds`, `test_config_add_twice_with_one_start_stops`, `test_config_show_reads_the_person_file_once`, `test_each_entry_that_config_add_writes_reads_back` |
| C10 Contract of Phase 1 | T0.9 | `test_two_launch_folders_with_the_same_events_give_one_event_by_key`, `test_copies_that_differ_keep_the_events_of_both`, `test_a_copy_that_holds_the_other_warns_nothing`, `test_the_names_of_the_launch_folders_decide_nothing`, `test_two_projects_folders_of_claude_desktop_are_two_folders`, `test_a_made_identifier_after_the_difference_can_count_twice`, `test_two_events_under_one_made_identifier_make_the_copies_differ`, `test_three_copies_give_one_warning_by_pair`, `test_a_copy_stopped_in_a_response_gives_place_to_the_whole_copy`, `test_a_whole_response_beside_its_stopped_copy_warns_nothing`, `test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other`, `test_two_different_events_with_the_same_records_make_the_copies_differ`, `test_one_selected_copy_selects_every_copy_of_its_session`, `test_one_copy_changes_nothing`, `test_two_launch_folders_with_the_same_events`, `test_the_copy_that_gains_events_holds_the_other`, `test_two_launch_folders_that_differ`, `test_copies_that_gain_events_of_their_own`, `test_two_recorded_folders_count_for_the_folder_of_each_copy`, `test_two_recorded_folders_that_differ`, `test_a_copy_stopped_in_a_response_gives_the_whole_response`, `test_a_copy_stopped_while_a_subagent_runs_is_behind_the_other`, `test_two_different_events_with_the_same_records_differ`, `test_two_projects_folders_of_claude_desktop_count_for_the_recorded_folder`, `test_the_active_copy_holds_back_the_events_of_the_session`, `test_the_response_of_the_copy_with_more_lines_is_complete_by_that_copy`, `test_a_made_identifier_is_complete_by_the_file_of_its_own_copy`, `test_a_reading_without_copies_counts_for_the_first_copy`, `test_the_two_warnings_of_one_session_identifier_give_their_exit_codes`, `test_ingest_of_one_session_in_two_recorded_folders_exits_0`, `test_ingest_of_copies_that_differ_exits_3`, `test_ingest_of_a_stopped_copy_beside_its_whole_copy_exits_0`, `test_two_texts_of_one_session_identifier_use_the_glossary_terms` |
| C10 Contract of Phase 1 | T0.10 | `test_invalid_records_are_merged_by_line_and_capped_by_file` |
| C10 Contract of Phase 1 | T0.11 | `test_desktop_limit_is_the_shortest_value_above_zero`, `test_tool_result_with_an_interruption_text_gives_no_interruption` |
| C10 Contract of Phase 1 | T0.12 | `test_a_record_without_invocation_takes_the_last_one_shown` |
| C10 Contract of Phase 1 | T0.13 | `test_the_queries_of_a_period_read_the_indexes`, `test_a_scan_that_names_no_key_reads_the_table` |
| C10 Contract of Phase 1 | T0.13a | `tests/test_cli.py`, `tests/test_attribution.py` |
| C10 Contract of Phase 1 | T0.14 | `test_confirmations_of_many_days_reads_in_chunks` |
| C10 Contract of Phase 1 | T0.15 | `test_held_back_events_enter_at_the_first_ingestion_after_the_settle_time` |
| C10 Contract of Phase 1 | T0.16 | `test_a_left_out_line_keeps_the_fields_it_shows_in_known`, `test_a_newer_line_far_from_the_report_gives_no_warning`, `test_a_period_with_no_session_reads_no_newer_line`, `test_a_newer_line_read_at_any_instant_or_in_the_margin_warns`, `test_a_left_out_line_keeps_its_columns` |
| C10 Contract of Phase 1 | T0.18 | `test_an_additional_entry_that_loses_to_another_entry_warns`, `test_an_additional_entry_that_loses_twice_warns_once` |
| C10 Contract of Phase 1 | T0.19 | `test_the_comparison_sums_the_values_that_the_report_shows` |
| C10 Contract of Phase 1 | T0.20 | `test_the_measures_take_the_seconds_that_the_timesheet_shows` |
| C10 Contract of Phase 1 | T0.21 | `test_the_documents_hold_the_totals_of_the_day` |
| C10 Contract of Phase 1 | T0.22 | `test_a_declared_day_holds_the_declared_value_of_each_holder` |
| C10 Contract of Phase 1 | T0.23 | `test_differences_locate_the_project_of_a_work_item`, `test_a_frozen_work_item_without_project_matches_by_identifier`, `test_changed_shows_the_version_and_leaves_out_the_language`, `test_the_declared_value_of_each_holder_of_a_day_differs`, `test_a_day_declared_after_the_freeze_gives_its_declared_values_with_now_alone`, `test_a_day_measured_after_the_freeze_keeps_the_frozen_declared_values`, `test_a_frozen_day_of_an_earlier_version_gives_no_row_of_the_declared_value`, `test_a_project_declared_after_the_freeze_gives_its_declared_value_with_now_alone`, `test_an_entry_keeps_its_declared_value_on_a_day_declared_after_the_freeze`, `test_a_frozen_work_item_without_project_is_read` |
| C10 Contract of Phase 1 | T0.24 | `test_shows_use_the_separator_of_the_language` |
| C10 Contract of Phase 1 | T0.25 | `test_carries_percent_after_an_even_run_of_backslashes` |
| C10 Contract of Phase 1 | T0.26 | `test_schedule_create_stops_when_no_absolute_path_exists`, `test_schedule_show_stops_where_only_cron_exists_and_no_absolute_path_exists`, `test_setup_where_only_cron_exists_and_no_absolute_path_exists_warns` |
| C10 Contract of Phase 1 | T0.27 | `test_config_add_of_a_project`, `test_config_add_of_a_work_item`, `test_config_add_of_a_category_rule` |
| C10 Contract of Phase 1 | T0.28 | `test_report_timesheet_of_a_retracted_day`, `test_report_day_of_a_retracted_day` |
| C10 Contract of Phase 1 | T0.29 | none in a code block |
| C10 Contract of Phase 1 | T0.38 | `test_turn_origin_without_origin_gives_the_event_of_the_ruling`, `test_each_ruled_record_type_gives_what_the_ruling_says` |
| C10 Contract of Phase 1 | T1.4a | `test_config_add_of_a_work_item_rule` |
| C10 Contract of Phase 1 | T1.17 | `tests/test_frozen_files.py` |
| P1-2, P1-4, P1-9 kept | T0.15 | `tests/test_ingestion.py` |
| P1-2, P1-4, P1-9 kept | T0.20 | `tests/test_reports.py` |
| P1-2, P1-4, P1-9 kept | T0.0a | `tests/test_reports_output.py`, `tests/test_cli.py` |
| P1-2, P1-4, P1-9 kept | T0.21 | `tests/test_reports.py` |
| P1-2, P1-4, P1-9 kept | T0.22 | `tests/test_reports.py` |
| P1-2, P1-4, P1-9 kept | T0.24 | `tests/test_reports.py` |
| P1-2, P1-4, P1-9 kept | T0.27 | `tests/test_reports_output.py` |
| P1-2, P1-4, P1-9 kept | T0.28 | `tests/test_reports_output.py` |
| P1-2, P1-4, P1-9 kept | T1.15a | `tests/test_reports.py`, `tests/test_frozen_files.py`, `tests/test_reports_output.py` |
| P1-2, P1-4, P1-9 kept | T1.15b | `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py` |
| P1-2, P1-4, P1-9 kept | T5.1 | `test_setup_first_shows_the_created_configuration`, `test_setup_second_shows_what_it_changed` |
| P1-2, P1-4, P1-9 kept | T5.3 | `tests/test_reports_output.py` |

## Files by task

The files of each task, made from its Files lines: the files it creates, changes, and deletes; the files
of the tests and of the fixtures included. A renamed file is created under its new path and deleted under
its old path. A Files line that names a folder alone, and no file in it, means the files of that folder
that the steps of the task name: they are not listed here.

| Task | Create | Modify | Delete |
|---|---|---|---|
| T0.0 | — | — | — |
| T0.0a | `tests/fixtures/expected/en/declared-add-annotation_measured_day.txt`, `tests/fixtures/expected/en/declared-add-annotation_measured_day.json`, `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.txt`, `tests/fixtures/expected/en/declared-add-manual-entry_measured_day.json`, `tests/fixtures/expected/en/declared-list_annotations.txt`, `tests/fixtures/expected/en/declared-list_annotations.json`, `tests/fixtures/expected/en/declared-list_declared_day.txt`, `tests/fixtures/expected/en/declared-list_declared_day.json`, `tests/fixtures/expected/en/declared-retract_annotations.txt`, `tests/fixtures/expected/en/declared-retract_annotations.json`, `tests/fixtures/expected/en/timesheet-show_annotations.txt`, `tests/fixtures/expected/en/timesheet-show_annotations.json`, `tests/fixtures/expected/en/timesheet-show_declared_day.txt`, `tests/fixtures/expected/en/timesheet-show_declared_day.json`, `tests/fixtures/expected/en/timesheet-show_measured_day.txt`, `tests/fixtures/expected/en/timesheet-show_measured_day.json`, `tests/fixtures/expected/en/timesheet-show_parallel_agents.txt`, `tests/fixtures/expected/en/timesheet-show_parallel_agents.json`, `tests/fixtures/expected/en/help_declared-add-annotation.txt`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/en/help_declared-list.txt`, `tests/fixtures/expected/en/help_declared-retract.txt`, `tests/fixtures/expected/en/help_timesheet-show.txt`, `tests/fixtures/expected/it/declared-add-annotation_measured_day.txt`, `tests/fixtures/expected/it/declared-add-annotation_measured_day.json`, `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.txt`, `tests/fixtures/expected/it/declared-add-manual-entry_measured_day.json`, `tests/fixtures/expected/it/declared-list_annotations.txt`, `tests/fixtures/expected/it/declared-list_annotations.json`, `tests/fixtures/expected/it/declared-list_declared_day.txt`, `tests/fixtures/expected/it/declared-list_declared_day.json`, `tests/fixtures/expected/it/declared-retract_annotations.txt`, `tests/fixtures/expected/it/declared-retract_annotations.json`, `tests/fixtures/expected/it/timesheet-show_annotations.txt`, `tests/fixtures/expected/it/timesheet-show_annotations.json`, `tests/fixtures/expected/it/timesheet-show_declared_day.txt`, `tests/fixtures/expected/it/timesheet-show_declared_day.json`, `tests/fixtures/expected/it/timesheet-show_measured_day.txt`, `tests/fixtures/expected/it/timesheet-show_measured_day.json`, `tests/fixtures/expected/it/timesheet-show_parallel_agents.txt`, `tests/fixtures/expected/it/timesheet-show_parallel_agents.json`, `tests/fixtures/expected/it/help_declared-add-annotation.txt`, `tests/fixtures/expected/it/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/it/help_declared-list.txt`, `tests/fixtures/expected/it/help_declared-retract.txt`, `tests/fixtures/expected/it/help_timesheet-show.txt`, `tests/fixtures/expected/en/help_declared-add.txt`, `tests/fixtures/expected/it/help_declared-add.txt`, `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_timesheet-confirm.txt`, `tests/fixtures/expected/en/help_timesheet-retract.txt`, `tests/fixtures/expected/it/help_timesheet-retract.txt` | `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/support.py`, `tests/test_store_machines.py`, `tests/benchmark.py`, `README.md`, `tests/fixtures/expected/en/help_main.txt`, `tests/fixtures/expected/it/help_main.txt` | `tests/fixtures/expected/en/annotate_measured_day.txt`, `tests/fixtures/expected/en/annotate_measured_day.json`, `tests/fixtures/expected/en/entry-add_measured_day.txt`, `tests/fixtures/expected/en/entry-add_measured_day.json`, `tests/fixtures/expected/en/entries_annotations.txt`, `tests/fixtures/expected/en/entries_annotations.json`, `tests/fixtures/expected/en/entries_declared_day.txt`, `tests/fixtures/expected/en/entries_declared_day.json`, `tests/fixtures/expected/en/retract_annotations.txt`, `tests/fixtures/expected/en/retract_annotations.json`, `tests/fixtures/expected/en/timesheet_annotations.txt`, `tests/fixtures/expected/en/timesheet_annotations.json`, `tests/fixtures/expected/en/timesheet_declared_day.txt`, `tests/fixtures/expected/en/timesheet_declared_day.json`, `tests/fixtures/expected/en/timesheet_measured_day.txt`, `tests/fixtures/expected/en/timesheet_measured_day.json`, `tests/fixtures/expected/en/timesheet_parallel_agents.txt`, `tests/fixtures/expected/en/timesheet_parallel_agents.json`, `tests/fixtures/expected/en/help_annotate.txt`, `tests/fixtures/expected/en/help_entry-add.txt`, `tests/fixtures/expected/en/help_entries.txt`, `tests/fixtures/expected/en/help_retract.txt`, `tests/fixtures/expected/en/help_timesheet.txt`, `tests/fixtures/expected/it/annotate_measured_day.txt`, `tests/fixtures/expected/it/annotate_measured_day.json`, `tests/fixtures/expected/it/entry-add_measured_day.txt`, `tests/fixtures/expected/it/entry-add_measured_day.json`, `tests/fixtures/expected/it/entries_annotations.txt`, `tests/fixtures/expected/it/entries_annotations.json`, `tests/fixtures/expected/it/entries_declared_day.txt`, `tests/fixtures/expected/it/entries_declared_day.json`, `tests/fixtures/expected/it/retract_annotations.txt`, `tests/fixtures/expected/it/retract_annotations.json`, `tests/fixtures/expected/it/timesheet_annotations.txt`, `tests/fixtures/expected/it/timesheet_annotations.json`, `tests/fixtures/expected/it/timesheet_declared_day.txt`, `tests/fixtures/expected/it/timesheet_declared_day.json`, `tests/fixtures/expected/it/timesheet_measured_day.txt`, `tests/fixtures/expected/it/timesheet_measured_day.json`, `tests/fixtures/expected/it/timesheet_parallel_agents.txt`, `tests/fixtures/expected/it/timesheet_parallel_agents.json`, `tests/fixtures/expected/it/help_annotate.txt`, `tests/fixtures/expected/it/help_entry-add.txt`, `tests/fixtures/expected/it/help_entries.txt`, `tests/fixtures/expected/it/help_retract.txt`, `tests/fixtures/expected/it/help_timesheet.txt` |
| T0.0b | `docs/research/wsl-store-folder-check-<YYYY-MM>.md` | `tests/test_store_machines.py`, `docs/spec/ingestion.md` | — |
| T0.1 | — | `src/ai_effort_ledger/events.py`, `tests/test_events.py` | — |
| T0.2 | — | `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `tests/test_events.py`, `tests/test_adapter_claude_code.py`, `tests/test_privacy.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/declared-list_annotations.json`, `tests/fixtures/expected/en/declared-list_declared_day.json` | — |
| T0.3 | — | `src/ai_effort_ledger/platform/identity.py`, `src/ai_effort_ledger/platform/zones.py`, `tests/test_platform.py` | — |
| T0.4 | — | `pyproject.toml`, `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`, `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/output.py`, `tests/test_platform.py`, `tests/test_package.py`, `tests/test_cli.py` | — |
| T0.5 | — | `src/ai_effort_ledger/repository/objects.py`, `src/ai_effort_ledger/repository/discovery.py`, `src/ai_effort_ledger/repository/__init__.py`, `tests/test_repository.py` | — |
| T0.6 | — | `src/ai_effort_ledger/language.py`, `tests/test_language.py`, `tests/fixtures/text/timesheet-it.txt` | — |
| T0.7 | — | `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`, `tests/test_configuration.py`, `tests/test_cli.py` | — |
| T0.8 | — | `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/days.py`, `src/ai_effort_ledger/cli/store_actions.py`, `tests/test_configuration.py`, `tests/test_days.py`, `tests/test_cli.py` | — |
| T0.9 | — | `GLOSSARY.md`, `docs/spec/ingestion.md`, `docs/spec/command-line.md`, `src/ai_effort_ledger/adapters/claude_code/reading.py`, `src/ai_effort_ledger/adapters/claude_code/completeness.py`, `src/ai_effort_ledger/ingestion/run.py`, `src/ai_effort_ledger/ingestion/state.py`, `src/ai_effort_ledger/language.py`, `src/ai_effort_ledger/cli/output.py`, `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_cli.py`, `tests/test_language.py` | — |
| T0.10 | — | `src/ai_effort_ledger/adapters/claude_code/reading.py`, `tests/test_adapter_claude_code.py` | — |
| T0.11 | — | `src/ai_effort_ledger/adapters/claude_code/retention.py`, `tests/test_adapter_claude_code.py` | — |
| T0.12 | — | `docs/spec/claude-code-adapter.md`, `docs/spec/event-schema.md`, `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `src/ai_effort_ledger/metrics/human.py`, `tests/test_adapter_claude_code.py`, `tests/test_metrics.py`, `tests/test_scenarios.py` | — |
| T0.13 | — | `src/ai_effort_ledger/index.py`, `tests/test_index.py` | — |
| T0.13a | — | `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/attribution/names.py`, `src/ai_effort_ledger/attribution/__init__.py`, `src/ai_effort_ledger/index.py`, `tests/test_cli.py`, `tests/test_attribution.py`, `tests/test_index.py`, `docs/spec/architecture.md` | — |
| T0.14 | — | `src/ai_effort_ledger/index.py`, `tests/test_index.py` | — |
| T0.15 | — | `src/ai_effort_ledger/ingestion/run.py`, `src/ai_effort_ledger/ingestion/state.py`, `tests/test_ingestion.py` | — |
| T0.16 | — | `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`, `tests/test_events.py`, `tests/test_selection.py`, `tests/test_index.py` | — |
| T0.18 | — | `src/ai_effort_ledger/attribution/split.py`, `tests/test_attribution.py` | — |
| T0.19 | — | `src/ai_effort_ledger/declared.py`, `tests/test_declared.py` | — |
| T0.20 | — | `src/ai_effort_ledger/reports/documents.py`, `tests/test_reports.py`, `tests/fixtures/text/day-en.txt` | — |
| T0.21 | — | `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`, `tests/test_declared.py`, `tests/test_reports.py`, `tests/test_reports_output.py` | — |
| T0.22 | — | `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/report-day_annotations.json`, `tests/fixtures/expected/en/report-day_annotations.txt`, `tests/fixtures/expected/en/report-day_declared_day.json`, `tests/fixtures/expected/en/report-day_declared_day.txt`, `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`, `tests/fixtures/expected/en/report-day_frozen_period.json`, `tests/fixtures/expected/en/report-day_frozen_period.txt`, `tests/fixtures/expected/en/report-day_manual_entries.json`, `tests/fixtures/expected/en/report-day_manual_entries.txt`, `tests/fixtures/expected/en/report-day_measured_day.json`, `tests/fixtures/expected/en/report-day_measured_day.txt`, `tests/fixtures/expected/en/report-day_parallel_agents.json`, `tests/fixtures/expected/en/report-day_parallel_agents.txt`, `tests/fixtures/expected/it/report-day_annotations.json`, `tests/fixtures/expected/it/report-day_annotations.txt`, `tests/fixtures/expected/it/report-day_declared_day.json`, `tests/fixtures/expected/it/report-day_declared_day.txt`, `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt`, `tests/fixtures/expected/it/report-day_frozen_period.json`, `tests/fixtures/expected/it/report-day_frozen_period.txt`, `tests/fixtures/expected/it/report-day_manual_entries.json`, `tests/fixtures/expected/it/report-day_manual_entries.txt`, `tests/fixtures/expected/it/report-day_measured_day.json`, `tests/fixtures/expected/it/report-day_measured_day.txt`, `tests/fixtures/expected/it/report-day_parallel_agents.json`, `tests/fixtures/expected/it/report-day_parallel_agents.txt`, `tests/fixtures/expected/en/report-day-freeze_measured_day.json`, `tests/fixtures/expected/en/report-day-freeze_measured_day.txt`, `tests/fixtures/expected/it/report-day-freeze_measured_day.json`, `tests/fixtures/expected/it/report-day-freeze_measured_day.txt`, `tests/fixtures/text/day-en.txt`, `tests/test_store_machines.py` | — |
| T0.23 | — | `src/ai_effort_ledger/reports/frozen.py`, `tests/test_reports.py`, `tests/test_frozen_files.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period.json`, `tests/fixtures/expected/it/frozen-show_frozen_period.txt`, `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt`, `tests/fixtures/expected/it/report-day_frozen_period.json`, `tests/fixtures/expected/it/report-day_frozen_period.txt`, `tests/fixtures/expected/it/report-timesheet_frozen_period.json`, `tests/fixtures/expected/it/report-timesheet_frozen_period.txt` | — |
| T0.24 | — | `src/ai_effort_ledger/reports/text.py`, `tests/test_reports.py`, `tests/fixtures/text/timesheet-it.txt`, `tests/test_frozen_files.py` | — |
| T0.25 | — | `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`, `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/language.py`, `tests/test_platform.py`, `tests/test_setup.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/setup_first.json`, `tests/fixtures/expected/en/setup_second.json`, `tests/fixtures/expected/en/schedule-show_entry.json`, `tests/fixtures/expected/en/schedule-show_no_entry.json`, `tests/fixtures/expected/it/setup_first.json`, `tests/fixtures/expected/it/setup_second.json`, `tests/fixtures/expected/it/schedule-show_entry.json`, `tests/fixtures/expected/it/schedule-show_no_entry.json`, `GLOSSARY.md` | — |
| T0.26 | — | `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `src/ai_effort_ledger/platform/scheduler.py`, `src/ai_effort_ledger/platform/__init__.py`, `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_setup.py`, `tests/test_language.py` | — |
| T0.27 | `tests/fixtures/expected/en/config-add_project.txt`, `tests/fixtures/expected/en/config-add_project.json`, `tests/fixtures/expected/en/config-add_work_item.txt`, `tests/fixtures/expected/en/config-add_work_item.json`, `tests/fixtures/expected/en/config-add_category_rule.txt`, `tests/fixtures/expected/en/config-add_category_rule.json`, `tests/fixtures/expected/it/config-add_project.txt`, `tests/fixtures/expected/it/config-add_project.json`, `tests/fixtures/expected/it/config-add_work_item.txt`, `tests/fixtures/expected/it/config-add_work_item.json`, `tests/fixtures/expected/it/config-add_category_rule.txt`, `tests/fixtures/expected/it/config-add_category_rule.json` | `tests/test_reports_output.py` | — |
| T0.28 | `tests/fixtures/expected/en/report-timesheet_retraction.txt`, `tests/fixtures/expected/en/report-timesheet_retraction.json`, `tests/fixtures/expected/en/report-day_retraction.txt`, `tests/fixtures/expected/en/report-day_retraction.json`, `tests/fixtures/expected/it/report-timesheet_retraction.txt`, `tests/fixtures/expected/it/report-timesheet_retraction.json`, `tests/fixtures/expected/it/report-day_retraction.txt`, `tests/fixtures/expected/it/report-day_retraction.json` | `tests/test_reports_output.py` | — |
| T0.29 | — | `src/ai_effort_ledger/setup.py`, `tests/test_adapter_claude_code.py` | — |
| T0.30 | `src/ai_effort_ledger/platform/detached.py`, `tests/test_platform_detached.py` | `docs/spec/architecture.md`, `src/ai_effort_ledger/platform/__init__.py`, `GLOSSARY.md` | — |
| T0.31 | `tests/fixtures/expected/en/ingest-detach_started.txt`, `tests/fixtures/expected/en/ingest-detach_started.json`, `tests/fixtures/expected/it/ingest-detach_started.txt`, `tests/fixtures/expected/it/ingest-detach_started.json` | `docs/spec/architecture.md`, `docs/spec/command-line.md`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_language.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/help_ingest.txt`, `tests/fixtures/expected/it/help_ingest.txt`, `GLOSSARY.md`, `src/ai_effort_ledger/platform/detached.py`, `src/ai_effort_ledger/platform/scheduler.py`, `tests/test_platform_detached.py` | — |
| T0.32 | `tests/test_ingestion_detach.py` | — | — |
| T0.33 | `plugin/.claude-plugin/plugin.json`, `plugin/hooks/hooks.json`, `.claude-plugin/marketplace.json`, `tests/test_plugin.py` | — | — |
| T0.34 | `docs/research/plugin-test-install-<YYYY-MM>.md` | `.claude-plugin/marketplace.json`, `docs/spec/ingestion.md`, `docs/spec/architecture.md` | — |
| T0.35 | `docs/research/native-log-survey-2026-12.md`, `docs/research/validation-2026-12.md` | `prototype/survey.py`, `prototype/validate.py` | — |
| T0.36 | `docs/research/claude-projects-2026-12.md` | — | — |
| T0.37 | `docs/research/code-checks-2026-12.md` | — | — |
| T0.38 | `tests/fixtures/claude_code/turn_origin.jsonl`, `tests/fixtures/claude_code/question_permission.jsonl` | `docs/spec/claude-code-adapter.md`, `docs/spec/event-schema.md`, `docs/spec/ingestion.md`, `docs/spec/command-line.md`, `src/ai_effort_ledger/adapters/claude_code/mapping.py`, `src/ai_effort_ledger/adapters/claude_code/tables.py`, `src/ai_effort_ledger/adapters/claude_code/subagents.py`, `src/ai_effort_ledger/adapters/claude_code/completeness.py`, `src/ai_effort_ledger/adapters/claude_code/reading.py`, `tests/test_adapter_claude_code.py`, `tests/test_ingestion.py`, `tests/test_privacy.py`, `tests/fixtures/claude_code/no_event_types.jsonl` | — |
| T1.1 | — | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/language.py`, `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/output.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `tests/test_configuration.py`, `tests/test_language.py`, `tests/test_cli.py` | — |
| T1.2 | — | `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/language.py`, `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports.py`, `tests/test_language.py`, `tests/fixtures/expected/en/config-show_annotations.json`, `tests/fixtures/expected/en/config-show_annotations.txt`, `tests/fixtures/expected/en/config-show_name_conflict.json`, `tests/fixtures/expected/en/config-show_name_conflict.txt`, `tests/fixtures/expected/en/help_timesheet-show.txt`, `tests/fixtures/expected/en/help_timesheet-confirm.txt`, `tests/fixtures/expected/en/help_sessions.txt`, `tests/fixtures/expected/en/help_report-timesheet.txt`, `tests/fixtures/expected/en/help_report-day.txt`, `tests/fixtures/expected/it/config-show_annotations.json`, `tests/fixtures/expected/it/config-show_annotations.txt`, `tests/fixtures/expected/it/config-show_name_conflict.json`, `tests/fixtures/expected/it/config-show_name_conflict.txt`, `tests/fixtures/expected/it/help_timesheet-show.txt`, `tests/fixtures/expected/it/help_timesheet-confirm.txt`, `tests/fixtures/expected/it/help_sessions.txt`, `tests/fixtures/expected/it/help_report-timesheet.txt`, `tests/fixtures/expected/it/help_report-day.txt` | — |
| T1.3 | — | `src/ai_effort_ledger/days.py`, `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/arguments.py`, `tests/test_days.py`, `tests/test_configuration.py`, `tests/test_cli.py` | — |
| T1.4 | — | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/__init__.py`, `tests/test_configuration.py`, `tests/test_events.py`, `tests/support.py` | — |
| T1.4a | `tests/fixtures/expected/en/config-add_work_item_rule.txt`, `tests/fixtures/expected/en/config-add_work_item_rule.json`, `tests/fixtures/expected/it/config-add_work_item_rule.txt`, `tests/fixtures/expected/it/config-add_work_item_rule.json` | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/store_actions.py`, `tests/test_configuration.py`, `tests/test_cli.py`, `tests/test_reports_output.py` | — |
| T1.4b | — | `src/ai_effort_ledger/attribution/rules.py`, `src/ai_effort_ledger/attribution/annotations.py`, `src/ai_effort_ledger/language.py`, `tests/test_attribution.py`, `tests/test_language.py`, `tests/test_cli.py` | — |
| T1.5 | `src/ai_effort_ledger/metrics/usage.py` | `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/attribution/split.py`, `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_scenarios.py` | — |
| T1.6 | — | `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`, `src/ai_effort_ledger/configuration/values.py`, `src/ai_effort_ledger/configuration/__init__.py`, `tests/test_index.py`, `tests/test_selection.py`, `tests/test_configuration.py` | — |
| T1.7 | — | `src/ai_effort_ledger/declared.py`, `tests/test_declared.py`, `tests/test_scenarios.py` | — |
| T1.7a | — | `src/ai_effort_ledger/metrics/human.py`, `src/ai_effort_ledger/metrics/agent.py`, `src/ai_effort_ledger/metrics/classes.py`, `src/ai_effort_ledger/attribution/annotations.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/cli/figures.py`, `tests/benchmark.py`, `docs/spec/product.md`, `docs/spec/architecture.md`, `tests/test_declared.py`, `tests/test_cli.py` | — |
| T1.8 | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`, `tests/test_cost.py` | `src/ai_effort_ledger/language.py`, `docs/spec/metrics.md`, `tests/test_language.py` | — |
| T1.9 | `src/ai_effort_ledger/cost/list_price.py` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/language.py`, `tests/test_cost.py`, `tests/test_language.py` | — |
| T1.10 | `src/ai_effort_ledger/cost/figures.py` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cli/output.py`, `tests/test_cost.py`, `tests/test_cli.py` | — |
| T1.11 | `src/ai_effort_ledger/cost/shipped.py` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/cost/tables.py`, `src/ai_effort_ledger/cost/list_price.py`, `tests/test_cost.py`, `tests/test_privacy.py` | — |
| T1.12 | `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt` | `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/test_language.py` | — |
| T1.13 | `tests/fixtures/expected/en/report-period_frozen_period.json`, `tests/fixtures/expected/en/report-period_manual_entries.json`, `tests/fixtures/expected/it/report-period_frozen_period.json`, `tests/fixtures/expected/it/report-period_manual_entries.json` | `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/declared.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py` | — |
| T1.14 | — | `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/__init__.py`, `tests/benchmark.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`, `tests/support.py`, `tests/fixtures/expected/en/report-period_frozen_period.json`, `tests/fixtures/expected/en/report-period_manual_entries.json`, `tests/fixtures/expected/it/report-period_frozen_period.json`, `tests/fixtures/expected/it/report-period_manual_entries.json` | — |
| T1.15 | `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`, `tests/fixtures/expected/en/report-period_frozen_period.txt`, `tests/fixtures/expected/en/report-period_manual_entries.txt`, `tests/fixtures/expected/it/report-period_frozen_period.txt`, `tests/fixtures/expected/it/report-period_manual_entries.txt` | `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/language.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/store/segments.py`, `src/ai_effort_ledger/store/__init__.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`, `tests/test_store.py` | — |
| T1.16 | — | `src/ai_effort_ledger/reports/record.py`, `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/cli/report_actions.py`, `tests/test_reports.py`, `tests/test_frozen_files.py` | — |
| T1.17 | `tests/fixtures/expected/en/frozen-list_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-list_frozen_period_report.json`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-list_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-list_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.json` | `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/cli/report_actions.py`, `tests/test_frozen_files.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/support.py` | — |
| T1.15a | — | `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/language.py`, `docs/spec/command-line.md`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_frozen_files.py`, `tests/test_language.py`, `tests/fixtures/text/day-en.txt`, `tests/fixtures/text/timesheet-en.txt`, `tests/fixtures/text/timesheet_day-en.txt`, `tests/fixtures/text/timesheet-it.txt` | — |
| T1.15b | `src/ai_effort_ledger/reports/markdown.py`, `src/ai_effort_ledger/reports/html.py`, `tests/fixtures/expected/en/report-timesheet_measured_day.md`, `tests/fixtures/expected/it/report-timesheet_measured_day.md`, `tests/fixtures/expected/en/report-timesheet_measured_day.html`, `tests/fixtures/expected/it/report-timesheet_measured_day.html`, `tests/fixtures/expected/en/report-day_measured_day.md`, `tests/fixtures/expected/it/report-day_measured_day.md`, `tests/fixtures/expected/en/report-day_measured_day.html`, `tests/fixtures/expected/it/report-day_measured_day.html`, `tests/fixtures/expected/en/report-period_frozen_period.md`, `tests/fixtures/expected/it/report-period_frozen_period.md`, `tests/fixtures/expected/en/report-period_frozen_period.html`, `tests/fixtures/expected/it/report-period_frozen_period.html`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.md`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.md`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.html`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.html` | `src/ai_effort_ledger/reports/__init__.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `docs/spec/architecture.md`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_cli.py`, `tests/test_language.py`, `tests/fixtures/expected/en/help_report-timesheet.txt`, `tests/fixtures/expected/it/help_report-timesheet.txt`, `tests/fixtures/expected/en/help_report-day.txt`, `tests/fixtures/expected/it/help_report-day.txt`, `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt`, `tests/fixtures/expected/en/help_frozen-show.txt`, `tests/fixtures/expected/it/help_frozen-show.txt` | — |
| T1.18 | `tests/fixtures/expected/en/report-period_frozen_period_report.txt`, `tests/fixtures/expected/en/report-period_frozen_period_report.json`, `tests/fixtures/expected/it/report-period_frozen_period_report.txt`, `tests/fixtures/expected/it/report-period_frozen_period_report.json` | `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.json` | — |
| T1.19 | — | `tests/test_scenarios.py` | — |
| T2.1 | — | `src/ai_effort_ledger/events.py`, `tests/test_events.py`, `src/ai_effort_ledger/index.py`, `tests/test_index.py` | — |
| T2.2 | — | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_configuration.py`, `tests/test_cli.py`, `tests/fixtures/expected/en/help_config-add.txt`, `tests/fixtures/expected/it/help_config-add.txt` | — |
| T2.3 | — | `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/fixtures/expected/en/help_declared-add-annotation.txt`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/it/help_declared-add-annotation.txt`, `tests/fixtures/expected/it/help_declared-add-manual-entry.txt` | — |
| T2.4 | `tests/fixtures/expected/en/help_declared-add-usage.txt`, `tests/fixtures/expected/it/help_declared-add-usage.txt` | `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_events.py`, `tests/test_language.py`, `tests/test_reports_output.py`, `tests/fixtures/expected/en/help_declared-add.txt`, `tests/fixtures/expected/it/help_declared-add.txt` | — |
| T2.4a | — | `src/ai_effort_ledger/events.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_events.py`, `tests/test_cli.py`, `tests/test_index.py`, `tests/fixtures/expected/en/help_declared-add-manual-entry.txt`, `tests/fixtures/expected/it/help_declared-add-manual-entry.txt` | — |
| T2.5 | `tests/fixtures/text/entries-declared-usage-en.txt`, `tests/fixtures/text/entries-manual-entry-day-en.txt` | `src/ai_effort_ledger/cli/entry_actions.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_reports.py`, `src/ai_effort_ledger/index.py`, `tests/test_index.py` | — |
| T2.6 | — | `src/ai_effort_ledger/selection.py`, `tests/test_selection.py` | — |
| T2.7 | — | `src/ai_effort_ledger/declared.py`, `tests/test_declared.py`, `tests/support.py`, `tests/test_selection.py` | — |
| T2.7a | — | `src/ai_effort_ledger/selection.py`, `src/ai_effort_ledger/metrics/classes.py`, `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/language.py`, `tests/test_selection.py`, `tests/test_metrics.py`, `tests/test_attribution.py`, `tests/test_declared.py`, `tests/test_reports.py`, `tests/test_language.py`, `tests/test_cli.py` | — |
| T2.7b | — | `src/ai_effort_ledger/metrics/classes.py`, `src/ai_effort_ledger/metrics/__init__.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/declared.py`, `tests/test_declared.py`, `tests/test_scenarios.py`, `tests/test_cli.py`, `tests/fixtures/expected/en/report-day_manual_entries.json`, `tests/fixtures/expected/en/report-day_manual_entries.txt`, `tests/fixtures/expected/en/report-timesheet_manual_entries.json`, `tests/fixtures/expected/en/report-timesheet_manual_entries.txt`, `tests/fixtures/expected/en/report-day_frozen_day.json`, `tests/fixtures/expected/en/report-day_frozen_day.txt`, `tests/fixtures/expected/it/report-day_manual_entries.json`, `tests/fixtures/expected/it/report-day_manual_entries.txt`, `tests/fixtures/expected/it/report-timesheet_manual_entries.json`, `tests/fixtures/expected/it/report-timesheet_manual_entries.txt`, `tests/fixtures/expected/it/report-day_frozen_day.json`, `tests/fixtures/expected/it/report-day_frozen_day.txt` | — |
| T2.8 | `tests/fixtures/text/period-declared-en.txt` | `src/ai_effort_ledger/declared.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/attribution/__init__.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/cli/figures.py`, `tests/test_declared.py`, `tests/test_attribution.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt` | — |
| T2.9 | — | `src/ai_effort_ledger/cost/list_price.py`, `src/ai_effort_ledger/cost/__init__.py`, `tests/test_cost.py` | — |
| T2.10 | — | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/forms.py`, `src/ai_effort_ledger/configuration/__init__.py`, `src/ai_effort_ledger/reports/record.py`, `src/ai_effort_ledger/reports/frozen.py`, `tests/test_configuration.py`, `tests/test_reports.py` | — |
| T2.11 | — | `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cli.py`, `tests/test_configuration.py`, `tests/fixtures/expected/en/help_config-add.txt`, `tests/fixtures/expected/it/help_config-add.txt` | — |
| T2.12 | `src/ai_effort_ledger/cost/sources.py` | `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/language.py`, `tests/test_cost.py`, `tests/test_language.py` | — |
| T2.13 | `src/ai_effort_ledger/cost/billing.py` | `src/ai_effort_ledger/cost/__init__.py`, `tests/test_cost.py` | — |
| T2.14 | — | `src/ai_effort_ledger/index.py`, `src/ai_effort_ledger/selection.py`, `tests/test_index.py`, `tests/test_selection.py` | — |
| T2.15 | — | `src/ai_effort_ledger/cost/billing.py`, `src/ai_effort_ledger/cost/__init__.py`, `tests/test_cost.py` | — |
| T2.16 | — | `src/ai_effort_ledger/cost/billing.py`, `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/language.py`, `tests/test_cost.py`, `tests/test_language.py` | — |
| T2.17 | `tests/fixtures/expected/en/report-period_actual_cost.txt`, `tests/fixtures/expected/en/report-period_actual_cost.json`, `tests/fixtures/expected/it/report-period_actual_cost.txt`, `tests/fixtures/expected/it/report-period_actual_cost.json` | `src/ai_effort_ledger/cost/figures.py`, `src/ai_effort_ledger/cost/__init__.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_cost.py`, `tests/test_reports.py`, `tests/test_reports_output.py`, `tests/test_language.py`, `tests/test_cli.py`, `tests/support.py`, `tests/benchmark.py`, `tests/fixtures/text/period-en.txt`, `tests/fixtures/text/period-it.txt`, `tests/fixtures/text/period-declared-en.txt`, `tests/fixtures/expected/en/report-period_frozen_period.txt`, `tests/fixtures/expected/en/report-period_frozen_period.json`, `tests/fixtures/expected/it/report-period_frozen_period.txt`, `tests/fixtures/expected/it/report-period_frozen_period.json`, `tests/fixtures/expected/en/report-period_manual_entries.txt`, `tests/fixtures/expected/en/report-period_manual_entries.json`, `tests/fixtures/expected/it/report-period_manual_entries.txt`, `tests/fixtures/expected/it/report-period_manual_entries.json`, `tests/fixtures/expected/en/report-period_frozen_period_report.txt`, `tests/fixtures/expected/en/report-period_frozen_period_report.json`, `tests/fixtures/expected/it/report-period_frozen_period_report.txt`, `tests/fixtures/expected/it/report-period_frozen_period_report.json`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/en/frozen-show_frozen_period_report.json`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.txt`, `tests/fixtures/expected/it/frozen-show_frozen_period_report.json` | — |
| T2.18 | — | `src/ai_effort_ledger/attribution/annotations.py`, `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/attribution/__init__.py`, `tests/test_attribution.py` | — |
| T2.19 | `tests/fixtures/expected/en/report-period_by_label.txt`, `tests/fixtures/expected/en/report-period_by_label.json`, `tests/fixtures/expected/it/report-period_by_label.txt`, `tests/fixtures/expected/it/report-period_by_label.json` | `src/ai_effort_ledger/attribution/split.py`, `src/ai_effort_ledger/attribution/__init__.py`, `src/ai_effort_ledger/reports/documents.py`, `src/ai_effort_ledger/reports/text.py`, `src/ai_effort_ledger/reports/frozen.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/figures.py`, `src/ai_effort_ledger/cli/report_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_attribution.py`, `tests/test_reports.py`, `tests/test_cli.py`, `tests/test_reports_output.py`, `tests/support.py`, `tests/fixtures/expected/en/help_report-period.txt`, `tests/fixtures/expected/it/help_report-period.txt` | — |
| T2.20 | — | `tests/test_scenarios.py` | — |
| T3.1 | — | `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/arguments.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/__init__.py`, `src/ai_effort_ledger/language.py`, `tests/test_configuration.py`, `tests/test_cli.py`, `tests/fixtures/expected/en/help_config-add.txt`, `tests/fixtures/expected/it/help_config-add.txt` | — |
| T3.2 | — | `src/ai_effort_ledger/configuration/writes.py`, `src/ai_effort_ledger/cli/store_actions.py`, `tests/test_configuration.py`, `tests/test_cli.py` | — |
| T4.1 | — | `src/ai_effort_ledger/configuration/person.py`, `src/ai_effort_ledger/configuration/__init__.py`, `tests/test_configuration.py` | — |
| T4.2 | — | `src/ai_effort_ledger/store/segments.py`, `src/ai_effort_ledger/store/__init__.py`, `src/ai_effort_ledger/cli/store_actions.py`, `src/ai_effort_ledger/cli/output.py`, `src/ai_effort_ledger/language.py`, `tests/test_store.py`, `tests/test_cli.py`, `tests/test_language.py`, `docs/spec/configuration.md` | — |
| T5.1 | — | `src/ai_effort_ledger/setup.py`, `src/ai_effort_ledger/cli/setup_actions.py`, `src/ai_effort_ledger/language.py`, `tests/test_setup.py`, `tests/test_language.py`, `tests/fixtures/expected/en/setup_first.txt`, `tests/fixtures/expected/it/setup_first.txt`, `tests/fixtures/expected/en/setup_second.txt`, `tests/fixtures/expected/it/setup_second.txt` | — |
| T5.1a | `tests/samples.py`, `tests/test_samples.py`, `docs/samples/worked_example/timesheet-show.txt`, `docs/samples/worked_example/report-day.txt`, `docs/samples/worked_example/report-day.md`, `docs/samples/worked_example/report-day.html`, `docs/samples/worked_example/report-timesheet.txt`, `docs/samples/worked_example/report-timesheet.md`, `docs/samples/worked_example/report-timesheet.html`, `docs/samples/actual_cost/report-period.txt`, `docs/samples/actual_cost/report-period.md`, `docs/samples/actual_cost/report-period.html`, `docs/samples/frozen_period_report/frozen-show.txt`, `docs/samples/frozen_period_report/frozen-show.md`, `docs/samples/frozen_period_report/frozen-show.html` | `README.md`, `docs/spec/architecture.md`, `tests/support.py`, `tests/test_reports_output.py` | — |
| T5.2 | `tests/test_codes.py` | `tests/support.py`, `tests/test_reports_output.py` | — |
| T5.3 | `tests/fixtures/expected/en/<command>_<store>.txt`, `tests/fixtures/expected/en/<command>_<store>.json`, `tests/fixtures/expected/it/<command>_<store>.txt`, `tests/fixtures/expected/it/<command>_<store>.json`, `tests/fixtures/expected/en/help_<command>.txt`, `tests/fixtures/expected/it/help_<command>.txt` | `tests/test_reports_output.py`, `tests/test_privacy.py`, `tests/support.py` | — |
| T5.4 | `tests/test_benchmark.py` | `tests/benchmark.py` | — |
| T5.5 | — | `README.md` | — |
| T5.6 | `docs/guide/how-it-works.md`, `docs/guide/workflows.md` | `README.md`, `tests/samples.py`, `tests/test_samples.py`, `docs/spec/architecture.md` | — |
| T6.1 | `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`, `docs/research/shipped-rows-v0.1.2-<YYYY-MM>.md` | `src/ai_effort_ledger/cost/shipped.py`, `tests/test_cost.py` | — |
| T6.2 | `docs/research/wsl-store-folder-check-<YYYY-MM>.md` | `pyproject.toml`, `plugin/.claude-plugin/plugin.json`, `README.md`, `docs/research/benchmark-v0.1.2-<YYYY-MM>.md`, `docs/spec/architecture.md`, `docs/spec/ingestion.md` | — |
| T6.3 | — | `pyproject.toml`, `plugin/.claude-plugin/plugin.json` | — |
| T6.4 | — | `.claude-plugin/marketplace.json` | — |

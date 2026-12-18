# Architecture

The parts of the ledger, how data goes through them, the files that they keep, and how they are tested. Terms follow
[GLOSSARY.md](../../GLOSSARY.md); the reasons are in ADR 0002, ADR 0005, ADR 0010, ADR 0017, ADR 0022, and ADR 0023.

## Runtime

The ledger is one Python package, `ai-effort-ledger`, with the import name `ai_effort_ledger` and one command,
`ai-effort-ledger` ([command-line.md](command-line.md)), with the GUI launcher `ai-effort-ledgerw` as the form of the
same command that the scheduled ingestion runs on Windows ([ingestion.md](ingestion.md) › Frequency). A person installs
a release, a tag `v<version>` of its git repository, with `uv tool install git+<repository URL>@v<version>` or `pipx`;
it needs Python 3.11 or later, and publication on the package index is a later decision. It uses only the standard
library and the time-zone database `tzdata` (ADR 0005). It reads time zones only from `tzdata` (`zoneinfo.reset_tzpath`
with an empty path), on every operating system, so that all machines of a person compute the same local days, and every
report records the version of `tzdata` (ADR 0022).

Removing the package removes neither the entry of the scheduled ingestion nor the folders of a machine: `schedule
remove` runs before it, and a person deletes the store folder and the machine-local data folder by hand.

The build tool is `flit_core` (`requires = ["flit_core >=4.2,<5"]`, `build-backend = "flit_core.buildapi"`): a
pure-Python package without dependencies, maintained by the PyPA, that installers download only to build the package
([build-tool-2026-11.md](../research/build-tool-2026-11.md)). `pyproject.toml` holds the metadata only in its standard
`[project]` table, with a static version.

The ledger never uses the network. It never runs a program inside a folder taken from a source (ADR 0004); the only
programs it runs are the schedulers of the operating system in `setup` and `schedule`, on macOS `ioreg` for the
installation identifier, and, for `ingest --detach` (Phase 3), a copy of itself: the same installed command, which runs
with the machine-local data folder as its working folder, never the folder of the hook. It reads the output of each of
them but the copy, with every byte that the code page of the machine does not hold replaced, never as an error, so one
byte of an answer can neither stop a command nor turn a live entry of a scheduler into none. The copy runs with the
environment variable `AI_EFFORT_LEDGER_DETACHED` set to `1`: a run of `ingest` that finds the variable writes its JSON
document to `last_detached.json` and prints nothing (command-line.md › Commands).

The version of the package is the writer version of every event that the package writes (ADR 0015). A release version
is whole numbers separated by dots, such as `1.3.0`, and every release has a higher version than the earlier releases.
Between two releases, `pyproject.toml` holds the next version with a development mark, `.dev` and a whole number, such
as `1.3.0.dev0`; a version with the mark comes before the same version without it, as in the version order of PEP 440.
A version with a development mark writes to a store only when the environment variable `AI_EFFORT_LEDGER_DEVELOPMENT`
is `1`; otherwise every command that writes stops with exit code 1. The tests set the variable.

## Modules

| Module | Responsibility | Depends on |
|---|---|---|
| `events` | the event schema: fields, encoding, validation, event keys, the merge rule of two copies, reading of newer schema versions | — |
| `platform` | folders of the operating system, installation identifier, file lock, scheduler entries, the detached start of a command | — |
| `repository` | repository identity from the files of a repository, without git | — |
| `language` | the English and Italian texts of the output, by key: the titles and the labels of the tables, the states, the warnings and the errors by code, the help of the commands, the questions that a command asks the person, and the notes of the reports | — |
| `configuration` | reading the machine configuration and the person configuration, appending entries, dated facts and rules as values | `platform`, `language` |
| `store` | segments: append, read, purge, broken lines, store metadata, frozen reports | `events`, `platform` |
| `adapters` | one subpackage for each adapter; `claude_code` turns native logs into complete events; each adapter declares the folders of native logs and the retention setting of its agent tools | `events` |
| `index` | the local index of a store | `events`, `store` |
| `days` | local days from the time-zone history and the day start hours | `configuration` |
| `ingestion` | the ingestion of all adapters into the store | `events`, `platform`, `repository`, `configuration`, `store`, `adapters`, `index` |
| `selection` | the events of a report: its period with whole sessions, without the events that a purge blocks or that a retraction cancels | `events`, `configuration`, `store`, `index`, `days` |
| `metrics` | turns, measured human time, manual entries, their union with measured human time, and the durations of the entries without an interval (Phase 2), agent time, blocked time, activity classes of the person, and token usage by model (Phase 2) | `events` |
| `attribution` | matching of identity rules, category rules, and work-item rules, annotations, names of projects and work items, the split rule, unattributed time, activity classes of projects and work items, and labels (Phase 2) | `events`, `language`, `configuration`, `days`, `metrics` |
| `declared` | timesheet proposals, timesheet confirmations, declared days, declared usage and its division over local days (Phase 2), calendar time with active days (Phase 2) | `events`, `days`, `metrics`, `attribution` |
| `setup` | the setup steps and the scheduled ingestion | `platform`, `configuration`, `store`, `adapters`, `ingestion` |
| `cost` (Phase 2) | list-price cost, the cost source that pays each agent output, actual cost and the division of a subscription; the shipped rows of the price table and of the provider table | `events`, `configuration`, `days`, `declared` |
| `reports` | reports, their record, the parallel ratio of the agent time, frozen reports and differences, text and JSON output | `events`, `language`, `configuration`, `store`, `selection`, `declared` |
| `cli` | commands, options, exit codes; the only module that writes to the terminal, in the language of the output | all |

Build order: `events`, `platform`, `repository`, `language` → `configuration`, `store`, `adapters` → `index`, `days` →
`ingestion`, `selection`, `metrics` → `attribution` → `declared`, `setup` → `cost` → `reports` → `cli`. A module never
imports a module that depends on it. Every module other than `cli` returns its warnings and configuration errors as
values, each with a code and the values that it names, and `cli` writes them with the texts of `language` in the
language of the output ([command-line.md](command-line.md) › JSON documents). The `cli` module also runs the modules of
a report in the order of the data flow, and passes the result of each to the next, so `reports` imports neither
`metrics` nor `attribution`, nor `cost` (Phase 2).

## Data flow

An ingestion runs these steps:

1. Take the lock of the machine and the store (see Concurrency).
2. Read the machine configuration and the person configuration.
3. Bring the local index up to date with the segments.
4. For each adapter, find the sessions to read: each session with a file that changed since the last ingestion or
   that an older version of the ledger read (by the order of writer versions; a file recorded without a version counts
   as read by an older one), with events held back because they were not complete, or named by a purge with a
   corrected version that the machine has not applied yet and whose corrected version is not newer than the version
   of the ledger. Read all the files of each of these sessions.
5. The adapter writes the complete events of those sessions ([ingestion.md](ingestion.md) › Adapters).
6. Resolve the repository identity of each new folder ([ingestion.md](ingestion.md) › Repository identity).
7. Keep only the events that no purge blocks and of which the store holds no copy that a purge leaves.
8. Append them to the segment of the machine for the current month.
9. Add them to the local index, record the instant of this ingestion for each folder of native logs and the
   sessions with events held back, and warn about lost events.
10. Remove the copies that a purge blocks from the segments of the machine.
11. Release the lock.

A report brings the local index up to date and selects: all the events of every session that has an event in its period,
with a margin of the longer of the stale limit and the idle gap before its start and after its end, so that a decision
request, a wait for a subagent, or the folder of an earlier event of the session counts the same in a report of one day
and in a report of a longer period; the timesheet confirmations, and the manual entries without an interval (Phase 2),
by their `day`; manual entries with an interval, interval annotations, and declared usage (Phase 2) with an interval
when the interval intersects the period; declared usage without an interval by the local day of its `timestamp`; and
retractions, purges, and annotations of a session at any instant. `report period` (Phase 2) is the only report that
shows calendar time, token usage, list-price cost, and actual cost, and the only one that also selects: at any instant,
for the calendar time (Phase 2) of each work item with an active day in the period, the events of the sessions that a
session annotation names with that work item, the events in the intervals of an interval annotation with that work item,
the events of the sessions whose events a work-item rule gives that work item, and the manual entries, the declared
usage, and the timesheet confirmations whose entries hold that work item, so that the first and the last event of work
come from the whole history of the work item in the store; and, for the actual cost of a subscription (Phase 2), the
agent outputs and the declared usage of every billing period that meets the period ([metrics.md](metrics.md) › Calendar
time, › Cost). No other report reads the whole history of a work item or the outputs of a billing period. It leaves out
the events that a purge blocks, that a retraction cancels, and that broken lines hold, and then computes in the order of
the modules: `selection`, `metrics`, `attribution`, `declared`, `cost` for `report period` only, and `reports`.

## Files of a machine

The ledger uses these folders, where `$XDG_STATE_HOME` is `~/.local/state` and `$XDG_DATA_HOME` is `~/.local/share` when
the variable is not set:

| Operating system | Machine-local data folder | Default store folder |
|---|---|---|
| Windows | `%LOCALAPPDATA%\ai-effort-ledger\machine` | `%LOCALAPPDATA%\ai-effort-ledger\store` |
| Linux | `$XDG_STATE_HOME/ai-effort-ledger/machine` | `$XDG_DATA_HOME/ai-effort-ledger/store` |
| macOS | `~/Library/Application Support/ai-effort-ledger/machine` | `~/Library/Application Support/ai-effort-ledger/store` |

The machine-local data folder ([ingestion.md](ingestion.md) › Store) holds:

| Path | Content |
|---|---|
| `machine.toml` | the machine configuration: `machine` (the machine identifier), `installation` and `salt` (the salted hash of the installation identifier), `store` (the store folder, when it is not the default), and a `[native_logs]` table with a list of folders for each agent tool, which its adapter reads or searches ([claude-code-adapter.md](claude-code-adapter.md) › Native logs) |
| `repositories.json` | the root commit of each repository already read, by the path of its common git directory; the remotes are read again at every ingestion |
| `stores/<store>/lock` | the lock of the machine and that store |
| `stores/<store>/sources.json` | the instant of the last ingestion of each folder of native logs, the size, the time of change, and the version of the ledger that read it, of each file of native logs already read, the sessions with events held back, and the purges already applied |
| `stores/<store>/last_detached.json` | the JSON document of the last run of `ingest --detach` (Phase 3): that of its copy when the copy ran, else that of the command; absent when no run used `--detach` |
| `stores/<store>/index.sqlite` | the local index of that store |

`<store>` is the first 16 hexadecimal characters, in lower case, of the SHA-256 hash of the absolute path of the store
folder, with links resolved; on Windows the ledger reads the path itself in lower case before the hash, so that two ways
to write the same folder give one `<store>`. A move of the store folder therefore gives a new `<store>`, a new local
index, and an ingestion that reads every native log again; the store keeps one copy of each event key. The installation
identifier is `MachineGuid` of the Windows registry, `/etc/machine-id` on Linux, and `IOPlatformUUID` of `ioreg` on
macOS ([installation-identifier-2026-12.md](../research/installation-identifier-2026-12.md)).

The store metadata of a machine, `machines/<machine>.toml` in the store folder, holds one key, `label`.

## Local index

The local index is an SQLite database (`sqlite3` of the standard library) that holds every event of every segment with
its segment and line, and for each segment the number of bytes that it indexed, the SHA-256 hash of its last indexed
line, and the chained hash of its indexed lines: the SHA-256 hash of the 32 bytes of the chained hash of the lines
before it followed by the bytes of the line with its line break, starting from the hash of no bytes; a report shows it
as lowercase hexadecimal text. To bring it up to date, the ledger reads only the new bytes of a segment whose last
indexed line is still at the same place, reads again a segment where it is not, such as after a purge, and removes the
events of a segment that no longer exists. When another version of the ledger wrote the index (Phase 2), or when its
index format is another one, the ledger builds it again: each event is in the index as the reader of the version that
wrote it decoded the event. It adds the lines of a segment in one transaction, keyed by segment and byte offset, so a
report and an ingestion that bring it up to date at the same time add each line once. The index holds SQL indexes on the
instant and on the session of each event: a report finds the sessions that meet its period through the instant, then the
event keys of those sessions through the session, then the copies of those keys, so that what it reads follows its
period and not the length of the history of the store. The database runs in WAL mode, every connection sets a busy
timeout of 30 seconds, and a command that cannot write within the timeout stops with exit code 1. No result depends on
the index: a report with an empty index gives the same figures. The first command that needs the local index of a
store on a machine makes it, also a command that then stops.

## Concurrency

The lock is a lock of the operating system on the file `stores/<store>/lock`. Every command that writes to the store,
or appends to the person configuration, takes it; the operating system releases it when the process ends, so a lock
never stays after a crash. A command that cannot take the lock within 10 minutes stops with an error. Reports take no
lock — they read the lines that the segments hold, and ignore a last line without a line break — except a report with
`--freeze`, which writes a frozen report into the store folder and takes the lock.

A machine writes each event as one complete line and flushes it. A purge writes the new segment to a new file and then
replaces the old one in one operation of the file system; when another process holds the segment open, the purge tries
again until the time limit of the lock. Two machines never write the same file; the person configuration is the only
file that more than one machine can change, and ADR 0017 gives its conflicts to the person. On one store folder with no
file-sync service, the lock of one machine does not hold the other ([configuration.md](configuration.md) › Writes).

## Report record

Every report records: the version of the ledger and of `tzdata`; the report parameters, the identity rules, category
rules, and work-item rules, and the dated facts that it used; its configuration errors; and the state of the store that
it read: for each segment, its path, the number of bytes read, and the chained hash of those lines from the local index,
and the broken lines that it skipped. A frozen report is kept as given in `frozen/<machine>/<id>.json` of the store
folder, and only the machine that wrote it removes it with `frozen remove`; the rule of the frozen reports, and what a
later report of the same period shows against them, is in [command-line.md](command-line.md) › Frozen reports.

## Tests

Tests use `unittest` of the standard library: `python -I -m unittest discover -s tests`, in a virtual environment with
the package installed in editable mode (`uv pip install -e .`, or `python -m pip install -e .` as the workflow
does).

- **Unit tests** for each module.
- **Scenario tests**: the scenarios of the prototype ([validation-2026-11.md](../research/validation-2026-11.md)), with
  values computed by hand for the core in `tests/test_scenarios.py`, run on the core; every rule of
  [metrics.md](metrics.md) has at least one scenario from the phase that builds it, among them the two modes of manual
  entries, a manual entry without an interval (Phase 2), the timesheet proposal and the division of a given total,
  a change of the day start hour, a day with a change of daylight saving, a journey to another time zone, overlapping
  annotations, and work that crosses the start or the end of a report period.
- **Adapter fixtures**: small native logs written by hand, with the record types and keys of
  [claude-code-adapter.md](claude-code-adapter.md) and invented text; one fixture for each row of its table of records.
  No fixture holds text copied from a native log (CLAUDE.md › Privacy).
- **Store tests**: store folders that act as two machines and a file-sync service with a delay: half-written last lines,
  broken lines, purges with and without a corrected version, timesheet confirmations of the same day from two machines;
  and (Phase 2) a store that acts as two machines on one store folder, with no file-sync service, as a Linux environment
  and its host use, where each machine reads whole what the other wrote: the segments, a purge, an append to the person
  configuration from each machine in turn, and a frozen report.
- **Order tests**: the same native logs in any order of files, and the same segments in any order, give the same store
  and the same reports; two stores are the same when they hold the same event keys, and each key with the same fields
  except `ingested_at`. The report of a day gives the same figures for that day as a report of a longer period that
  holds it.
- **Report tests**: the text and JSON output of the commands, in English and Italian, against expected files: on fixture
  stores the commands that read one or write into one, each command that writes on a fixture store of its own; and on a
  machine that the test prepares, in a temporary home with an invented session of a native log, the commands that
  prepare the ledger or fill the store (`setup`, `schedule`, `machine label`, `ingest`, `config add`).
- A test gives invented shipped rows, or invented models with rows of the person, so that no expected file holds a
  price of a release.
- **Privacy test**: a store built from all fixtures holds only fields of a schema version that the ledger writes, and
  no text of the prompts, responses, tool input, or code of the fixtures.

A GitHub Actions workflow, `.github/workflows/tests.yml`, runs the tests after each push and each pull request on
Windows, Linux, and macOS, with Python 3.11 and the newest Python release, and then runs the static check
`python -I tests/style.py`: it parses every file of the package and of the tests, and names public functions without
type hints, lines longer than 99 columns, and identifiers that the code defines and that hold a word that the glossary
marks _Avoid_ ([lint-tool-2026-11.md](../research/lint-tool-2026-11.md)). It reads the _Avoid_ words from
[GLOSSARY.md](../../GLOSSARY.md), without the text in parentheses of an entry; a word that a glossary term or the title
of the glossary holds is not named, because an _Avoid_ word is wrong only for its own term; an entry of more than one
word is named only as that sequence of words. Names that the code uses from other code, such as the standard library,
are not checked. The check also reads the table of Modules and the line of the build order from this document, collects
every import statement of the package from every file under `src/ai_effort_ledger/` — a module that a string loads at
run time is not a statement — and names an import that the row of its module does not list, a dependency of a row that
no file of the module imports, a dependency or an import that stands below its module in the line of the build order,
and a cycle of the import graph. A row whose module carries the mark of a later phase, such as `cost` (Phase 2), is
checked only once a file or a package of that module exists under `src/ai_effort_ledger/`. The workflow uses only
actions that GitHub publishes, `actions/checkout` and `actions/setup-python`, each fixed to a commit hash.

The validation on real native logs is not a test: it runs by hand on a copy of the native logs, writes only to a folder
that git ignores, and its ratios go to `docs/research/`.

The benchmark is not a test either. `tests/benchmark.py`, whose name does not match the `test*.py` pattern of
`unittest`, writes invented native logs with the record types of the adapter fixtures: 30 days × 10 sessions a day ×
1,000 lines a session, 300,000 lines, by default; the size is an option of the script, and every invented session has
identifiers of its own at any size, so a long store holds no fork. It times, through the command line, the first
ingestion of these native logs, a daily timesheet of one month, and the timesheet and the report of one day; from Phase
2, it also times, on a store of one year with the same sessions a day, the report of one day and the report of one month
with one cost source of type subscription billed by the year, one annotation of a work item over the whole year, and, in
the person configuration, a provider row and a price row for the model of the invented logs, so that the division of the
fee is computed, for the criterion of [product.md](product.md) › Phase 2. A person runs it by hand on a laptop before
each release, and writes the seconds and the processor of the laptop in a dated note in `docs/research/`. Each time is
the span of one call of `cli.main` with `--json`, what the command `ai-effort-ledger` runs, in the process of the
script, from the call to its end: the start of the interpreter and the imports of the package, and the writing of the
invented native logs, are outside every time, and the JSON document goes into a stream in memory, never to the terminal.

## Release

A release is a tag `v<version>` of the repository (see Runtime). The commits and the tag of a release are on the default
branch. The steps, in this order:

1. Run the tests.
2. Run the benchmark on a laptop and write the dated note in `docs/research/` (see Tests); from Phase 2, also refresh
   the shipped rows of the price table and of the provider table from primary sources, in a dated note in
   `docs/research/` ([metrics.md](metrics.md) › Cost).
3. Set the release version in `pyproject.toml`, without the development mark, and in `README.md` › Install. On the same
   laptop, install the version and check it on the machine; the check needs the release version, because a version with
   the development mark writes no store without `AI_EFFORT_LEDGER_DEVELOPMENT=1` and never creates the entry of the
   scheduled ingestion (see Runtime; [command-line.md](command-line.md) › Setup). On a temporary store over the real
   folders of native logs, `ingest` finds new events; with `setup --schedule yes` and `--time` a few minutes ahead,
   `schedule show` names the entry of the scheduled ingestion, and the ingestion runs at its time; then put the machine
   back as it was: `setup --store` made the temporary store the store of the machine, and the entry names it, so run
   `setup --store <the store folder of the person>`, with `--schedule yes --time <the time of the person>` when a
   scheduled ingestion existed, which creates the entry again on the store of the person in place of the temporary one,
   or with `--schedule no` and then `schedule remove` when none existed; then delete the temporary store folder by hand.
   From the release that ends Phase 2, which ships the plugin (Phase 3), also run by hand the check of criterion 7 of
   [product.md](product.md) › Phase 2, at the end of a session of Claude Code with the plugin installed from the working
   tree. Record in the dated note of step 2 that the checks held, without their numbers (CLAUDE.md › Privacy). Commit.
4. Tag the commit `v<version>` and push the tag.
5. Set the next patch version with the development mark in `pyproject.toml`, such as `1.3.1.dev0` after `1.3.0`, and
   commit: every later release, whatever its number, has a higher version.
6. From the release that ends Phase 2, which ships the plugin (Phase 3), move the pin of the plugin in
   `.claude-plugin/marketplace.json` to the release: `ref` to the tag and `sha` to the commit of step 3, and commit.

## Project structure

| Path | Content |
|---|---|
| `src/ai_effort_ledger/` | the package, one module or subpackage for each row of Modules |
| `tests/` | the tests of the package; fixtures in `tests/fixtures/`; the benchmark in `tests/benchmark.py`; the static check in `tests/style.py` |
| `pyproject.toml` | the build tool, the package, its version, its dependency on `tzdata`, and the command |
| `.github/workflows/` | the workflow that runs the tests on three operating systems (see Tests) |
| `.claude-plugin/marketplace.json` | the marketplace of the repository (Phase 3): one entry, the plugin of the ledger, a `git-subdir` source of `plugin/` pinned with `ref` and `sha` to a commit that holds `plugin/`: the latest release commit, or, when no release ships the plugin, a commit on a branch (to confirm with the test install; [ingestion.md](ingestion.md) › To be confirmed) |
| `plugin/` | the plugin of the ledger (Phase 3): its manifest, with the option `ledger_command`, and its hook ([ingestion.md](ingestion.md) › Frequency) |
| `prototype/` | the throw-away prototype; not part of the package |
| `docs/` | specifications, ADRs, research |

## To be confirmed

- Publication of the package on the package index (see Runtime): to decide when a person asks to install the package
  from the index; until then a release is a tag of the repository.
- The table of Project structure against the repository: the row of `docs/` names specifications, ADRs, and research,
  and no row names `backlog/`, while the repository tracks `docs/plans/`, the implementation plans, and `backlog/`,
  the tasks of Backlog.md. To decide: a row or a cell for each, or a sentence that says which parts the table lists.
- The detached copy and its streams (Runtime): the page says that a run of `ingest` that finds the variable
  `AI_EFFORT_LEDGER_DETACHED` prints nothing, while the code writes each `warning:` line, and the `error:` line of a
  stop, to the standard error for the copy too (`cli/output.py` › `emit`); the copy runs with its three streams on
  the null device, so no person sees them. To decide: the sentence says that the copy shows nothing to a person, or
  the copy writes nothing to its streams.

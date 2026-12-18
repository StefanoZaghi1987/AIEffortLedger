# Ingestion

How sources reach the store. Terms follow [GLOSSARY.md](../../GLOSSARY.md); the reasons are in ADR 0004, ADR 0006,
ADR 0009, ADR 0010, ADR 0015, ADR 0018, and ADR 0020.

## Adapters

Each source format has one adapter. An adapter reads its source, drops all text of prompts, responses, tool input, and
code, and writes events as defined in [event-schema.md](event-schema.md). An adapter recognizes the native format
versions it supports; a record type or a structure it does not know produces a warning with the record type and the
format version, never an event with a guessed meaning.

An adapter writes an event only when it is complete by the rules below, which say when a later record of the source can
no longer change it (ADR 0020). A response of a model is complete when a later record of the same agent exists; a tool
call is complete when its tool result exists, or, for a tool that the provider runs inside the response, when the
response that holds it is complete; a decision request of a permission is complete when its tool result exists; and the
events of a subagent are complete when the tool result that links the subagent to its call exists. When the files of a
session have not changed for the settle time (default 4 hours, a single value of the person configuration), every event
of the session is complete; a tool result that arrives later finds its tool call stored without size counters. An event
that is not complete stays out of the store, and the next ingestion reads it again, so the same native log gives the
same store at any hour of ingestion, once the settle time of each of its sessions passed (ADR 0002). Four cases depend
on the hour or the order of ingestion: a tool result that arrives after the settle time; a copy of a line of a response
that the file of another agent of the session writes after the response is complete, whose usage the store keeps only
when no ingestion stored the response before the copy existed ([event-schema.md](event-schema.md) › Keys and
invariants); a forked session whose copied events entered the store before the session that holds them as its own
([event-schema.md](event-schema.md) › Keys and invariants); and the repository identity, which the first ingestion of an
event reads from the folder as it is at that hour (see Repository identity).

An adapter sets the invocation of each event from what the source shows, and writes a prompt whose invocation is neither
interactive nor of unknown invocation as a notification. A value that the adapter does not know gives invocation
`unknown` and a warning that names the value. When a later version of the ledger knows the value, a purge that names
that version as its corrected version lets the next ingestion write the events again with their invocation, while the
native log exists (ADR 0015).
An adapter sets invocation `orchestrated` only when the source shows a sign of it.

Each adapter maps native tool names to tool categories with its own table. Each ingestion warns once for each tool name
that it finds, that the table does not list, and that no category rule matches ([configuration.md](configuration.md) ›
Matching); a category rule such as `mcp__*` → `other` stops the warnings for all tools of MCP servers.

Each adapter reads the folders of native logs that the machine configuration lists for each of its agent tools: setup
writes there the folders that each agent tool uses on the machine, and the person can add more
([command-line.md](command-line.md) › Setup). A session identifier can be held by more than one folder of one agent
tool: two folders of native logs that the machine configuration records, two launch folders of one folder of native
logs, or two folders of native logs below one folder that the machine configuration records as well. When one copy of
such a session is selected, the ledger reads every copy and keeps one event by event key. Under one key, the copy that
reads more records of the native log for that event gives it, and a record counts for every event to which it gives a
field, such as the result of a tool call for its call and the result that links a subagent for the events of that
subagent; at equal counts, the first copy by the order of the list of the machine configuration and then of the folder
names gives it. Each new event counts for the folder that the machine configuration records for its agent tool and that
holds the copy that gives it; a session with held-back events counts once, for the first of those folders by that order
([command-line.md](command-line.md) › JSON documents). A copy is behind another when the other gives every event key
that it gives, as the same event or as an event that reads more records, and the copy holds no key that the other lacks.
When each of two copies is behind the other, they give the same events and the ledger warns `ambiguous_session_folder`;
when one alone is behind the other, as a copy that stopped earlier, it warns nothing; otherwise it warns
`session_copies_differ` and completes with the exit code for incomplete figures ([command-line.md](command-line.md) ›
Exit codes). The ledger has these adapters:

| Adapter (`source`) | Sources | Specification | Phase |
|---|---|---|---|
| `claude-code-jsonl` | native logs of Claude Code and of Claude Desktop | [claude-code-adapter.md](claude-code-adapter.md) | 1 |

## Store

The store is a folder of segments (ADR 0010). Ingestion on a machine appends events only to the segments of that machine
and never changes a segment of another machine. A lock of the machine and the store serializes ingestions that start at
the same time, such as a scheduled run and a hook. Each machine keeps a local index derived from all segments; the index
is never shared and can be rebuilt ([architecture.md](architecture.md) › Local index). Every read ignores the copies
that a purge blocks, in any segment (see [event-schema.md](event-schema.md)). Before it appends an event, ingestion
checks the purges of all segments, and it removes blocked copies from the segments of its own machine. A purge with a
corrected version names the sessions that hold its keys. When a machine finds such a purge and its own version is that
corrected version or newer, its next ingestion reads again those sessions whose native logs still exist, and the machine
records the purge as applied; a machine with an older version leaves the purge to a later version.

A segment has one writer, so two machines must never share an identifier, while a new identifier is always safe: the old
segments only stop growing. At setup on a machine, the ledger creates a random machine identifier and keeps it in the
machine configuration, in the machine-local data folder of the operating system ([architecture.md](architecture.md) ›
Files of a machine), never in the store and never in a folder that a roaming profile copies. Next to it, the ledger
keeps a salted hash of the installation identifier; when the installation identifier differs from the one the ledger
hashed, the ledger creates a new machine identifier. A clone of a virtual machine can keep the installation identifier
([installation-identifier-2026-12.md](../research/installation-identifier-2026-12.md)); when it does, it keeps the
machine identifier of the original, and to give the clone its own, remove the machine configuration from its
machine-local data folder and run `setup` again on it with the same options. Every command that writes checks the hash
first. Where the operating system gives no identifier, this check does not apply. The salt is 32 random hexadecimal
characters, and the salted hash is the SHA-256 hash of the UTF-8 bytes of the salt followed by the installation
identifier, as lowercase hexadecimal text. The person gives each machine a machine label, which the machine writes in
its own file of store metadata and reports show; the label can change at any time.

A Linux environment is a machine of the person: its install, its machine configuration, and its segments are its own.
Its store can be the store folder of its host, reached through the folder where the environment mounts the disks of its
host, with no file-sync service ([wsl-store-folder-2026-12.md](../research/wsl-store-folder-2026-12.md)). A copy of an
environment, such as a distribution exported and imported again, is a clone of a virtual machine (see above). The
scheduled ingestion of an environment runs only while the environment runs.

The store folder has this layout, and every file has one writer (ADR 0010):

| Path | Content | Writer |
|---|---|---|
| `segments/<machine>/<YYYY-MM>.jsonl` | the events that the machine wrote in that month of `ingested_at` (UTC) | that machine |
| `machines/<machine>.toml` | the store metadata of the machine: its label | that machine |
| `configuration.toml` | the person configuration ([configuration.md](configuration.md)) | the person |
| `frozen/<machine>/<id>.json` | a frozen report, as given ([command-line.md](command-line.md) › Frozen reports) | the machine that froze it, which alone removes it with `frozen remove` |

A machine appends only to the segment of the current month, so an older segment changes only through a purge, which
writes the new segment in a new file and then puts it in the place of the old one.

A reader ignores a last line of a segment that has no line break, without a warning, because a machine or a file-sync
service is still writing it. Before it appends, a machine cuts such a last line from the end of its own segment, under
the lock: its bytes are an append that stopped, never an event, so the next event starts on a line of its own. A line
that is not a valid event in another position is a broken line: it stays out of
every report, and the report warns with the segment and the line number, and completes with the exit code for incomplete
figures ([command-line.md](command-line.md) › Exit codes). An event of a newer schema version is not a broken line
([event-schema.md](event-schema.md) › Encoding). The order of the names of segments, which settles two copies of an
event with the same `ingested_at` (see [event-schema.md](event-schema.md)), is the order of these paths as text. The
lock and the record of the last ingestion of each folder of native logs are facts of one machine and one store: they
stay in the machine-local data folder, next to the machine configuration, outside the store, with one copy for each
store that the machine uses ([architecture.md](architecture.md) › Files of a machine).

## Frequency

Native logs disappear after the retention period of their agent tool (30 days by default for Claude Code). Ingestion
therefore runs:

- on a schedule much shorter than the shortest retention period of the sources in use (default: daily);
- at the end of a session of Claude Code, through the `SessionEnd` hook of the plugin of the ledger (Phase 3).

The hook (Phase 3) is one command hook with `"async": true`, in exec form, that runs `ingest --detach`: its `command` is
the plugin option `ledger_command`, `ai-effort-ledger` by default, which Claude Code substitutes into it (to confirm
with the test install; see To be confirmed), so a person whose `PATH` does not hold the command gives its absolute path,
which setup shows ([command-line.md](command-line.md) › Setup). With `--detach`, the command starts a copy of itself
that is fully detached from Claude Code, with the means of the standard library — a new process session on macOS and
Linux, a detached process on Windows — and with the machine-local data folder as its working folder, never the folder of
the hook, and returns at once, so neither the end of the session nor the end of Claude Code waits for the ingestion or
stops it; the lock serializes the copy with a scheduled ingestion that runs at the same time. The hook writes no event
of its own; it only starts an ingestion of the native logs. An event of the session that is not complete yet, such as
its last response, enters the store at the first ingestion after the settle time. The scheduled ingestion stays, for a
session whose end runs no hook, such as one that ends in a crash, and for the events that the settle time completes when
no session ends after them. A worktree needs no hook: when an agent tool removes a worktree before an ingestion reads
its events, ingestion infers their repository identity from the nearest existing parent folder (ADR 0018; see Repository
identity).

Setup shows the scheduled task and creates it only when the person agrees, and only in a scheduler that keeps each task
as its own entry: the Task Scheduler on Windows, a launchd agent on macOS, or a systemd user timer on Linux. The task is
an entry of the ledger, so the ledger changes nothing that another program owns, and a command removes it. Where only
cron exists, whose table of the person is one shared file, setup and `schedule show` show the whole line to add, in the
text and in the JSON key `cron_line` ([command-line.md](command-line.md) › JSON documents). The line writes a `%` of the
path of the installed command as `\%`, which cronie strips back to the percent before the shell runs the line, when the
path holds an even number of backslashes right before the `%`, zero included. After an odd number the ledger has no form
of the word that carries the `%` to the shell, so there is no line: setup and `schedule show` stop with the code of a
wrong value that names the install folder. The store folder keeps its refusal: a `%` in it stops setup and
`schedule create` with the code of a wrong value, because the person chooses that folder and can choose another. When
the person does not agree, or the run cannot ask, such as a run without a terminal, setup only shows the task.

The entry of the scheduled ingestion has the name `ai-effort-ledger-ingest`, by which `schedule show` and
`schedule remove` find it. It runs the absolute path of the installed command `ai-effort-ledger` with
`ingest --store <store folder>`, once a day at the time of `--time` of `setup` or `schedule create` (default 12:00),
in the local time of the operating system of the machine, without a visible window where the scheduler allows it: on
Windows the entry runs the GUI launcher `ai-effort-ledgerw`, when it is beside the command, and the command otherwise
(ADR 0031). When the ledger finds no absolute path of the installed command, `schedule create` stops with
`installed_command_not_found`, and setup warns with the same code, creates no entry, and goes on with its next step;
where only cron exists, `schedule show` stops with the same code, and setup gives `cron_line` `null`
([command-line.md](command-line.md) › Exit codes). It runs a missed start as soon as possible: the Task Scheduler with
its setting to start a missed task when it can, a systemd timer with `Persistent=true`, and launchd when the computer
wakes. The advice of a scheduled ingestion names the retention period of each agent tool; on Linux it also names
`loginctl enable-linger`, because a systemd user timer runs only while the person is logged in, unless linger is on for
the person.

For each folder of native logs, every ingestion records its own instant. Before it reads a file, the ingestion records
its size and its time of change; the next ingestion reads the file again when one of them changed. When the time since
the previous ingestion of a folder is longer than the retention period of its agent tool, the agent tool can have
deleted files that changed after that ingestion before any ingestion read them: the ingestion warns that events may be
lost, names the folder and the interval, and completes with the exit code for incomplete figures.

Each adapter declares the retention setting of each of its agent tools ([claude-code-adapter.md](claude-code-adapter.md)
› Retention). Setup shows the retention period that the agent tool applies and what it means: events of a native log
that a longer gap in ingestion lets the agent tool delete are lost, and a purge that names a corrected version brings
back only events whose native log still exists (ADR 0015). Setup advises a longer retention period, shows the setting to
change, and states its cost: the native log keeps the text of prompts, responses, and code on the disk for longer. The
person decides; the ledger never changes the settings of an agent tool.

## Repository identity

Repository identity is an observation on events; identity rules turn it into a project at report time (ADR 0009). The
ledger resolves the repository of a folder by reading files, never by running git inside a folder taken from a source
(ADR 0004): it finds `.git` (a folder, or a file that points to a worktree folder), follows `commondir` to the common
git directory, and reads the remote URL from its `config`, or the root commit from the object store when no remote
exists.

The remote is the first one in the list of preferred remote names of the person configuration (`["origin"]` by default)
that the repository has, otherwise the first remote in the alphabetical order of the names, as text. Its URL becomes a
repository identity in these steps: for a URL with a scheme (such as `https://` or `ssh://`), remove the scheme, the
user information with any password or token, and the port; for an address without a scheme (`user@host:path`), remove
the user and write `host:path` as `host/path`; remove a final `/`, then a final `.git`; write all in lower case. No
credential reaches the store. When the SSH URL and the HTTPS URL of a repository differ only in these parts, the two
clones have one repository identity. When a host writes them with different paths, an identity rule joins the two
identities. The lower case also gives one repository identity to two repositories of one host whose paths differ only in
case; a host that serves them as two needs an identity rule on the branch or the folder of the two clones. The ledger
reads only the `config` file of the common git directory, without its `include` files and without `insteadOf` rewrites.
A remote that is a local folder or a `file://` URL is not used, because its path names folders of the machine; the
ledger takes the next remote, or the root commit.

The root commit is the commit that the ledger reaches from the `HEAD` of the common git directory, resolved through the
reference files and `packed-refs`, by following the first parent of each commit until a commit has no parent. The ledger
reads each commit as a loose object or from a pack file, with its deltas, using only the standard library (`zlib`), and
keeps the root commit of each repository, so it reads the history of a repository once. It reads the remotes from
`config` at every ingestion, so a remote that is added or changed applies to the events that later ingestions write. A
repository that gets its first remote changes from a root-commit identity to a remote identity; an identity rule joins
the two. The repository identity of a root commit is `root-commit:` followed by its hash. The reader covers the `files`
reference backend and object names of 20 bytes (SHA-1).
A shallow clone, whose history stops before its root, and a repository the reader cannot read both leave no
root-commit identity, and the ledger warns.

When the folder of an event no longer exists, ingestion starts the search for `.git` at the nearest existing parent
folder; the repository identity it finds is inferred, and the event records `repo_basis` `inferred` (ADR 0018). The
search for `.git` never reaches the home folder of the person or the root of a drive, so a repository there, such as one
that keeps the settings files of the person, gives no identity to the folders inside it. A `cwd` that is not an absolute
path of the operating system of the machine, such as a path inside a virtual machine, is not resolved. Folders without
git, folders inside virtual machines (such as Cowork sessions), and folders whose search finds no repository resolve
through identity rules ([configuration.md](configuration.md)); otherwise their events are unattributed.

## To be confirmed

- Whether the entry of the plugin in the marketplace of the repository installs as a `git-subdir` source at the commit
  that its pin names ([architecture.md](architecture.md) › Project structure), and whether Claude Code substitutes the
  option `ledger_command`, and its default when the person gives none, into the `command` of the hook
  (`docs/research/claude-code-plugin-2026-11.md`). When the `git-subdir` source fails, the entry is a relative path, and
  the `version` of `plugin.json` changes only at a release, because Claude Code updates a plugin with a version only
  when the version changes; when the default is not substituted, the option is required (Phase 3). The test install
  also checks two limits: that Claude Code runs an async `SessionEnd` hook at the end of an interactive session, and
  that on Windows the copy that `ingest --detach` starts outlives Claude Code when a job object holds its processes.
  To confirm with the test install in a temporary configuration folder of Claude Code, which the plugin builds first.
- How an adapter recognizes sessions that an orchestrator drives, and the session that started them: the native log
  of Claude Code shows no known sign. To specify with a real sample.
- The warnings of a session that three folders or more hold (Adapters): the page speaks of two copies, while the code
  gives one warning by pair of copies, in the order of the copies (`adapters/claude_code/reading.py` ›
  `_compare_copies`). To decide: the page says it, or the detail stays in the code.
- The folders that a warning of copies names (Adapters): no sentence says them. The code names the two folders of
  native logs of the copies, or their two launch folders when one folder of native logs holds both
  (`adapters/claude_code/reading.py` › `_folders_of`). To decide: the page says it, or the detail stays in the code.
- An adapter that names no copy of a session (Adapters): the page gives the rule of the copy that gives an event, and
  no rule for a reading that names none. The code counts each event of such a reading for the first copy of its
  session, in the order of the reading (`ingestion/run.py` › `_ingest`); the adapter of Claude Code names a copy of
  each event of its reading. To decide: the page states the rule, or it stays in the code.
- A `config` with a line that git refuses (Repository identity): the page says that the ledger reads the remote URL from
  its `config` and says nothing of a file that git does not read. Git refuses the whole file (`fatal: bad config line`);
  the reader skips the line it cannot read and reads the other remotes, so the repository takes a remote identity where
  git gives none (`repository/discovery.py` › `_read_remotes`). To decide: the page says it, or the reader reads no
  remote of a file that git refuses.

# AI Effort Ledger

The measurement of effort in software work that a person does fully or partly with AI agents, after the work is done.
The same data later supports estimates for new work. Each term gives the Italian equivalent that reports and skills
use in Italian.

## Actors and tools

**Person**:
A human who does, supervises, or reviews the work and whose time is measured.
_Italian_: persona
_Avoid_: user, developer, operator

**Agent tool**:
A program through which a person works with agents, such as Claude Code, Claude Desktop, or Codex.
_Italian_: strumento agentico
_Avoid_: client, assistant, IDE

**Cowork**:
The part of the Claude Desktop application for long autonomous work; its sessions run in a virtual machine, and their
working folders are paths inside that machine.
_Italian_: Cowork

**Provider**:
The company that serves a model and bills its usage, which can differ from the company that trained the model.
_Italian_: fornitore

**Provider identifier**:
The text that names a provider in the price table, the provider table, and a cost source: the registered domain of the
API endpoint of the provider, in lower case, such as `anthropic.com` or `z.ai` (Phase 2).
_Italian_: identificatore del fornitore

**Agent**:
One running instance of a model that executes work: the main agent of a session or a subagent.
_Italian_: agente
_Avoid_: AI, bot, assistant, the name of a product or model

**Main agent**:
The agent that receives the prompts of a session.
_Italian_: agente principale

**Subagent**:
An agent that another agent starts to execute a delegated part of the work.
_Italian_: subagent
_Avoid_: child agent, sidechain

**Foreground subagent**:
A subagent whose starting agent waits for its result before it continues.
_Italian_: subagent in primo piano

**Background subagent**:
A subagent whose starting agent continues without waiting and receives a notification at the end.
_Italian_: subagent in background

**Tool**:
An operation that an agent can call, such as editing a file, running a command, or starting a subagent; not to be
confused with an agent tool, which is what the field `tool` of an event holds.
_Italian_: tool
_Avoid_: function, command (as the generic term)

**MCP server**:
A program that gives an agent tool more tools through the Model Context Protocol, such as the tools whose names start
with `mcp__` in Claude Code.
_Italian_: server MCP

**Plugin**:
A package that adds hooks and skills to Claude Code, which the person installs from a marketplace; the plugin of the
ledger runs commands of the ledger and changes nothing that Claude Code owns (Phase 3).
_Italian_: plugin

**Plugin option**:
An option of the manifest of the plugin of the ledger whose value the person gives, such as `ledger_command`, the
command that its hook runs, `ai-effort-ledger` by default (Phase 3). A person whose `PATH` does not hold the command
gives its absolute path, which setup shows.
_Italian_: opzione del plugin

**Marketplace**:
A catalogue in a git repository from which a person installs plugins of Claude Code (Phase 3).
_Italian_: marketplace

**Skill**:
A set of instructions that an agent of Claude Code loads for one purpose, such as the proposal of price rows for
`config add price` (Phase 3).
_Italian_: skill

**Tool category**:
The normalized class of a tool, the same for every agent tool: edit, execute, read, search, web, delegate, decide, or
other.
_Italian_: categoria di tool

**Category rule**:
A rule of the person configuration that gives a tool category to the tool names it matches, at report time, in place
of the category that the adapter stored.
_Italian_: regola di categoria

**Session**:
One identified exchange between an agent tool and the person, script, schedule, or program that drives it; a resumed
session continues it, a forked session is a new session that starts with a copy of its history.
_Italian_: sessione
_Avoid_: chat, conversation, transcript (the transcript is a source, not the session)

**Session start**:
The event that marks the start of a session. The native log of Claude Code has no record of it, so its adapter writes
none.
_Italian_: inizio della sessione

**Session end**:
The event that marks the end of a session; a turn ends at it. The native log of Claude Code has no record of it, so its
adapter writes none, and a turn that the native log leaves open ends by the stale limit.
_Italian_: fine della sessione

**Launch folder**:
The folder of the native logs that holds the files of the sessions that an agent tool started from one working
folder; its name plays no part in the identity of a session.
_Italian_: cartella di avvio

**Session identifier**:
The identifier that an agent tool gives to a session; the name of the files of the session holds it. Two folders of one
agent tool can hold the same session identifier, each with a copy of its files.
_Italian_: identificativo di sessione

**Behind**:
Of two copies of one session in two folders of one agent tool, a copy is behind the other when the other gives every
event key that it gives, as the same event or as an event that reads more records of the native log, and it holds no
key that the other lacks. A copy that stopped earlier is behind the later one.
_Italian_: arretrata

**Original**:
Of a forked session and the session whose history it copies, the one that holds records of its own, without a copy in
the other, inside the time range of the shared records; the shared events belong to it. When both sessions or neither
hold such records, the session whose identifier sorts first is the original, and the adapter warns.
_Italian_: originale

**Fork instant**:
The timestamp of the last record that a forked session shares with its original.
_Italian_: istante del fork

**Invocation**:
How the prompts of a session arrive: interactive (a person types them), headless (a script or a command line gives
them), scheduled (a schedule starts the session), orchestrated (another program or session drives it), or unknown (the
source shows none of them); a resumed session can arrive in another way. The event schema holds it as the `invocation`
of the events of a session.
_Italian_: modalità di avvio

**Machine**:
The computer, or a Linux environment on it, on which the work of a session happened; the ledger identifies it with a
random identifier kept on the computer and shows its machine label.
_Italian_: macchina

**Machine identifier**:
The random identifier that the ledger creates for a machine at setup and keeps in its machine configuration, the only
place where a machine reads its own identifier; the ledger creates a new one when the salted hash of the installation
identifier changes. Events, segments, the files of store metadata, and frozen reports name the machine by it. The text
of a command shows the machine label when the store holds one and the identifier otherwise; `setup` and `machine label`
show the identifier, and the label beside it when the store holds one.
_Italian_: identificativo della macchina

**Machine label**:
The name that the person gives to a machine and that reports show; the machine writes it in its store metadata, and the
person can change it at any time.
_Italian_: etichetta della macchina

**Installation identifier**:
The identifier that the operating system gives to its installation; the ledger keeps only a salted hash of it, to see
when the machine-local data folder is on another installation.
_Italian_: identificativo dell'installazione

**Linux environment**:
A Linux system that runs in a virtual machine on the computer of the person, such as WSL; it is a machine of the
person, with its own install, its own machine configuration, and its own segments. The operating system of the computer
is its host.
_Italian_: ambiente Linux

## Signals and decisions

**Human signal**:
An event that shows that a person attended to the work: a prompt whose invocation is `interactive` or `unknown` and
whose source shows a human origin, a queued message, a decision made by the person, or an interruption; a headless
prompt only when the report counts headless prompts.
_Italian_: segnale umano

**Notification**:
A non-human input to an agent, such as the end of a background subagent, a message of another agent, a scheduled
trigger, or a prompt whose invocation is headless, scheduled, or orchestrated.
_Italian_: notifica

**Input origin**:
Where a notification comes from: a task notification, a coordinator, a peer, the agent that started a subagent, a
schedule, or a script. The event schema holds it as the `input_origin` of a `notification` event.
_Italian_: origine dell'input

**Prompt**:
A message to the main agent of a session, which a person types or a script, a schedule, or another program gives, as its
invocation shows. The ledger stores it as a prompt, a human signal, only when its invocation is `interactive` or
`unknown` and its source shows a human origin, and otherwise as a notification.
_Italian_: prompt

**Headless prompt**:
A prompt whose invocation is `headless`, which the ledger stores as a notification; a report parameter decides whether
reports count it as a human signal, because no source shows whether a person or a script typed it.
_Italian_: prompt headless

**Queued message**:
A message that a person types while an agent works, delivered to the agent when it can receive it.
_Italian_: messaggio in coda

**Interruption**:
A stop of an agent turn by the person.
_Italian_: interruzione

**Decision request**:
A point at which an agent cannot continue without a decision of a person: a permission request, a question to the
person, or a plan approval.
_Italian_: richiesta di decisione

**Decision**:
The answer to a decision request, by the person or by a configured rule, as its decision source shows; only a decision
of the person is a human signal. Its event ends the blocked time of its decision request; the event of a permission
decision has the instant of its tool result.
_Italian_: decisione

**Decision source**:
Whether a decision request was answered by the person or by a configured rule; only answers of the person are human
signals. The event schema holds the answer of a person as the `actor` `human` of a `decision` event; a native log gives
no event for the answer of a configured rule.
_Italian_: origine della decisione

## Time

**Human time**:
Time in which a person attends to the work, with or without an agent.
_Italian_: tempo persona
_Avoid_: effective hours, ore effettive, active hours, man-hours

**Agent time**:
Time in which an agent executes turns, without its blocked time and without waiting for its own subagents;
the agent time of agents that run in parallel adds up.
_Italian_: tempo agente
_Avoid_: AI hours, machine time

**Blocked time**:
Time in which an agent waits for the answer to a decision request, whether or not the person is present; a permission
request ends at the instant of its tool result, so its blocked time includes the run time of the tool after the
approval.
_Italian_: tempo bloccato
_Avoid_: waiting time, idle agent time

**Calendar time**:
The number of local days from the day of the first to the day of the last event of work of a work item, both included,
over the whole history of the work item; annotations, retractions, and purges are not work, and neither is a
notification, except a headless prompt that the report counts as a human signal (Phase 2).
_Italian_: tempo di calendario
_Avoid_: lead time

**Event of work**:
An event attributed to a work item that records work, from any source: human signals, agent events, tool events,
decisions, manual entries by the local days of their interval or by their day, timesheet entries by their day, and
declared usage (Phase 2). Annotations, retractions, and purges record bookkeeping, not work; a notification is not work
either, except a headless prompt that the report counts as a human signal. The first and the last event of work give the
calendar time of the work item.
_Italian_: evento di lavoro

**Active day**:
A local day that holds at least one event of work of a work item (Phase 2).
_Italian_: giorno attivo

**Turn**:
One unit of agent execution: it starts at an input that reaches an agent with no turn in progress, continues through
the tool results, queued messages, and notifications that arrive while it is in progress, and ends at the last agent
output before the agent waits, with no tool call pending, for a prompt or a notification, at an interruption, at the
end of the session, or at its last event when no event follows within the stale limit.
_Italian_: turno
_Avoid_: request, round

**Agent output**:
One response of a model to an agent, with its token usage, request counts, and price factors.
_Italian_: output dell'agente

**Tool call**:
The event at which an agent asks to run a tool, with the tool name, the tool category, and, for an edit with a
successful result, size counters.
_Italian_: chiamata di tool

**Tool result**:
The result of a tool call, returned to the agent that asked for it; an input to that agent that continues its turn in
progress and starts a turn when none is in progress.
_Italian_: risultato di tool

**Stale limit**:
The longest time without any event after which a turn in progress ends at its last event.
_Italian_: limite di stallo

**Idle gap**:
The longest silence that still counts as continuous human time, both in a signal gap and in a response interval.
_Italian_: soglia di inattività
_Avoid_: pause threshold, timeout

**Signal gap**:
An interval of human time between two consecutive human signals of a person, from any of the sessions of the person,
that are not more than the idle gap apart.
_Italian_: intervallo fra segnali

**Response interval**:
An interval of human time from the last agent output or decision request of the main agent or of a foreground subagent
of a session to the human signal of the same session that follows it, when it is not longer than the idle gap.
_Italian_: intervallo di risposta

**Minimum attention time**:
The human time that a human signal counts for when it ends no signal gap and no response interval.
_Italian_: attenzione minima

**Local day**:
The instants whose local time, in the time zone of the person at each instant, is at or after the day start hour of a
date and before the day start hour of the next date; the day of a timesheet and of a daily report.
_Italian_: giorno locale

**Day start hour**:
The local hour at which a local day starts: a dated fact of the person, each hour valid from a local date, 00:00 at
setup; not a report parameter.
_Italian_: ora di inizio giornata

**First day of the week**:
The day on which each week of a report starts, Monday by default; a report parameter of Phase 2.
_Italian_: primo giorno della settimana

**Dated fact**:
A value of the person configuration that is valid from an instant or a local date until the start of the next value of
the same list, such as a time zone or a day start hour, or until the end that it names, such as the `to` of a cost
source (Phase 2), and with no end when it has neither; a change adds a value and keeps the earlier ones.
_Italian_: dato datato

**Time-zone history**:
The dated list of the time zones of a person, each valid from an instant, in the person configuration.
_Italian_: storico dei fusi orari

**Presence span**:
The interval from the first to the last human signal of a person in one local day.
_Italian_: arco di presenza

**Activity class**:
One of five mutually exclusive states of an instant: person only (solo persona), supervised (supervisionato), unattended
(non supervisionato), blocked (bloccato), idle (inattività).
_Italian_: classe di attività
_Avoid_: autonomous hours, background time (for unattended)

**Parallel ratio**:
The measured agent time of the person, of a project, or of a work item, divided by the union of the agent time intervals
behind it; 1 when no two agents work at the same instant.
_Italian_: rapporto di parallelismo

**Manual entry**:
Human time that a person declares because no source recorded it: an interval, which is either additional to or
overlapping with measured human time, or a duration of one local day with no interval (Phase 2), which adds to measured
human time in full.
_Italian_: registrazione manuale
_Avoid_: estimated day, giorno stimato, fixed summary

**Timesheet entry**:
The human time of a person for one day and one project, with an optional work item, or for the unattributed time of that
day, which has no work item, declared without start and end: the ledger proposes it from the measured human time with
manual entries, and the person confirms or changes it.
_Italian_: voce del registro attività
_Avoid_: estimated day, giorno stimato

**Timesheet proposal**:
The timesheet entries that the ledger computes for one day from the measured human time with manual entries, before the
person confirms them: each value is that time rounded up to the timesheet granularity, or a share of a total that the
person gives; it never enters the store.
_Italian_: proposta del registro attività

**Timesheet confirmation**:
The event that holds the timesheet entries of one day that a person confirms together; the latest confirmation of a day
that is not retracted gives all the timesheet entries of that day.
_Italian_: conferma del registro attività

**Measured day**:
A day with no timesheet confirmation that is not retracted: its human time is the union of measured human time and the
intervals of manual entries, plus the durations of the manual entries without an interval.
_Italian_: giorno misurato

**Declared day**:
A day with a timesheet confirmation that is not retracted: the sum of the timesheet entries of its latest confirmation
is all the human time of the person in that day, and its measured values are evidence.
_Italian_: giorno dichiarato
_Avoid_: closed day, giorno chiuso

**Timesheet granularity**:
The unit to which the ledger rounds the timesheet entries that it proposes, for example 15 minutes.
_Italian_: granularità del registro attività

**Declared usage**:
Agent time, token usage, or cost that a person declares for work that no source recorded, such as a cloud session
(Phase 2).
_Italian_: utilizzo dichiarato

**Measured value**:
A value that the ledger derives from a source other than a manual entry, a timesheet entry, or declared usage.
_Italian_: valore misurato

**Lower bound**:
A figure that is at most the value that it stands for: measured human time is a lower bound, because no source sees
thinking, discussion, or reading away from the tools. A timesheet proposal without a given total is therefore never
lower than measured human time.
_Italian_: limite inferiore

**Declared value**:
A value that comes from a timesheet entry or declared usage; the time of a manual entry is neither a measured nor a
declared value, and the reports show it in the column with manual entries.
_Italian_: valore dichiarato

**Size counter**:
The values that describe the size of an edit without its text: lines added, lines removed, and the file extension; the
size basis of the lines tells whether they come from a patch or from the tool input.
_Italian_: contatore di dimensione

**Size basis**:
The origin of the line counts of a tool call: `patch` when they come from the patch of the change, `input` when they
come from the tool input.
_Italian_: base della dimensione

## Data

**Source**:
A place or a writer that records activity: a native log, a hook, an imported file, or the ledger itself for the
events that its commands write; the `source` of an event, part of its key, is the identifier of the adapter that reads
it, such as `claude-code-jsonl`, or `ledger`.
_Italian_: sorgente

**Native log**:
The files in which an agent tool records its own sessions, in a format that the agent tool defines.
_Italian_: log nativo

**Folder of native logs**:
A folder that holds the native logs of one agent tool; the machine configuration records one for an agent tool, and an
adapter can read several that it holds (`claude-code-adapter.md` › Native logs). The files of a session sit in a launch
folder of a folder of native logs.
_Italian_: cartella di log nativi

**Retention period**:
The time after which an agent tool deletes its native logs.
_Italian_: periodo di conservazione

**Settle time**:
The time without a change to the files of a session after which ingestion takes every event of the session as
complete; 4 hours by default.
_Italian_: tempo di assestamento

**Hook**:
A command that an agent tool runs at a defined point of a session, such as the end of a session, and that receives
data about that point.
_Italian_: hook

**Adapter**:
The part of the ledger that reads one source format and produces events.
_Italian_: adattatore
_Avoid_: parser, collector, importer

**Ingestion**:
The reading of a source by an adapter and the addition of the resulting events to the store.
_Italian_: acquisizione
_Avoid_: import, sync (as the name of the operation)

**Event**:
One atomic, timestamped fact that comes from a source.
_Italian_: evento
_Avoid_: record (for an event), log line, block

**Native identifier**:
The identifier that a source gives to one of its records, or the kind of the event before that identifier when one
record gives more than one event, such as `tool_call:` and the `id` of a block, unique across the sessions of that
source; a forked session starts with copies of the records of its original, a copy keeps the native identifier of its
record, and the copies are one event.
_Italian_: identificativo nativo

**Event identifier**:
The identifier of an event within its session: the native identifier when the source gives one, otherwise the
identifier that the adapter makes from the kind, the timestamp, and the position of the record.
_Italian_: identificativo dell'evento

**Complete event**:
An event that no later record of its source can change; only complete events enter the store.
_Italian_: evento completo

**Held-back events**:
The events of a session that a machine has not stored because they are not complete.
_Italian_: eventi trattenuti

**Event key**:
The identity of an event: its source and its native identifier, or, when the source gives none, its source, its
session, and an identifier that the adapter makes; two copies with the same key are one event.
_Italian_: chiave dell'evento

**Store**:
The private, append-only collection of the events of one person: a folder of segments.
_Italian_: archivio
_Avoid_: database, data file, ledger (the name of the tool)

**Store folder**:
The folder that holds the store: its segments, the store metadata, the person configuration, and the frozen reports.
_Italian_: cartella dell'archivio

**Default store folder**:
The folder of the store in the local user data folder of the operating system, used when the machine configuration
gives no other folder.
_Italian_: cartella predefinita dell'archivio

**Segment**:
A file of the store that one machine writes and no other machine changes.
_Italian_: segmento

**Broken line**:
A line of a segment that is not a valid event; every report leaves it out and names it.
_Italian_: riga non valida

**Local index**:
A file of one machine that holds the events of all segments of a store in a form that reports read fast; it is never
shared, and the ledger can build it again from the segments at any time.
_Italian_: indice locale

**Chained hash**:
The SHA-256 value that covers one line of a segment and the chained hash of all the lines of the segment before it,
which tells the local index where its copy of a segment ends.
_Italian_: hash a catena

**Store metadata**:
The file of the store folder in which one machine describes itself, such as its machine label; only that machine
writes it.
_Italian_: metadati dell'archivio

**File-sync service**:
A program that copies a folder between the machines of a person, so that two machines see the same files after a
delay.
_Italian_: servizio di sincronizzazione

**Conflict copy**:
The extra copy of a file that a file-sync service keeps when two machines changed the file before it copied it; the
person merges it by hand.
_Italian_: copia di conflitto

**Person configuration**:
The settings and rules that a person owns, such as the time-zone history and identity rules: one file
in the store folder, so that every machine of the person reads the same values.
_Italian_: configurazione personale
_Avoid_: settings file, preferences, profile

**Configuration entry**:
One entry of an array of tables of the person configuration, such as a `[[time_zone]]` or an `[[identity_rule]]`, which
holds a dated fact, a rule, a name, a label key (Phase 2) of an allow-list, a cost source (Phase 2), or a row of the
person (Phase 2); `config add` appends one, and the person corrects or removes one with a text editor. Before version
0.1.2, an entry that a version does not know makes the file unreadable; from 0.1.2 (Phase 2), the version leaves it out,
with a warning.
_Italian_: voce di configurazione

**Machine configuration**:
The settings that belong to one machine: its machine identifier, the check of its installation, the location of the
store, and the folders of native logs, in the machine-local data folder of the operating system.
_Italian_: configurazione della macchina

**Machine-local data folder**:
The folder of one machine, outside every store, that holds its machine configuration, its locks, and what it
remembers of its ingestions.
_Italian_: cartella dati della macchina

**Scheduled ingestion**:
An ingestion that a scheduler of the operating system starts every day, from an entry that setup or the command
`schedule create` creates with the consent of the person.
_Italian_: acquisizione pianificata

**Detached copy**:
The copy of the command that `ingest --detach` starts: the same installed command without `--detach`, fully detached
from Claude Code with the means of the standard library — on Windows through the GUI launcher when it is beside the
command — with the machine-local data folder as its working folder, never the folder of the hook; the command returns
at once, so neither the end of the session nor the end of Claude Code waits for the ingestion or stops it (Phase 3).
_Italian_: copia distaccata

**GUI launcher**:
The second launcher of the command, `ai-effort-ledgerw`, which installers write beside `ai-effort-ledger` from the table
`[project.gui-scripts]`: it runs the same command without a console of its own, so on Windows the entry of the scheduled
ingestion and the Detached copy that run it open no console window.
_Italian_: avviatore grafico

**Terminal**:
The console of Windows, or the terminal device of macOS and Linux, where a person reads what the ledger writes
and types an answer. The null device, a pipe and a file are not a terminal: `setup` and `purge` ask a question
only when the standard input is one.
_Italian_: terminale

**Setup**:
The steps with which the ledger starts on a machine: the machine configuration, the person configuration when the store
folder has none, and the scheduled ingestion with the consent of the person.
_Italian_: configurazione iniziale

**Argument**:
A word that a command line gives a command after the command's name: an option, with its value when it takes one, or
a positional value such as the day of `timesheet show`.
_Italian_: argomento
_Avoid_: parameter (of the command line; a report parameter is a value that a report uses)

**Warning**:
A message of a command about a condition that it finds, with a code, values, and one line of text in the language of the
output; the command goes on, and the code decides whether the exit code is 3, for figures that are not complete, or 0.
The code is a stable name, the same in every version and every language.
_Italian_: avviso

**Stop error**:
A fault that stops a command, with a code, values, and one line of text in the language of the output, and exit code 1,
or 2 for wrong use; the events that the command appended before it stay, complete. Not to be confused with a
configuration error, which leaves the figures computable.
_Italian_: errore di arresto

**Declared event**:
An event that a person writes through a command and that declares an attribution or a value: a manual entry, a
timesheet confirmation, declared usage, or an annotation; it stores project identifiers and work item identifiers, never
names; the command `declared` writes, lists, and retracts them, and `timesheet confirm` writes a timesheet confirmation.
_Italian_: evento dichiarato

**Label key**:
A key that the `labels` of an event can hold, from the allow-list of the person configuration (Phase 2).
_Italian_: chiave di etichetta

**Label**:
A label key with a short text that an annotation, a manual entry, or declared usage gives to the events or the values
that it covers; a report can group by the texts of one label key (Phase 2). Not to be confused with a machine label.
_Italian_: etichetta

**Group of no text**:
The group of a report that groups by a label key for the events and values with no text for that key, such as the human
time of the timesheet entries of a declared day; it comes last, and the groups add up to the totals (Phase 2).
_Italian_: gruppo senza testo

**Annotation**:
An event that sets the project, the work item, or labels of a session or a time interval, and adds no time.
_Italian_: annotazione

**Retraction**:
An event that cancels an earlier event without removing it from the store.
_Italian_: ritiro

**Purge**:
The physical removal of events from the store, the only exception to append-only; a purge event keeps the removed keys,
the reason, the time, and an optional corrected version, so that ingestion and merge bring back only copies that the
corrected version or a newer one wrote, and none when no corrected version is given.
_Italian_: eliminazione definitiva

**Writer version**:
The version of the ledger program that wrote an event or the local index; a version between two releases has a
development mark, `.dev` and a number, and comes before the release of the same number.
_Italian_: versione di scrittura

**Corrected version**:
The writer version from which a purge accepts new copies of the keys it removed.
_Italian_: versione corretta

**Schema version**:
The number of the version of the event format that wrote an event; a writer gives each event the lowest version that
holds the event and whose ledgers count it, and an older ledger warns `newer_schema_version` when a report reads in
part, leaves out, or does not use an event of a newer version.
_Italian_: versione dello schema

**Format version**:
The version of the format of a native log that an adapter recognizes, such as the version of the agent tool that wrote a
record; the event schema holds it as `source_format`, which is not part of the event key. A record type or a structure
that the adapter does not know gives a warning with the record type and the format version, and no event.
_Italian_: versione di formato

## Attribution

**Project**:
A body of work to which effort is attributed, such as a product or a contract; identity rules resolve it, and by default
one repository is one project. A project of Claude (a conversation with threads at claude.ai) is not a project of the
ledger.
_Italian_: progetto

**Project identifier**:
The value that names a project for good: identity rules give it, declared events store it, and by default it is the
repository identity; the name that reports show is separate and can change.
_Italian_: identificativo di progetto

**Repository identity**:
The normalized remote URL of a repository, or the hash of its root commit when it has no remote, read from the
repository files; an observation on events, not a project. It is inferred, not observed, when the folder of the event
no longer exists and the ledger reads the nearest existing parent folder.
_Italian_: identità del repository

**Worktree**:
A second working folder of one repository, with its own files and one shared history; an agent tool can create and
remove it, so the folder of a session can disappear while its repository stays.
_Italian_: worktree

**Identity rule**:
A rule of the person configuration that resolves events to a project from their repository identity, folder, branch,
and date.
_Italian_: regola di identità

**Work-item rule**:
A rule of the person configuration that gives events a work item from their repository identity, folder, branch, and
date: the work item that it names, or the branch of the event; the work item belongs to the project of the event, and an
annotation wins over it (Phase 2).
_Italian_: regola dell'unità di lavoro

**Configuration error**:
A rule or an entry of a configuration that the ledger cannot apply without a guess, such as two matching rules of
which neither is more specific; the ledger applies none of them, the figures stay computable, and the report shows the
error.
_Italian_: errore di configurazione

**Unattributed**:
The bucket of events whose project cannot be resolved, and of a fee of a billing period that no usage explains, kept so
that attributed parts add up to totals; an event with a project and no work item stays in the part of its project that
has no work item.
_Italian_: non attribuito

**Work item**:
One unit of planned work, such as a task, an issue, or an evolution, that collects effort.
_Italian_: unità di lavoro
_Avoid_: activity, job, task (as the generic term)

**Work item identifier**:
The value that names a work item of a project for good: declared events store it, and the name that reports show
is separate, can change, and is the identifier when the person configuration gives none.
_Italian_: identificativo dell'unità di lavoro

**Attribution**:
The assignment of an event to a project, a work item, and other dimensions.
_Italian_: attribuzione

**Split rule**:
The rule that divides human time that the sessions of more than one project or work item can claim, so that the parts
add up to the total.
_Italian_: regola di ripartizione

**Period**:
A calendar interval that a report covers: a day, a week, a month, or a custom interval.
_Italian_: periodo

**Report parameter**:
A value that a report uses to compute or show its figures, such as the idle gap, the timesheet granularity, or the
language; the person configuration gives its default, an option of a command can change it for one report, and every
report records the values it used.
_Italian_: parametro del report

**Frozen period**:
A period whose report was given to someone and is kept as given; later reports show their differences against it.
_Italian_: periodo congelato

**Frozen report**:
The document of a report that the person gave to someone, with its report record and its figures, kept as given in the
store folder; the machine that wrote it removes it, or the person deletes the file of a machine that no longer exists.
_Italian_: report congelato

## Cost

**Token usage**:
The tokens that a model reads and writes, counted per token category, such as input, output, and cache reads.
_Italian_: utilizzo di token

**Token category**:
A class of the tokens that a model reads or writes, with its own price in the price table: `input`, `output`,
`cache_write_5m`, `cache_write_1h`, `cache_read`, and each category that an adapter adds when a provider reports it
separately, such as reasoning output. A count that the source reports as a part of a category is a token part, never a
category.
_Italian_: categoria di token

**Token part**:
A named part of the tokens of one token category that the source reports, such as the thinking tokens of the output;
it is never priced on its own.
_Italian_: parte di token

**Request count**:
The number of requests of one type that a provider charges one by one, such as web searches, in one agent output.
_Italian_: conteggio delle richieste

**Request type**:
A kind of request that a provider charges one by one, such as `web_search`; the set of request types is open, and a row
of the price table gives the price of each per request.
_Italian_: tipo di richiesta

**Price factor**:
A fact of an agent output, other than token usage, on which its price depends, such as the speed mode, the service
tier, or the region where the model ran.
_Italian_: fattore di prezzo

**Price table**:
A dated list of prices per provider and model, for each token category and request type, with a price multiplier for
each value of a price factor, and with other prices above a threshold of input length where the provider has them
(Phase 2).
_Italian_: listino
_Avoid_: rate card, tariff

**Price multiplier**:
The decimal number by which a value of a price factor multiplies every token price of a row of the price table; the
multipliers of the values of one agent output multiply each other (Phase 2).
_Italian_: moltiplicatore di prezzo

**Input length**:
The sum of the input, cache-write, and cache-read tokens of one agent output; a row of the price table can apply only
above a threshold of it (Phase 2).
_Italian_: lunghezza dell'input

**Provider table**:
The dated list that gives the provider of a model from its exact identifier; shipped rows and rows of the person, with
validity intervals; it follows the same layers as the price table (Phase 2).
_Italian_: tabella dei fornitori

**Shipped row**:
A row of the price table or of the provider table that the ledger brings with each release, valid from the date on which
a primary source shows its value in force; a row of the person wins over it while that row is valid (Phase 2).
_Italian_: riga fornita con il programma

**Row of the person**:
A row of the price table or of the provider table that the person writes in the person configuration, valid from the
local day that it names; it wins over a shipped row while it is valid (Phase 2).
_Italian_: riga della persona

**List-price cost**:
The price of token usage and request counts, with the price multipliers of the price factors, from the price table that
applies on the date of use (Phase 2).
_Italian_: costo a listino
_Avoid_: consumption cost, API cost, pay-as-you-go cost

**Actual cost**:
The money that is really paid for model usage, as a cost source gives it or as declared usage declares it (Phase 2).
_Italian_: costo effettivo

**Cost source**:
An account through which a person pays for the usage of the models of one provider in a dated interval; its type is
subscription, metered, or imported (Phase 2).
_Italian_: fonte di costo
_Avoid_: plan, billing

**Allocated cost**:
The part of the fee of a subscription that the ledger assigns to an agent output or to a part of declared usage, and, as
their sum, to a project or a work item, in proportion to list-price cost (Phase 2).
_Italian_: costo ripartito

**Upper bound**:
A figure that is at least the value that it stands for: an allocated cost is an upper bound, because the fee of a
billing period divides only over the usage that the ledger knows (Phase 2). The report states it in a fixed note, not a
warning, and the JSON document marks each actual cost that holds an allocated cost with `upper_bound`.
_Italian_: limite superiore

**Billing period**:
The interval that one charge of a cost source covers, such as one month of a subscription (Phase 2).
_Italian_: periodo di fatturazione

**Provisional**:
Said of a figure of cost that holds a part of a billing period of a subscription that has not ended (Phase 2); the
figure is complete, the report warns `billing_period_open`, and the JSON document marks the actual cost `provisional`.
_Italian_: provvisorio

**Renewal day**:
A local day on which a billing period of a subscription starts; the billing periods follow each other from it (Phase 2).
_Italian_: giorno di rinnovo

**Fee**:
The money that one billing period of a subscription costs, whatever its usage; the ledger divides it over the usage of
the period as allocated cost (Phase 2).
_Italian_: canone

## Reporting

**Report**:
The figures that the ledger computes from the store for a period, with the report parameters and the dated facts that
it used; a timesheet is shown by a report.
_Italian_: report

**Report record**:
The part of a report that tells how it was computed: the version of the ledger, the report parameters, the rules
(identity rules, category rules, work-item rules), the dated facts, the configuration errors, and the state of the
store that it read; a frozen report keeps it with the figures.
_Italian_: traccia del report

**Summary**:
The first part of a report for a person (Phase 2): a short text that gives the answer first — the period or the day, and
for the person the figures that the report computes —, then, each in one sentence, the warnings and the configuration
errors that leave a figure incomplete, unknown, or provisional. It never gives one figure in hours, and it never adds
human time and agent time. A reader who stops after the summary is not misled.
_Italian_: riepilogo

**Method**:
The last part of a report for a person (Phase 2): the definition of each quantity of the report at its first use, in the
words of this glossary; the sentence that human time and agent time are different quantities; the sensitivity of the
human time to the idle gap; the coverage of the report, that is the machines whose segments the report read and the
sentence that work without a native log is not in the report; and what the report does not claim.
_Italian_: metodo

**Output format**:
The form in which a command writes a report for a person: `text`, `markdown`, or `html` (Phase 2). The option `--format`
chooses it, and `text` is the value in use when the option is absent. The JSON document of `--json` is not an output
format.
_Italian_: formato di output

**Effort**:
The human time, agent time, blocked time, calendar time, token usage, and cost of a work item, reported as separate
quantities.
_Italian_: effort
_Avoid_: hours (as a single total), impegno

**Timesheet**:
The record of the human time of a person per day and per project.
_Italian_: registro attività
_Avoid_: report, log

## Development

**Benchmark**:
A run of `tests/benchmark.py` that writes invented native logs and times the first ingestion, the daily timesheet of
one month, the timesheet of one day, and the report of one day, and, from Phase 2, the report of one day and the report
of one month on a store of one year; a person runs it by hand before each release.
_Italian_: benchmark

**Test install**:
An installation of the plugin of the ledger in a temporary configuration folder of Claude Code that confirms how Claude
Code installs the plugin from the marketplace of the repository, substitutes its plugin option, and runs its hook
(Phase 3).
_Italian_: installazione di prova

**Scenario**:
A short sequence of invented events with its figures computed by hand, which a test of the core compares with the
figures that the core computes; every rule of the metrics has at least one, from the phase that builds it.
_Italian_: scenario

**Report test**:
A test that compares the text and JSON output of a command, in English and Italian, against expected files: on a fixture
store for a command that reads or writes one — each command that writes on a fixture store of its own — and on a machine
that the test prepares in a temporary home for a command that prepares the ledger or fills the store.
_Italian_: test di report

**Fixture**:
A small native log, store, or expected output written by hand with invented text, which a test reads; the tests of an
adapter hold one fixture for each row of its table of records.
_Italian_: fixture

**Core**:
The Python package and command-line program in `src/ai_effort_ledger/`, which holds all the logic of the ledger —
ingestion, store, figures, and reports — and runs without any agent integration; it is independent of the agent tool, of
the provider, and of the operating system, and every phase builds on it (Phases 1 and 2 inside the package, and Phase 3
beside it).
_Italian_: core

**Prototype**:
The throw-away program of Phase 0 in `prototype/`, which measures real native logs to answer questions for the
specifications and has its own scenario tests, whose scenarios the tests of the core also run with values computed by
hand for the core; it is not the core.
_Italian_: prototipo

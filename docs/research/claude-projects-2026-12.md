# The projects of Claude and the ledger — research of December 2026

Point-in-time research, written for the task of Phase 2 that asks what a project of Claude leaves on the machine of
the person ([GLOSSARY.md](../../GLOSSARY.md) › Project: a project of Claude, a conversation with threads at
claude.ai, is not a project of the ledger). It rests on three pages of the handbook of Claude Code as they were
fetched on 2026-12-17, and on a count of the folders of native logs of one machine on that day. Facts change with
the handbook and with the versions of the programs; this file is not updated. The research decides nothing alone:
three points stay open until a thread runs on the machine, and that check belongs to the owner.

## The three pages, quoted

| Page | Address | Fetched |
|---|---|---|
| Projects | `https://code.claude.com/docs/en/claude-projects.md` | 2026-12-17 |
| Remote Control | `https://code.claude.com/docs/en/remote-control.md` | 2026-12-17 |
| Cloud sessions | `https://code.claude.com/docs/en/claude-code-on-the-web.md` | 2026-12-17 |

The sentences that this note rests on, each with the page that holds it (the links and the marks of emphasis of a
page are left out here; the words are those of the page):

- "Unlike cloud sessions, which run on cloud infrastructure, Remote Control sessions run directly on your machine and
  interact with your local filesystem." (Remote Control)
- "That thread is a Claude Code session in a folder on your computer" (Projects)
- "Works with the files, tools, MCP servers, and Claude Code settings on that machine, including its hooks and
  permission rules, instead of the project's cloud environment" (Projects)
- "Cloud threads don't pick up anything from the Claude Code setup on your own machine." (Projects: the sentence is
  on the page of Projects, not on that of cloud sessions)
- "With a Claude account, projects are available at claude.ai/code, in the desktop app, and in the Claude mobile app.
  They aren't available in the terminal CLI, the VS Code extension, or the JetBrains plugin." (Projects)

## The three places where work runs

| Where the work runs | What the page says | For the ledger |
|---|---|---|
| A session of Remote Control | "run[s] directly on your machine" | a session of the machine: the adapter reads it today, whatever device drives it |
| A thread on the computer | "a Claude Code session in a folder on your computer", with the hooks and the rules of permission of that machine | the same: a session of the machine, whatever starts it |
| A cloud thread | it takes nothing "from the Claude Code setup on your own machine" | no native log on the machine: the work stays out of each figure until the person declares it (`product.md` › Phase 2 › Problem) |
| The project conversation | where it runs: not stated | nothing is expected on the machine until a file is found |

A thread on the computer is a session of the machine as the adapter reads one today, whatever device drives it and
whatever starts it: the ruling of 2026-12-17 on a project of Claude (`GLOSSARY.md` › Project, › Session, › Machine;
`product.md` › Phase 2 › Problem).

## The correction of a dialog

The dialog of the ruling said of the project conversation what the page says of a cloud thread. The page of Projects
does not say where the project conversation runs. It says where the person reaches it (claude.ai/code, the desktop
app, the mobile app) and what it does: "one long-running session where Claude acts as the Project coordinator". Of
the lines of the page that hold both "conversation" and "cloud", "cloud" always qualifies a thread, a scheduled task
or an environment, never the conversation. This note writes "not stated" for where the conversation runs, and "no
file found on the machine" for what the count below does not find.

The page names a view of the usage of a project ("Open Usage in Project settings to see token use by thread") and no
file and no export of that usage; it names no folder and no record of a thread.

## What the machine holds today

A count by names and by patterns of names on the folders of native logs of one machine, on 2026-12-17, by a script
that writes names and counts alone: no name of a folder, of a project or of a person, and no text enters this note.
The note keeps the three totals of the sample and gives every other count as a share of a named whole, as
[native-log-survey-2026-11.md](native-log-survey-2026-11.md) does. The machine was at work: the shares move with the
day.

| What was counted | Value |
|---|---|
| Folders of native logs, by the rule of `claude-code-adapter.md` › Native logs | one of Claude Code, the others of Claude Desktop |
| Launch folders under the folder of Claude Code | more than one; their count is a measurement of the person and is not kept |
| Files | 1,936 (a total of the sample): 8.0 % are session files of the main agent (86 % of them under the folder of Claude Code, 14 % under those of Claude Desktop), 38.4 % are files of subagents, and 53.6 % are neither |
| Records, counted after a JSON parse of each line | 376,486 (a total of the sample), in 27 types; 0 lines invalid (a total of the sample) |
| Records by entry point | as a share of the records: `cli` 99.0 %; `local-agent` 0.7 %; none 0.3 % |

What the page of Projects lets one expect, and what the machine holds:

| Expected from the page | Found on the machine |
|---|---|
| A session file of a thread on the computer | session files exist; which of them belong to a thread of a project is not told by names and counts |
| A file of the project conversation | no file found on the machine |
| A file of the usage of a project | no file found on the machine |
| A file of a cloud thread | no file found on the machine: no entry point names the cloud |

No folder and no file holds a word of the page in its name (conversation, coordinator, thread, remote, cloud,
project). Signs that a thread of a project may leave are present today: the record types `bridge-session` (0.6 % of
the records) and `session-owner` (0.8 %), and the keys `origin`, `promptSource`, `turnOrigin` and `queueOrigin` of the
records of type `user`. Whether they belong to a thread, to a session of Remote Control or to a session started by a
person is not told by names and counts.

## The three unknown points

Only a thread on the computer of the owner settles them. Each stays open until the check runs, and none is written in
a page of the specification.

1. Which folder holds the native log of a thread, and whether the ledger reads it as it reads a session started by a
   person.
2. Where the project conversation runs, and whether its prompts leave a file on the machine.
3. What a cloud thread leaves on the machine.

## The options and the chosen one

| Option | Pros | Cons | Cost |
|---|---|---|---|
| Measure the computer and sample a thread at the first thread on the computer of the owner, then give the adapter its rule (chosen) | the rule rests on a file that exists, not on a sentence of a page | the result waits for a thread | this note, one check of about ten minutes, and at most one small task to the adapter; the hooks can follow later |
| Hooks now | a hook sees a thread as it starts | built before any file is seen: the shape of the record of a thread is not known | a task of the adapter and of the plugin, and a correction if the shape differs |
| Declare by hand only | nothing to build | a thread on the computer leaves a native log that no figure reads | the time of the person, for each thread |

The chosen option is the ruling of 2026-12-17: every session that runs on a machine of the person counts as today, a
thread included (`product.md` › Phase 2 › Problem). Not offered: that the ledger reads the usage of the account from
the network (`product.md` › Non-goals: no network access).

## What the check settles

The check runs at the first thread on the computer of the owner, in a folder that holds nothing personal: one thread,
one message in the box of the thread, one message through the project conversation, and one permission that the
thread asks. The count above runs before and after it, and the list of the check stays outside the repository. When a
file of the thread is found, the ledger reads it on a temporary store: if it reads the thread as a session started
by a person, nothing changes; if it does not, one small task gives the adapter its rule. When no file is found, the
page said so, and this note stands with "no file found on the machine".

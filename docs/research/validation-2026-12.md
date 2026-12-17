# Validation of the core against the prototype — 2026-12-17

Point-in-time validation of the core against the prototype on the copy of the native logs of one machine of
2026-12-17 ([native-log-survey-2026-12.md](native-log-survey-2026-12.md)): 868 files, 358,054 records, 0 lines that
are not valid JSON. The core is the files of `src/` at `fbb2ac0`, run with a temporary home and a temporary store:
`setup` with its first ingestion, a second `ingest --json`, then `report day --json` for each local day of the range.
The prototype is `prototype/validate.py` and `prototype/measure.py`, the files of `prototype/` as task T0.35 lands
them, unchanged since the runs. Ratios only, the core over the prototype; the absolute values stay in
`prototype/out/validation-2026-12-17.md` and in the temporary store, neither tracked. The figures are those of the
core before task T0.38 (see the agent time below). This file is not updated afterwards.

## The core against the prototype by local day

The quantities, by local day of the machine on both sides: the human time (`person.human_time` of `report day`); the
agent time (`person.agent_time`, the sum over the agents as `metrics.md` › Agent time defines it, over the sum of the
prototype); the prompts (the `prompt` and `interruption` events of the store over the prompts of the prototype, which
hold the interruptions); the human signals (the `prompt`, `queued_message`, `interruption`, and `decision` events of
the person over the prompts, decisions, and queued messages of the prototype). The blocked time and the activity
classes of the core were read and are not compared: the prototype gives no blocked time by day. Every document of
`report day` is a `measured_day`; 11.1 % of the days of the range hold the quantities of the prototype, and the table
reads those.

| Quantity | Median | p10 | p90 | Days outside 0.9 to 1.1, share of the days | Over the range |
|---|---|---|---|---|---|
| Human time | 1.077 | 1.008 | 3.036 | 46.7 % | 1.058 |
| Agent time, sum over the agents | 1.082 | 0.998 | 1.592 | 51.5 % | 1.354 |
| Prompts (with the interruptions of the core) | 1.000 | 0.888 | 1.000 | 9.4 % | 0.976 |
| Human signals | 1.000 | 1.000 | 1.384 | 34.4 % | 1.188 |

- **Human time.** The cause is the first signal of a run of signals. The core gives its minimum attention time to a
  signal that ends no signal gap (`metrics.md` › Human time, ADR 0021); the prototype holds it covered by the gap
  that follows it. The signals of the store form runs as many as 24.5 % of them, and their first signals can give up
  to 2.48 times the difference over the range, the other effects going the other way. The days of a few seconds of
  the desktop give the largest ratios. On the days of December outside the band the counts give the same cause, with
  a second candidate that they do not tell apart: a response interval starts in the core at the output of a
  foreground subagent, never in the prototype.
- **Agent time.** The cause is found. Claude Code marks with `isMeta` every `user` record of a `peer` or
  `coordinator` origin and every `task-notification` of a file of a subagent: 51.3 % of the records that carry
  `origin`. By `claude-code-adapter.md` › Records and events as it stands at `fbb2ac0`, records with `isMeta` produce
  no event, so these inputs of a machine origin give no `notification`, and the turn of an agent runs through the
  idle wait up to its next output; `metrics.md` › Agent time ends a turn at the last output before the agent waits
  for a prompt or a notification. The prototype closes a turn at every `user` record that is not of the person. On
  the local days that the measure of the cause reads (one day fewer than the agent time of the table), the median
  of the ratio by day before the change is 1.113, and 50.0 % of the days are outside the band. When the `isMeta`
  records of a machine origin give their notifications, the ratio over the range is 0.900; on the same days the
  median of the ratio by day is 0.998, and 25.0 % of the days are outside the band. The ratio is 0.950 (15.6 % of
  the days outside) when the prototype also leaves out the `assistant` records whose model starts with `<`
  (`<synthetic>`), which the page excludes by design. The rest is by design too: the copies of a fork, which the
  prototype counts in the files of both sessions (1.0 % of the agent time of the prototype); files without a
  counterpart in the core (1.1 %); and the calls with no result, which the core closes at their own output. The
  page and the core change in task T0.38 (a ruling of the master on the delegation of the owner); the stores
  already written keep their figures until a purge (ADR 0015).
- **Prompts.** The `prompt` events of the core over the prompt records of the main files are 0.975: the distinct
  prompt records are 0.979 of them, and the core holds 0.996 of the distinct ones. Of the prompt records, 2.1 % are
  copies of a fork in the file of a second session, which give one event by design (`claude-code-adapter.md` ›
  Forks; the prototype counts each file), and 0.35 % are an open point of `event-schema.md` › To be confirmed: a
  record of a format without `origin` whose copy sits also in the file of a subagent with `agentId` gives the
  `parent` notification of the subagent, and the prompt of the main agent is lost. The prototype counts an
  interruption as a prompt (2.1 % of its prompts): the table compares the prompts and the interruptions of the core
  together.
- **Human signals.** The core counts the decisions twice. 95.9 % of the calls that give a decision give two, a
  `question` and a `permission`, and two decision requests in the same way: 1.959 decisions by call in the core,
  1.009 in the prototype. The kinds of the decisions: `question` 48.5 %, `permission` 50.3 %, `plan_approval` 1.2 %.
  The record of the answer of an `AskUserQuestion` call carries a `permissionDecision.source` that starts with
  `user`, and two rows of the table of Records and events match it (`claude-code-adapter.md` › To be confirmed;
  ruled for task T0.38). With one decision by call the ratio over the range is 0.984. The blocked time is not
  doubled: the two intervals are the same.
- **Queued messages.** Equal on both sides, on every day.

## Determinism

- The prototype: a second read and a reversed order of the files give the same figures (the four fingerprints of
  `validate.py`); three runs of `validate.py` on the copy, at three commits of the task with the same code of the
  validation, give byte-identical documents.
- The core: the second `ingest --json` gives zero new events and no session held back on each root, and no warning.

## The prompt heuristic against `origin` and against the rule of the adapter

- Against the key `origin`, on the records that carry it, the heuristic run without the key: precision 100.0 %,
  recall 100.0 %; 37.0 % of those records are `human`.
- Against the rule of the adapter (`claude-code-adapter.md` › Records and events), on the `user` records without
  `tool_result` and without `isMeta` of the main files: both say `prompt` for 66.0 %; the heuristic alone for 1.4 %,
  every one a text that starts with the interruption prefix without `origin`, an `interruption` for the adapter; the
  adapter alone for none. With `origin` (86.9 % of those records): `prompt` 65.6 %, `notification` 34.4 % (the
  machine origins), no disagreement. Without `origin` (13.1 %): `prompt` 68.1 %, `interruption` 10.6 %, no event
  21.2 %; the heuristic says prompt for 78.8 %. No record is of a headless invocation.

## The sensitivity to the idle gap

The human time of the range at each idle gap, as a ratio to its value at 10 minutes. The prototype: 0.534 at 5
minutes, 1.413 at 15, 2.298 at 30. The core (`human_time_at_idle_gaps` of `report day`, the sums of the days): 0.551
at 5 minutes, 1.381 at 15; the core gives no gap of 30 minutes. The core over the prototype: 1.093 at 5 minutes,
1.058 at 10, 1.034 at 15.

## What ran

- The core: the files of `fbb2ac0` (the later commits of the branch of the task change `backlog/` and `prototype/`
  alone), the ledger `0.1.2.dev0`, `tzdata` `2026.6`, Python 3.13.5, with a temporary home, a temporary store, and
  `AI_EFFORT_LEDGER_DEVELOPMENT=1`. The store: one segment, no broken line.
- The prototype: `survey.py`, `validate.py`, and `measure.py`, the files of `prototype/` as task T0.35 lands them,
  unchanged since the runs; Python 3.13.5.

## Conclusions

- The human time of the core is above that of the prototype (1.058 over the range) by the minimum attention time
  that the core gives to the first signal of a run, as `metrics.md` › Human time defines it.
- The agent time of the core over the prototype (1.354) comes from a defect of the page, which the core follows: the
  `isMeta` records of a machine origin give no notification. With the change of task T0.38 the ratio is 0.900, 0.950
  with the differences by design apart, and the median day 0.998.
- The prompts agree but for the copies of a fork, counted once by design, and one open point of `event-schema.md`
  (0.35 % of the prompt records).
- The human signals exceed those of the prototype by the decision counted twice; with one decision by call the ratio
  is 0.984.
- The prototype and the core are deterministic on the copy.
- The prompt heuristic of the prototype is reliable on every record where it can be checked; it differs from the
  adapter on the interruptions without `origin` alone, which the adapter tells apart by their prefix.
- The human time of the two bends the same way with the idle gap, and the difference narrows at a longer gap.

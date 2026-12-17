"""Throw-away validation of the prototype measurements on a fixed snapshot of real transcripts.

Checks determinism, the prompt heuristic of old formats against the key `origin` and against the rule of the adapter,
turn detection against Claude Code turn_duration, the sensitivity to open parameters and to the idle gap, token
deduplication, the coverage of human time inside the daily presence span, and the quantities by local day that the
ledger gives for the same copy (human time, agent time, human signals). Writes absolute values to prototype/out/ only.

Usage: python -I prototype/validate.py --snapshot DIR   (DIR holds cc/ and desktop/<n>/ copies of the transcript roots)
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as m  # noqa: E402
import survey as s  # noqa: E402

GAP = m.REFERENCE_GAP_MIN * 60
GAPS_MIN = m.GAPS_MIN
MACHINE_ORIGINS = ("task-notification", "coordinator", "peer")
NO_EVENT_TAGS = ("<local-command-stdout", "<local-command-caveat", "<system-reminder")
INTERACTIVE = ("cli", "local-agent")
HEADLESS = ("sdk-cli", "sdk-ts", "sdk-py")
ADAPTER_EVENTS = ("prompt", "scripted", "notification", "interruption", "none")
SIGNAL_KINDS = ("prompts", "decisions", "queued_messages")


def roots_of(snapshot: Path) -> list[Path]:
    return [snapshot / "cc"] + sorted((snapshot / "desktop").glob("*"))


def raw_records(path: str):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def fingerprint(M: dict) -> tuple:
    return (round(M["agent_time"], 3), round(m.total(M["human"]), 3), round(m.total(M["blocked_union"]), 3),
            tuple(round(v, 3) for v in M["classes"].values()))


def pct(x: float) -> str:
    return f"{x * 100:.1f} %"


def local_day(t: float) -> str:
    return dt.datetime.fromtimestamp(t).date().isoformat()


def invocation_of(entrypoint: object) -> str:
    """The invocation of an event from the `entrypoint` of its record (claude-code-adapter.md › Session fields)."""
    if entrypoint in INTERACTIVE:
        return "interactive"
    if entrypoint in HEADLESS:
        return "headless"
    return "unknown"


def has_tool_result(record: dict) -> bool:
    content = (record.get("message") or {}).get("content")
    return isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)


def adapter_input(record: dict, invocation: str) -> str:
    """The input event that the rule of the adapter gives to a `user` record of the main file
    (claude-code-adapter.md › Records and events): `prompt`; `scripted`, a prompt in an event of headless
    invocation; `notification`; `interruption`; or `none`. The rows apply in the order of the page: a machine
    origin, with or without tool results; the tags of a record without `origin`; the interruption; the prompt."""
    if record.get("isMeta"):
        return "none"
    origin = record.get("origin")
    has_origin = isinstance(origin, dict)
    kind = origin.get("kind") if has_origin else None
    if kind in MACHINE_ORIGINS:
        return "notification"
    if has_tool_result(record):
        return "none"
    text = m.text_of((record.get("message") or {}).get("content")).lstrip()
    if not has_origin:
        if text.startswith("<task-notification"):
            return "notification"
        if text.startswith(NO_EVENT_TAGS):
            return "none"
    if text.startswith(s.INTERRUPTION_PREFIX):
        return "interruption"
    if has_origin and kind != "human":
        return "none"  # an origin kind the specification does not name: a warning and no event
    return "prompt" if invocation != "headless" else "scripted"


def prompt_agreement(files) -> collections.Counter:
    """Count, over the `user` records without `tool_result` and without `isMeta` of the main files, the cell of
    each record: whether `origin` is on it, the event of the adapter, the heuristic of the prototype (`is_human_prompt`,
    a prompt or not), the class of its text, and its `isSidechain`. The invocation is that of the `entrypoint` of
    the record or of the last earlier record of its file that shows one, as the adapter reads it."""
    cells: collections.Counter = collections.Counter()
    for f in files:
        if f.is_subagent:
            continue
        invocation = "unknown"
        for o in raw_records(str(f.path)):
            if o.get("entrypoint"):
                invocation = invocation_of(o["entrypoint"])
            if o.get("type") != "user" or o.get("isMeta") or has_tool_result(o):
                continue
            cells[(isinstance(o.get("origin"), dict), adapter_input(o, invocation), bool(m.is_human_prompt(o)),
                   s.class_of_text(m.text_of((o.get("message") or {}).get("content"))),
                   bool(o.get("isSidechain")))] += 1
    return cells


def agreement_summary(cells: collections.Counter) -> dict[bool, dict[str, int]]:
    """By presence of `origin` on the record: the records, the event of the adapter by kind, the prompts of the
    heuristic, and the records where both say `prompt`, where the heuristic alone says prompt, and where the
    adapter alone gives a `prompt`."""
    out: dict[bool, dict[str, int]] = {}
    for with_origin in (True, False):
        row = dict(records=0, heuristic=0, both=0, heuristic_only=0, adapter_only=0,
                   **dict.fromkeys(ADAPTER_EVENTS, 0))
        for (origin, event, heuristic, _, _), n in cells.items():
            if origin != with_origin:
                continue
            row["records"] += n
            row[event] += n
            row["heuristic"] += n * heuristic
            row["both"] += n * (heuristic and event == "prompt")
            row["heuristic_only"] += n * (heuristic and event != "prompt")
            row["adapter_only"] += n * (not heuristic and event == "prompt")
        out[with_origin] = row
    return out


def quantities_by_day(files, M: dict) -> dict[str, dict[str, float]]:
    """By local day: the human time, the agent time (the sum over the agents, as metrics.md defines it, and the
    union of the same intervals), and the human signals of the prototype by kind: prompts, decisions of the person,
    queued messages (seconds and counts)."""
    human = m.by_local_day(M["human"])
    agent_sum: collections.Counter = collections.Counter()
    for f in files:
        agent_sum.update(m.by_local_day(M["working"][id(f)]))
    agent_union = m.by_local_day(M["working_union"])
    kinds: dict[str, collections.Counter] = {kind: collections.Counter() for kind in SIGNAL_KINDS}
    for f in files:
        if not f.interactive:
            continue
        for t in f.human_prompts:
            kinds["prompts"][local_day(t)] += 1
        for _, t in f.decisions:
            kinds["decisions"][local_day(t)] += 1
        for t in f.enqueues:
            kinds["queued_messages"][local_day(t)] += 1
    days = set(human) | set(agent_union)
    for kind in SIGNAL_KINDS:
        days |= set(kinds[kind])
    return {
        d: dict(human_time=human.get(d, 0), agent_time=agent_sum.get(d, 0), agent_time_union=agent_union.get(d, 0),
                prompts=kinds["prompts"][d], decisions=kinds["decisions"][d],
                queued_messages=kinds["queued_messages"][d],
                signals=sum(kinds[kind][d] for kind in SIGNAL_KINDS))
        for d in sorted(days)
    }


def human_time_at_gaps(files, gaps_min=GAPS_MIN) -> dict[int, dict[str, float]]:
    """The human time of the prototype at each idle gap in minutes, by local day, in seconds."""
    return {g: m.by_local_day(m.human_time(files, g * 60)) for g in gaps_min}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    a = ap.parse_args()
    begun = dt.datetime.now()
    roots = roots_of(a.snapshot)
    files = m.read_roots(roots)
    L = [f"# Validation — {dt.date.today().isoformat()}\n", f"Snapshot: {len(files)} files.\n"]
    w = L.append

    # 1. determinism: same result on a second read and on reversed file order
    base = fingerprint(m.metrics(files, GAP))
    again = fingerprint(m.metrics(m.read_roots(roots), GAP))
    reverse = fingerprint(m.metrics(list(reversed(files)), GAP))
    w("## Determinism\n")
    w(f"- Second read identical: {base == again}; reversed file order identical: {base == reverse}\n")

    # 2. old-format prompt heuristic against the explicit origin field
    tp = fp = fn = tn = 0
    for f in files:
        if f.is_subagent:
            continue
        for o in raw_records(str(f.path)):
            if o.get("type") != "user" or "origin" not in o:
                continue
            content = (o.get("message") or {}).get("content")
            if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                continue
            truth = (o.get("origin") or {}).get("kind") == "human" and not o.get("isMeta") and not o.get("isSidechain")
            guess = m.is_human_prompt({k: v for k, v in o.items() if k != "origin"})
            tp += truth and guess
            fp += guess and not truth
            fn += truth and not guess
            tn += not truth and not guess
    w("## Prompt heuristic for formats without `origin`\n")
    w(f"- Records with `origin`: {tp + fp + fn + tn}; heuristic precision {pct(tp / max(tp + fp, 1))}, "
      f"recall {pct(tp / max(tp + fn, 1))} (true positives {tp}, false positives {fp}, false negatives {fn})\n")

    # 2b. the same heuristic against the rule of the adapter, by counts
    cells = prompt_agreement(files)
    w("## Prompt heuristic against the rule of the adapter\n")
    w("Over the `user` records without `tool_result` and without `isMeta` of the main files. The rule of the adapter "
      "(`claude-code-adapter.md` › Records and events) gives `prompt`, `scripted` (a prompt in an event of headless "
      "invocation), `notification`, `interruption`, or no input event (`none`); the heuristic is `is_human_prompt`.\n")
    w("| `origin` on the record | Records | Adapter `prompt` | `scripted` | `notification` | `interruption` | `none` | "
      "Heuristic prompt | Both `prompt` | Heuristic only | Adapter only |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    summary = agreement_summary(cells)
    for with_origin, title in ((True, "present"), (False, "absent"), (None, "all records")):
        rows = list(summary.values()) if with_origin is None else [summary[with_origin]]
        sums = {key: sum(row[key] for row in rows) for key in rows[0]}
        w(f"| {title} | {sums['records']} | {sums['prompt']} | {sums['scripted']} | {sums['notification']} | "
          f"{sums['interruption']} | {sums['none']} | {sums['heuristic']} | {sums['both']} | "
          f"{sums['heuristic_only']} | {sums['adapter_only']} |")
    w("\nDisagreements by cell (`origin` on the record; the event of the adapter; the heuristic says prompt or not; "
      "the class of the text; `isSidechain`):\n")
    for (origin, event, heuristic, text_class, sidechain), n in sorted(cells.items(), key=lambda item: -item[1]):
        if (heuristic and event == "prompt") or (not heuristic and event != "prompt"):
            continue
        w(f"- {'origin' if origin else 'no origin'}, adapter `{event}`, heuristic {'prompt' if heuristic else 'no'}, "
          f"text {text_class}, isSidechain {sidechain}: {n}")
    w("")

    # 3. turn detection against turn_duration, on windows without blocked time
    ratios, with_blocked = [], 0
    for f in files:
        if f.is_subagent:
            continue
        for o in raw_records(str(f.path)):
            if o.get("type") != "system" or o.get("subtype") != "turn_duration" or not o.get("timestamp"):
                continue
            end = m.parse_ts(o["timestamp"]).timestamp()
            start = end - (o.get("durationMs") or 0) / 1000
            if end - start < 30:
                continue
            window = [(start, end)]
            if m.total(m.intersect(window, f.decisions)) > 0:
                with_blocked += 1
                continue
            covered = m.total(m.intersect(window, f.turns))
            ratios.append(covered / (end - start))
    w("## Turns against `turn_duration` (windows of at least 30 s without blocked time)\n")
    if ratios:
        q = statistics.quantiles(ratios, n=10)
        w(f"- Windows: {len(ratios)} (excluded with blocked time: {with_blocked}); share of the window covered by "
          f"prototype turns: median {pct(statistics.median(ratios))}, p10 {pct(q[0])}, p90 {pct(q[-1])}; "
          f"windows covered at least 95 %: {pct(sum(r >= 0.95 for r in ratios) / len(ratios))}\n")

    # 4. sensitivity to open parameters
    w("## Sensitivity\n")
    ref_h = m.total(m.human_time(files, GAP))
    keep = m.MIN_ATTENTION_S
    for s in (30, 60, 120):
        m.MIN_ATTENTION_S = s
        w(f"- Minimum attention {s} s: human time {pct(m.total(m.human_time(files, GAP)) / ref_h)} of the 60 s value")
    m.MIN_ATTENTION_S = keep
    ref_a = m.metrics(files, GAP)["agent_time"]
    keep = m.STALE_OPEN_S
    for h in (2, 4, 8):
        m.STALE_OPEN_S = h * 3600
        alt = m.metrics(m.read_roots(roots), GAP)["agent_time"]
        w(f"- Stale limit {h} h: agent time {pct(alt / ref_a)} of the 4 h value")
    m.STALE_OPEN_S = keep
    w("")

    # 4b. sensitivity to the idle gap: the human time at each gap, in total and by local day
    at_gap = human_time_at_gaps(files)
    w("### Human time at the idle gaps\n")
    w("| Idle gap (min) | Total (s) | Ratio to 10 min |")
    w("|---|---|---|")
    ref_gap = m.REFERENCE_GAP_MIN
    for g in GAPS_MIN:
        total_g = sum(at_gap[g].values())
        w(f"| {g} | {total_g:.0f} | {total_g / max(sum(at_gap[ref_gap].values()), 1):.3f} |")
    w("\nBy local day (seconds):\n")
    w("| Day | " + " | ".join(f"{g} min" for g in GAPS_MIN) + " |")
    w("|---|" + "---|" * len(GAPS_MIN))
    for d in sorted(set().union(*(set(at_gap[g]) for g in GAPS_MIN))):
        w(f"| {d} | " + " | ".join(f"{at_gap[g].get(d, 0):.0f}" for g in GAPS_MIN) + " |")
    w("")

    # 5. token deduplication: naive per-line sums against one count per response
    naive = collections.Counter()
    dedup = collections.Counter()
    for f in files:
        for o in raw_records(str(f.path)):
            if o.get("type") == "assistant":
                u = (o.get("message") or {}).get("usage") or {}
                naive["output"] += u.get("output_tokens", 0) or 0
                naive["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
        for rec in f.tokens.values():
            dedup.update(rec["counts"])
    w("## Token deduplication\n")
    for k in ("output", "cache_read"):
        w(f"- {k}: naive per-line sum is {pct(naive[k] / max(dedup[k], 1))} of the deduplicated count")
    w("")

    # 6. coverage of the daily presence span (first to last human signal of the day, all sessions)
    M = m.metrics(files, GAP)
    signals = collections.defaultdict(list)
    for f in files:
        for t in m.signals(f):
            signals[dt.datetime.fromtimestamp(t).date().isoformat()].append(t)
    human_by_day = m.by_local_day(M["human"])
    agent_by_day = m.by_local_day(M["working_union"])
    cov, spans = [], []
    for d, ts in signals.items():
        span = max(ts) - min(ts)
        if span >= 600:
            cov.append(human_by_day.get(d, 0) / span)
            spans.append(span)
    agent_only_days = [d for d in agent_by_day if d not in signals]
    weekend_agent = sum(v for d, v in agent_by_day.items() if dt.date.fromisoformat(d).weekday() >= 5)
    w("## Presence span and coverage\n")
    if cov:
        w(f"- Days with a presence span of at least 10 minutes: {len(cov)}; human time covers a median "
          f"{pct(statistics.median(cov))} of the span (p10 {pct(statistics.quantiles(cov, n=10)[0])}, "
          f"p90 {pct(statistics.quantiles(cov, n=10)[-1])})")
        w(f"- Median presence span: {statistics.median(spans) / 3600:.1f} h; median human time per active day: "
          f"{statistics.median(human_by_day[d] for d in signals) / 3600:.1f} h")
    w(f"- Days with agent time and no human signal: {len(agent_only_days)}; agent time on weekends: "
      f"{pct(weekend_agent / max(sum(agent_by_day.values()), 1))} of the total\n")

    # 7. the quantities by local day, for the comparison with the ledger on the same copy
    by_day = quantities_by_day(files, M)
    w("## Quantities by local day\n")
    w("Seconds and counts by local day of the machine: the human time, the agent time (the sum over the agents "
      "and the union of the same intervals), and the human signals by kind.\n")
    w("| Day | Human time (s) | Agent time, sum (s) | Agent time, union (s) | Prompts | Decisions | Queued messages "
      "| Human signals |")
    w("|---|---|---|---|---|---|---|---|")
    for d, row in by_day.items():
        w(f"| {d} | {row['human_time']:.0f} | {row['agent_time']:.0f} | {row['agent_time_union']:.0f} | "
          f"{row['prompts']} | {row['decisions']} | {row['queued_messages']} | {row['signals']} |")
    w("| **Sum of the days** | " + " | ".join(
        f"{sum(row[key] for row in by_day.values()):.0f}" if key.endswith("time") or key.endswith("union")
        else f"{sum(row[key] for row in by_day.values())}"
        for key in ("human_time", "agent_time", "agent_time_union", "prompts", "decisions", "queued_messages",
                    "signals")) + " |")
    w("")

    a.out.mkdir(parents=True, exist_ok=True)
    out = a.out / f"validation-{dt.date.today().isoformat()}.md"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"Wrote {out} in {(dt.datetime.now() - begun).total_seconds():.0f} s")


if __name__ == "__main__":
    main()

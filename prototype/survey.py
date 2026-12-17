"""Throw-away survey of the structure of the native logs of Claude Code.

Answers the open points of docs/spec/claude-code-adapter.md (interruptions, subagent links
without `agentId`, nested subagents, the input keys of `MultiEdit` and `NotebookEdit`) with
counts over a copy of the native logs. Writes counts, key paths, and JSON value types to
prototype/out/ only, and never a value of a free-text field: of the values of the records,
only `version`, `type`, `toolDenialKind`, the names of the delegation tools, and the value
names of `promptSource` and `turnOrigin` are written, and the identifiers of the sessions and
subagents of the file names. A key made of letters, digits, and `_`, starting with a letter
or `_`, is written as it is; every other key is written as `<key>`, because such a key is
data, such as a file path. A value of an enumerated field (`origin.kind`, `promptSource`,
`turnOrigin`, `entrypoint`, `attachment.type`) is written as it is when it is a name, also with
hyphens (`task-notification`, `local-agent`); any other value is `<value>`. The text of a `user`
record is read for one test alone (the class
of the text: plain, a tag, the interruption prefix) and is never written.

A record is counted by its top-level key `type` after a JSON parse of its line, never by the
first `"type":"…"` of the line: a record of the newer versions writes `message` before
`type`, and the first match is a nested one.

Usage: python -I prototype/survey.py --snapshot DIR [--events STORE]
  (DIR holds cc/ and desktop/<n>/ copies. STORE is the folder of a store of the ledger, after
  an ingestion of the same copy: the events under its `segments/` join to the records by the
  native identifier, inside a session, and give the share of the records that give events
  that hold each field the adapter reads.)
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import itertools
import json
import re
from pathlib import Path

INTERRUPTION_PREFIX = "[Request interrupted by user"
KNOWN_TAGS = ("<task-notification", "<local-command-stdout", "<local-command-caveat",
              "<system-reminder")
TAG_HEAD = re.compile(r"^\s*<([A-Za-z_-]+)")
DELEGATE_TOOLS = ("Agent", "Task")
INPUT_KEY_TOOLS = ("MultiEdit", "NotebookEdit")
DECISION_TOOLS = {"AskUserQuestion": "question", "ExitPlanMode": "plan_approval"}
ADAPTER_FIELDS = ("sessionId", "version", "cwd", "gitBranch", "entrypoint", "agentId")
EVENT_TYPES = ("assistant", "user", "queue-operation")
ADVISOR_MARK = ":advisor:"
NAMED_TYPES = frozenset({
    "assistant", "user", "queue-operation", "system", "attachment", "api-request",
    "api-request-shape", "api-request-blob", "permission-mode", "mode", "atis-latch",
    "file-history-snapshot", "file-history-delta", "tools-used", "cost-state", "agent-name",
    "session-owner", "bridge-session", "pr-link", "ai-title", "custom-title", "last-prompt",
})
"""The record types that `docs/spec/claude-code-adapter.md` names: the table of Records and
events and the list of the types that produce no event."""
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(-[A-Za-z_][A-Za-z0-9_]*)*$")
"""The shape of a value name of an enumerated field (`origin.kind`, `promptSource`, `turnOrigin`,
`entrypoint`, `attachment.type`): segments of an identifier joined by hyphens, such as
`task-notification` or `local-agent`."""
MODEL_RE = re.compile(r"^[A-Za-z0-9._-]+$")
PARENT_HINT = re.compile(r"parent|sidechain", re.IGNORECASE)
ABSENT = object()
Counter = collections.Counter


def safe_key(key: str) -> str:
    """The written form of one key of a record: itself when an identifier, else `<key>`."""
    return key if KEY_RE.fullmatch(key) else "<key>"


def value_name(value: object) -> str:
    """The written form of one value of a record: the value when it is a name (an identifier, or
    segments of an identifier joined by hyphens, at most 40 characters), `<value>` for another
    text, the JSON type for the rest."""
    if isinstance(value, str):
        return value if len(value) <= 40 and NAME_RE.fullmatch(value) else "<value>"
    return json_type(value)


def json_type(value: object) -> str:
    """The JSON type of one value, as the survey writes it."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    return "other"


def walk(value: object, path: str, sink: Counter) -> None:
    """Count the JSON type of every value of a record, at the path of keys that leads to it."""
    if path:
        sink[(path, json_type(value))] += 1
    if isinstance(value, dict):
        for key, item in value.items():
            step = safe_key(str(key))
            walk(item, f"{path}.{step}" if path else step, sink)
    elif isinstance(value, list):
        for item in value:
            walk(item, f"{path}[]", sink)


def collect_values(value: object, key: str, sink: Counter) -> None:
    """Count the values of every occurrence of one key name; a non-string counts as its type."""
    if isinstance(value, dict):
        for name, item in value.items():
            if name == key:
                sink[item if isinstance(item, str) else json_type(item)] += 1
            collect_values(item, key, sink)
    elif isinstance(value, list):
        for item in value:
            collect_values(item, key, sink)


def text_of(content: object) -> str:
    """The text of the content of a message: the content itself, or its `text` blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        blocks = [b for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "".join(str(b.get("text", "")) for b in blocks)
    return ""


def class_of_text(text: str) -> str:
    """The class of the text of a `user` record: plain, a known tag, another tag by its name,
    the interruption prefix, or no text."""
    stripped = text.lstrip()
    if not stripped:
        return "no text"
    if stripped.startswith(INTERRUPTION_PREFIX):
        return "interruption prefix"
    if stripped.startswith(KNOWN_TAGS):
        return "known tag"
    found = TAG_HEAD.match(text)
    return f"tag: {found.group(1)}" if found else "plain"


def mark_of(holder: object, key: str) -> str:
    """The written form of one mark of a record: `(absent)` when the holder is no object or
    lacks the key, else the value name."""
    if not isinstance(holder, dict) or key not in holder:
        return "(absent)"
    return value_name(holder[key])


def display_of(path: Path, rel: tuple[str, ...]) -> str:
    """The name of one file of the snapshot, without the name of its launch folder."""
    if "subagents" in rel:
        i = rel.index("subagents")
        return f"{rel[i - 1]}/subagents/{path.stem}"
    return path.stem


def session_of(path: Path, rel: tuple[str, ...]) -> str:
    """The session that a file belongs to: the name of the session of its launch folder, also
    for the file of a subagent."""
    return rel[rel.index("subagents") - 1] if "subagents" in rel else path.stem


def epoch_of(stamp: object) -> float | None:
    """The instant of a `timestamp` in seconds, or None when the record gives no instant."""
    if not isinstance(stamp, str) or not stamp:
        return None
    try:
        return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def native_ids_of(record: dict, kind: str, tool_names: dict) -> list[str]:
    """The native identifiers of the events that one record gives, as the adapter writes them
    (claude-code-adapter.md › Records and events); a `queue-operation` and a record without
    identifiers give none."""
    ids: list[str] = []
    message = record.get("message")
    if kind not in EVENT_TYPES or not isinstance(message, dict):
        return ids
    content = message.get("content")
    blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
    if kind == "assistant":
        message_id = message.get("id")
        if isinstance(message_id, str) and message_id:
            ids.append(message_id)
        for block in blocks:
            if block.get("type") == "tool_use":
                call_id = block.get("id")
                if isinstance(call_id, str) and call_id:
                    ids.append(f"tool_call:{call_id}")
                    decision = DECISION_TOOLS.get(str(block.get("name")))
                    if decision:
                        ids.append(f"decision_request:{decision}:{call_id}")
    elif kind == "user":
        uuid = record.get("uuid")
        if isinstance(uuid, str) and uuid:
            ids.append(uuid)
        permission = record.get("permissionDecision")
        source = permission.get("source") if isinstance(permission, dict) else None
        results = [b for b in blocks if b.get("type") == "tool_result"]
        by_user = isinstance(source, str) and source.startswith("user") and len(results) == 1
        for block in results:
            call_id = block.get("tool_use_id")
            if not (isinstance(call_id, str) and call_id):
                continue
            ids.append(f"tool_result:{call_id}")
            decision = DECISION_TOOLS.get(tool_names.get(call_id))
            if decision:
                ids.append(f"decision:{decision}:{call_id}")
            if by_user:
                ids.append(f"decision_request:permission:{call_id}")
                ids.append(f"decision:permission:{call_id}")
    return ids


def note_marks(record: dict, blocks: list, content: object, result: dict) -> None:
    """Count, for a `user` record without `tool_result` and without `isMeta`, the pair of the
    values of `promptSource` and `turnOrigin` beside `origin.kind`, with the class of its
    text."""
    if record.get("isMeta") or any(b.get("type") == "tool_result" for b in blocks):
        return
    key = (mark_of(record.get("origin"), "kind"), mark_of(record, "promptSource"),
           mark_of(record, "turnOrigin"), class_of_text(text_of(content)))
    result["marks"][key] += 1


def note_attachment(record: dict, result: dict) -> None:
    """Count an `attachment` record by the type of its attachment, and the key paths under the
    attachment by that type, with the JSON type of their values."""
    held = record.get("attachment")
    kind = value_name(held.get("type")) if isinstance(held, dict) else "(no object)"
    result["attachment_types"][kind] += 1
    if isinstance(held, dict):
        sink: Counter = Counter()
        walk(held, "", sink)
        for (path, value_type), n in sink.items():
            result["attachment_paths"][(kind, path, value_type)] += n


def note_identifiers(record: dict, kind: str, number: int, session: str | None, tool_names: dict,
                     result: dict, index: int) -> None:
    """Keep the presence of the fields the adapter reads on each record that gives events, by
    the native identifiers of its events inside its session; a record without `sessionId`
    joins by the identifier alone, as the event has no session."""
    if record.get("isMeta") or kind not in EVENT_TYPES:
        return
    mask = 0
    for bit, field in enumerate(ADAPTER_FIELDS):
        value = record.get(field)
        if isinstance(value, str) and value:
            mask |= 1 << bit
    result["record_masks"][(index, number)] = mask
    record_session = record.get("sessionId")
    key_session = record_session if isinstance(record_session, str) and record_session else session
    for native_id in native_ids_of(record, kind, tool_names):
        result["ids"][(key_session, native_id)] = (index, number)


def note_fork_ids(record: dict, kind: str, result: dict) -> None:
    """Keep the native identifiers of a record (`uuid`, `message.id`, the `id` of a `tool_use`
    block) with the instant of the record, for the pairs of sessions that share identifiers."""
    stamp = epoch_of(record.get("timestamp"))
    identifiers = []
    uuid = record.get("uuid")
    if isinstance(uuid, str) and uuid:
        identifiers.append(uuid)
    message = record.get("message")
    if kind == "assistant" and isinstance(message, dict):
        message_id = message.get("id")
        if isinstance(message_id, str) and message_id:
            identifiers.append(message_id)
        content = message.get("content")
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                call_id = block.get("id")
                if isinstance(call_id, str) and call_id:
                    identifiers.append(call_id)
    for identifier in identifiers:
        result["fork_ids"].setdefault(identifier, stamp)


def survey_file(path: Path, root: Path, label: str, index: int = 0) -> dict:
    """Collect the counts of the survey for one file of native logs."""
    rel = path.relative_to(root).parts
    is_subagent = "subagents" in rel
    own_ids = {path.stem, path.stem.removeprefix("agent-")}
    result = dict(
        label=label, display=display_of(path, rel), is_subagent=is_subagent, index=index,
        session=session_of(path, rel), records=0, invalid=0, version_type=Counter(),
        paths=Counter(), user_total=0, user_text=0, user_interrupted=0, denials=Counter(),
        tool_names={}, delegate=Counter(), unpaired=0, input_keys=Counter(),
        input_other=Counter(), other_agent=0, other_ids=set(), marks=Counter(),
        origin_kinds=Counter(), models=Counter(), entrypoints=Counter(),
        attachment_types=Counter(), attachment_paths=Counter(), ids={}, record_masks={},
        fork_ids={},
    )
    with open(path, encoding="utf-8", errors="replace") as fh:
        for number, line in enumerate(fh):
            try:
                record = json.loads(line)
            except ValueError:
                result["invalid"] += 1
                continue
            if not isinstance(record, dict):
                result["invalid"] += 1
                continue
            result["records"] += 1
            kind = str(record.get("type"))
            raw_version = record.get("version")
            version = str(raw_version) if raw_version is not None else "(no version)"
            result["version_type"][(version, kind)] += 1
            walk(record, kind, result["paths"])
            collect_values(record, "toolDenialKind", result["denials"])
            message = record.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            blocks = (
                [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
            )
            origin = record.get("origin")
            if isinstance(origin, dict):
                result["origin_kinds"][mark_of(origin, "kind")] += 1
            entrypoint = record.get("entrypoint")
            if entrypoint is not None:
                result["entrypoints"][value_name(entrypoint)] += 1
            if kind == "assistant" and isinstance(message, dict):
                model = message.get("model")
                if isinstance(model, str) and model:
                    result["models"]["(starts with <)" if model.startswith("<") else
                                 (model if MODEL_RE.fullmatch(model) else "<value>")] += 1
            if kind == "attachment":
                note_attachment(record, result)
            note_fork_ids(record, kind, result)
            note_identifiers(record, kind, number, result["session"], result["tool_names"], result,
                             index)
            if kind == "user":
                text = text_of(content)
                result["user_total"] += 1
                result["user_text"] += bool(text.strip())
                result["user_interrupted"] += text.lstrip().startswith(INTERRUPTION_PREFIX)
                note_marks(record, blocks, content, result)
            for block in blocks:
                if block.get("type") == "tool_use":
                    name = str(block.get("name"))
                    result["tool_names"][block.get("id")] = name
                    if name in INPUT_KEY_TOOLS:
                        inp = block.get("input", ABSENT)
                        if isinstance(inp, dict):
                            for key in inp:
                                result["input_keys"][f"{name}:{safe_key(str(key))}"] += 1
                        else:
                            shape = "absent" if inp is ABSENT else json_type(inp)
                            result["input_other"][f"{name}:{shape}"] += 1
                elif block.get("type") == "tool_result":
                    name = result["tool_names"].get(block.get("tool_use_id"))
                    if name is None:
                        result["unpaired"] += 1
                    elif name in DELEGATE_TOOLS:
                        tur = record.get("toolUseResult", ABSENT)
                        shape = "absent" if tur is ABSENT else json_type(tur)
                        holds = isinstance(tur, dict) and "agentId" in tur
                        key = (name, shape, holds if shape == "object" else None)
                        result["delegate"][key] += 1
            if is_subagent:
                agent_id = record.get("agentId")
                if isinstance(agent_id, str) and agent_id not in own_ids:
                    result["other_agent"] += 1
                    result["other_ids"].add(agent_id)
    parent = {(p, t): n for (p, t), n in result["paths"].items()
              if any(PARENT_HINT.search(c) for c in p.split("."))}
    result["parent_paths"] = Counter(parent)
    return result


def roots_of(snapshot: Path) -> list[tuple[str, Path]]:
    """The roots of a snapshot with labels: `cc/` and each `desktop/<n>/` folder that exists."""
    roots = [("cc", snapshot / "cc")]
    roots += [(f"desktop/{p.name}", p) for p in sorted((snapshot / "desktop").glob("*"))]
    return [(label, p) for label, p in roots if p.is_dir()]


def types_by_version(results: list[dict]) -> dict[str, Counter]:
    """The record types of each version, counted by the top-level key `type` after a JSON
    parse."""
    table: dict[str, Counter] = collections.defaultdict(Counter)
    for r in results:
        for (version, kind), n in r["version_type"].items():
            table[version][kind] += n
    return dict(table)


def unnamed_types(results: list[dict]) -> dict[str, Counter]:
    """The key paths and the JSON type of their values, for each record type that the
    specification does not name."""
    kinds = {key[0].split(".")[0] for r in results for key in r["paths"]}
    out: dict[str, Counter] = {}
    for kind in sorted(kinds - NAMED_TYPES):
        out[kind] = Counter()
        for r in results:
            for key, n in r["paths"].items():
                if key[0].split(".")[0] == kind and "." in key[0]:
                    out[kind][(key[0].split(".", 1)[1], key[1])] += n
    return out


def join_events(results: list[dict], events: list[dict]) -> dict:
    """Join the events of a store to the records that gave them, by the native identifier
    inside a session, and give the share of those records that hold each field the adapter
    reads. An event without a native identifier is not joined; two records that claim one key
    join nothing."""
    ids: dict[tuple, tuple | None] = {}
    masks: dict[tuple, int] = {}
    for r in results:
        masks.update(r["record_masks"])
        for key, ref in r["ids"].items():
            ids[key] = None if (key in ids and ids[key] != ref) else ref
    counts: Counter = Counter()
    joined: dict[tuple, bool] = {}
    forked: Counter = Counter()
    forked_sessions: set = set()
    for event in events:
        if not isinstance(event, dict):
            continue
        counts["read"] += 1
        fork = event.get("forked_from")
        if isinstance(fork, dict):
            forked[str(event.get("kind"))] += 1
            forked_sessions.add(fork.get("session_id"))
        native_id = event.get("native_id")
        if not (isinstance(native_id, str) and native_id):
            counts["without_native_id"] += 1
            counts[f"without_native_id:{event.get('kind')}"] += 1
            continue
        counts["with_native_id"] += 1
        session = event.get("session_id")
        key = (session if isinstance(session, str) and session else None, native_id)
        ref = ids.get(key)
        if ref is None and ADVISOR_MARK in native_id:
            ref = ids.get((key[0], native_id.split(ADVISOR_MARK)[0]))
        if ref is None:
            counts["not_joined"] += 1
            continue
        counts["joined"] += 1
        joined[ref] = True
    shares = {field: sum(1 for ref in joined if masks[ref] & (1 << bit)) / max(len(joined), 1)
              for bit, field in enumerate(ADAPTER_FIELDS)}
    return dict(counts=counts, records=len(joined), shares=shares, forked=forked,
                forked_sessions=len(forked_sessions))


def fork_pairs(results: list[dict]) -> dict:
    """The pairs of sessions that share native identifiers, by the count of shared identifiers
    and, for each session of the pair, the count of its own records inside the time range of
    the shared ones (GLOSSARY.md › Original). A session is named by the rank of its identifier
    in the order of the identifiers."""
    sessions: dict[str, dict[str, float | None]] = {}
    for r in results:
        sessions.setdefault(r["session"], {}).update(r["fork_ids"])
    holders: dict[str, set[str]] = collections.defaultdict(set)
    for session, identifiers in sessions.items():
        for identifier in identifiers:
            holders[identifier].add(session)
    shared: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for identifier, holding in holders.items():
        for a, b in itertools.combinations(sorted(holding), 2):
            shared[(a, b)].append(identifier)
    order = {session: number for number, session in enumerate(sorted(sessions), 1)}
    rows = []
    for (a, b), identifiers in sorted(shared.items(), key=lambda item: (-len(item[1]), item[0])):
        stamps = [sessions[s][i] for i in identifiers for s in (a, b)
                  if sessions[s][i] is not None]
        lo, hi = (min(stamps), max(stamps)) if stamps else (None, None)

        def inside(session: str) -> int:
            return sum(1 for i, t in sessions[session].items() if i not in identifiers
                       and t is not None and lo is not None and lo <= t <= hi)

        rows.append((order[a], order[b], len(identifiers), inside(a), inside(b)))
    return dict(
        sessions=len(sessions), pairs=len(rows), rows=rows, identifiers=len(holders),
        shared_identifiers=sum(len(v) for v in shared.values()),
        original_found=sum(1 for row in rows if (row[3] > 0) != (row[4] > 0)),
        ambiguous=sum(1 for row in rows if row[3] == 0 and row[4] == 0),
        both=sum(1 for row in rows if row[3] > 0 and row[4] > 0),
    )


def delegate_lines(delegate: Counter) -> list[str]:
    """Per delegation tool: the types of `toolUseResult` and how many objects hold `agentId`."""
    per: dict[str, dict[str, list[int]]] = {
        t: collections.defaultdict(lambda: [0, 0]) for t in DELEGATE_TOOLS
    }
    for (tool, kind, holds), n in delegate.items():
        cell = per[tool][kind]
        cell[0] += n
        cell[1] += n if holds else 0
    out = []
    for tool in DELEGATE_TOOLS:
        body = ", ".join(
            f"{kind}: {n}" + (f" (holds `agentId`: {c})" if kind == "object" else "")
            for kind, (n, c) in sorted(per[tool].items())
        )
        out.append(f"- `{tool}`: {body or 'no results'}")
    return out


def pct(n: float, total: float) -> str:
    """A share as the survey writes it."""
    return f"{100 * n / total:.2f} %" if total else "—"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", type=Path, required=True)
    ap.add_argument("--events", type=Path, default=None,
                    help="the folder of a store of the ledger: the events under segments/ join "
                         "to the records")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    a = ap.parse_args()
    started = dt.datetime.now()
    roots = roots_of(a.snapshot)
    files = [(p, label, root) for label, root in roots
             for p in sorted(glob.glob(str(root / "**" / "*.jsonl"), recursive=True))]
    results = [survey_file(Path(p), root, label, index=index)
               for index, (p, label, root) in enumerate(files)]
    version_type: Counter = sum((r["version_type"] for r in results), Counter())
    paths_by_kind: dict[str, Counter] = collections.defaultdict(Counter)
    for r in results:
        for key, n in r["paths"].items():
            paths_by_kind[key[0].split(".")[0]][key] += n
    delegate: Counter = sum((r["delegate"] for r in results), Counter())
    denials: Counter = sum((r["denials"] for r in results), Counter())
    input_keys: Counter = sum((r["input_keys"] for r in results), Counter())
    input_other: Counter = sum((r["input_other"] for r in results), Counter())
    files_by_root = Counter(r["label"] for r in results)
    origin_kinds: Counter = sum((r["origin_kinds"] for r in results), Counter())
    models: Counter = sum((r["models"] for r in results), Counter())
    entrypoints: Counter = sum((r["entrypoints"] for r in results), Counter())
    attachment_types: Counter = sum((r["attachment_types"] for r in results), Counter())
    attachment_paths: Counter = sum((r["attachment_paths"] for r in results), Counter())
    n_records = sum(r["records"] for r in results)
    n_invalid = sum(r["invalid"] for r in results)
    roots_line = ", ".join(f"{label}: {n} files" for label, n in sorted(files_by_root.items()))
    L = [
        f"# Native log survey — {dt.date.today().isoformat()}\n",
        f"Snapshot roots: {roots_line or 'none'}; {len(results)} files, {n_records} records, "
        f"{n_invalid} lines not valid JSON.\n",
    ]
    w = L.append

    by_version = types_by_version(results)
    kinds_total: Counter = Counter()
    for kinds in by_version.values():
        kinds_total.update(kinds)
    w("## Record types by version\n")
    w("Each type as a share of the records of its version.\n")
    for version in sorted(by_version, key=lambda v: -sum(by_version[v].values())):
        total_v = sum(by_version[version].values())
        cells = ", ".join(f"`{kind}` {n} ({pct(n, total_v)})"
                          for kind, n in by_version[version].most_common())
        w(f"- `{version}` ({total_v} records, {pct(total_v, n_records)} of all): {cells}")
    cells = ", ".join(f"`{kind}` {n} ({pct(n, n_records)})"
                      for kind, n in kinds_total.most_common())
    w(f"- all versions: {cells}")
    w("")

    w("## Key paths and the JSON type of their values\n")
    for kind in sorted(paths_by_kind):
        w(f"- `{kind}`")
        for (p, t), n in sorted(paths_by_kind[kind].items()):
            w(f"  - `{p}`: {t} ({n})")
    w("")

    w("## Record types the specification does not name\n")
    unnamed = unnamed_types(results)
    if not unnamed:
        w("- none")
    for kind, fields in unnamed.items():
        cells = ", ".join(f"`{p}`: {t} ({n})" for (p, t), n in sorted(fields.items()))
        w(f"- `{kind}`: {kinds_total[kind]} records ({pct(kinds_total[kind], n_records)}); "
          f"fields: {cells}")
    w("")

    w("## Values of `promptSource` and `turnOrigin` beside `origin.kind`\n")
    w("For a `user` record without `tool_result` and without `isMeta`; the class of the text is "
      "read for this table alone. `(absent)`: the key is not on the record.\n")
    for subagent, title in ((False, "main files"), (True, "subagent files")):
        table = Counter()
        for r in results:
            if r["is_subagent"] == subagent:
                table.update(r["marks"])
        total_m = sum(table.values())
        w(f"### {title} ({total_m} records)\n")
        w("| `origin.kind` | `promptSource` | `turnOrigin` | Text | Records | Share |")
        w("|---|---|---|---|---|---|")
        for key, n in sorted(table.items(), key=lambda item: -item[1]):
            origin, source, turn, text_class = key
            w(f"| `{origin}` | `{source}` | `{turn}` | {text_class} | {n} | {pct(n, total_m)} |")
        w("")

    w("## Attachments\n")
    cells = ", ".join(f"`{kind}`: {n}" for kind, n in attachment_types.most_common())
    w("- by type: " + (cells or "none"))
    by_type: dict[str, Counter] = collections.defaultdict(Counter)
    for (kind, p, t), n in attachment_paths.items():
        by_type[kind][(p, t)] += n
    for kind in sorted(by_type):
        cells = ", ".join(f"`{p}`: {t} ({n})" for (p, t), n in sorted(by_type[kind].items()))
        w(f"- `{kind}`: {cells}")
    w("")

    w("## Fields the adapter reads\n")
    all_masks: dict[tuple, int] = {}
    for r in results:
        all_masks.update(r["record_masks"])
    reference = {field: sum(1 for m in all_masks.values() if m & (1 << bit))
                 for bit, field in enumerate(ADAPTER_FIELDS)}
    w(f"- Records of the types that give events, before any join: {len(all_masks)}; share that "
      "holds each field: "
      + ", ".join(f"`{field}` {pct(reference[field], len(all_masks))}"
                  for field in ADAPTER_FIELDS))
    if a.events is None:
        w("- MISSING: the share over the records that give events needs the events of a store: "
          "run again with `--events <store>` after an ingestion of the same copy.")
    else:
        events = []
        for p in sorted(glob.glob(str(a.events / "segments" / "**" / "*.jsonl"), recursive=True)):
            with open(p, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    try:
                        events.append(json.loads(line))
                    except ValueError:
                        pass
        joined = join_events(results, events)
        c = joined["counts"]
        kinds = ", ".join(f"{k.split(':', 1)[1]} {v}" for k, v in sorted(c.items())
                          if k.startswith("without_native_id:"))
        w(f"- Events read: {c['read']}; with a native identifier: {c['with_native_id']}; joined "
          f"to a record: {c['joined']}; not joined: {c['not_joined']}; without a native "
          f"identifier (not joined): {c['without_native_id']} ({kinds})")
        w(f"- Records that give events (joined): {joined['records']}; share that holds each "
          "field: "
          + ", ".join(f"`{field}` {pct(joined['shares'][field], 1)}" for field in ADAPTER_FIELDS))
        forked = ", ".join(f"`{kind}` {n}" for kind, n in joined["forked"].most_common())
        w(f"- Events with `forked_from`: {sum(joined['forked'].values())} ({forked}); distinct "
          f"`forked_from.session_id`: {joined['forked_sessions']}")
    w("")

    w("## Forks\n")
    pairs = fork_pairs(results)
    with_main = sum(1 for r in results if not r["is_subagent"])
    w(f"- Sessions: {pairs['sessions']} ({with_main} with a main file); native identifiers: "
      f"{pairs['identifiers']}; shared by two sessions or more: {pairs['shared_identifiers']}; "
      f"pairs of sessions that share identifiers: {pairs['pairs']} (one session only inside the "
      f"range: {pairs['original_found']}; both: {pairs['both']}; neither: {pairs['ambiguous']}).")
    w("- A session is named by the rank of its identifier in the order of the identifiers. For "
      "each pair: the count of shared identifiers, and for each session the count of its own "
      "records inside the time range of the shared ones (GLOSSARY.md › Original).\n")
    w("| Session A | Session B | Shared | Own of A in range | Own of B in range |")
    w("|---|---|---|---|---|")
    for first, second, shared_n, own_a, own_b in pairs["rows"]:
        w(f"| {first} | {second} | {shared_n} | {own_a} | {own_b} |")
    w("")

    w("## Interruptions\n")
    w(
        f"- user records: {sum(r['user_total'] for r in results)}; with a text: "
        f"{sum(r['user_text'] for r in results)}; text starting with the interruption prefix: "
        f"{sum(r['user_interrupted'] for r in results)}\n"
    )

    w("## Values of `toolDenialKind`\n")
    for value, n in sorted(denials.items()):
        w(f"- `{value}`: {n}")
    if not denials:
        w("- none")
    w("")

    unpaired = sum(r["unpaired"] for r in results)
    w("## Tool results of the delegation tools\n")
    w("\n".join(delegate_lines(delegate)))
    w(f"- tool results with no tool call of the same file: {unpaired}\n")

    w("## Input keys of the edit tools without a sample\n")
    for tool in INPUT_KEY_TOOLS:
        keys = {k.split(":", 1)[1]: n for k, n in input_keys.items() if k.startswith(f"{tool}:")}
        others = {
            k.split(":", 1)[1]: n for k, n in input_other.items() if k.startswith(f"{tool}:")
        }
        body = ", ".join(f"`{k}` ({n})" for k, n in sorted(keys.items())) or "no calls"
        if others:
            body += "; input that is not an object: "
            body += ", ".join(f"{t} ({n})" for t, n in sorted(others.items()))
        w(f"- `{tool}`: {body}")
    w("")

    w("## Subagent files and parent links\n")
    subs = [r for r in results if r["is_subagent"]]
    if not subs:
        w("- none")
    for r in subs:
        w(
            f"- `{r['display']}`: {r['records']} records; records whose `agentId` is not an agent "
            f"of the file: {r['other_agent']} (distinct other agents: {len(r['other_ids'])})"
        )
        if r["parent_paths"]:
            for (p, t), n in sorted(r["parent_paths"].items()):
                w(f"  - key of a parent name `{p}`: {t} ({n})")
        else:
            w("  - no key of a parent name")
    w("")

    w("## Origins, models, entry points (every record)\n")
    w("- `origin.kind` on every record that holds `origin`: "
      + (", ".join(f"`{kind}` {n}" for kind, n in origin_kinds.most_common()) or "none"))
    w("- `message.model` of the `assistant` records: "
      + (", ".join(f"`{model}` {n}" for model, n in models.most_common()) or "none"))
    w("- `entrypoint` of every record that shows one: "
      + (", ".join(f"`{e}` {n}" for e, n in entrypoints.most_common()) or "none"))
    provider_paths = sorted({key[0] for kinds in paths_by_kind.values() for key in kinds
                             if "provider" in key[0].lower()})
    w("- key paths whose name holds `provider`: "
      + (", ".join(f"`{p}`" for p in provider_paths) or "none"))
    w("")

    a.out.mkdir(parents=True, exist_ok=True)
    out = a.out / f"survey-{dt.date.today().isoformat()}.md"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"Wrote {out} in {(dt.datetime.now() - started).total_seconds():.0f} s")


if __name__ == "__main__":
    main()

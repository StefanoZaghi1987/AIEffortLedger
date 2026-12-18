"""The reading of the files of a session: each line of a file is one JSON record with its line
number, a last line without a line break waits for the settle time, and the records of a file
that give no event — a line that gives no record, or a record that the mapping finds invalid —
warn, the first 10 by name and one warning with the count of all of them;
the records of a session become the complete events that their rows give
(claude-code-adapter.md › Native logs, › Records and events, › Complete events;
ingestion.md › Adapters)."""

import json
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, NamedTuple

from ...events import Event, EventKey, event_key
from .completeness import complete_events, records_of
from .discovery import SessionFiles
from .forks import assign_forks
from .mapping import SessionRecord, map_session
from .subagents import deduplicate, link_subagents
from .tables import RECORD_TYPES

_NAMED_INVALID_RECORDS = 10
"""The records of one file that give no event and name their line; the records after them stay
in one warning that counts all the records of the file that give no event."""


class ReadContext(NamedTuple):
    """What the reading of the sessions needs from the ingestion: the machine that reads, the
    instant of the reading, the settle time of the person, and the lookup that names the
    session that holds a native identifier already in the store."""

    machine: str
    now: datetime
    settle_time: int
    native_id_owner: Callable[[str, str], tuple[str, str] | None]


class ReadResult(NamedTuple):
    """What the reading of the sessions gives: the complete events, the pairs of agent tool
    and session whose events stay held back, the warnings, the tool names that no category
    of the adapter lists, and, for each event in the order of the events, the position among
    the sessions read of the copy that gave it; an adapter that gives no positions gives
    every event of a session from its first copy."""

    events: list[Event]
    held_back: set[tuple[str, str]]
    warnings: list[dict]
    unknown_tools: set[str]
    copies: tuple[int, ...] = ()


def read_file(
    path: Path, settled: bool
) -> tuple[list[tuple[int, dict]], bool, list[dict]]:
    """Read the lines of one file of a native log: the records with their line number, whether
    a last line without a line break stayed unread, and the warnings.

    The bytes are read line by line and each line is decoded on its own, so a line whose bytes
    are not valid UTF-8 is a record that is not valid JSON, with the same warning and no event.
    The first 10 lines of the file that give no record name their line; one summary warning
    names the count of all the lines of the file that give no record.
    A last line without a line break is not read while the file is not settled, because the
    agent tool is still writing it, and is read like any other line when it is settled.
    A file that is gone at the reading is a file the agent tool deleted after the selection
    named the session: it gives no record, no unread line, and one warning that names it.
    """
    records, unread, invalid, placed = _read_lines(path, settled)
    named = _invalid_warnings(path, invalid)
    placed.extend((warning["values"]["line"], warning)
                  for warning in named[:_NAMED_INVALID_RECORDS])
    placed.sort(key=lambda item: item[0])
    return records, unread, [warning for _, warning in placed] + named[_NAMED_INVALID_RECORDS:]


def _read_lines(
    path: Path, settled: bool
) -> tuple[list[tuple[int, dict]], bool, list[int], list[tuple[int, dict]]]:
    """Read the lines of one file as `read_file` does: the records with their line number,
    whether a last line without a line break stayed unread, the number of every line that
    gives no record, and the other warnings of the file, each with the line that gave it."""
    try:
        data = path.read_bytes()
    except OSError:
        return [], False, [], [(0, {"code": "native_log_gone", "values": {"file": str(path)}})]
    records: list[tuple[int, dict]] = []
    invalid: list[int] = []
    warnings: list[tuple[int, dict]] = []
    unread = False
    if not data:
        return records, unread, invalid, warnings
    *complete, last = data.split(b"\n")
    if last:
        if settled:
            complete.append(last)
        else:
            unread = True
    seen: set[tuple[str, str]] = set()
    for number, raw in enumerate(complete, start=1):
        try:
            record: Any = json.loads(raw.decode("utf-8"))
        except ValueError:
            record = None
        if not isinstance(record, dict):
            invalid.append(number)
            continue
        records.append((number, record))
        warning = _unknown_type(record, seen)
        if warning is not None:
            warnings.append((number, warning))
    return records, unread, invalid, warnings


def _invalid_warnings(path: Path, lines: Sequence[int]) -> list[dict]:
    """The warnings of the lines of one file whose records give no event, in the order of the
    lines: the first 10 by name, and one warning with the count of all of them when the file
    holds more."""
    warnings = [{"code": "invalid_record", "values": {"file": str(path), "line": line}}
                for line in lines[:_NAMED_INVALID_RECORDS]]
    if len(lines) > _NAMED_INVALID_RECORDS:
        warnings.append({"code": "invalid_records_summary",
                         "values": {"file": str(path), "count": len(lines)}})
    return warnings


def read_sessions(sessions: Sequence[SessionFiles], context: ReadContext) -> ReadResult:
    """Read every file of the given sessions and map their records to the events that no later
    record of the session can change.

    The files of a session are read together, the file of the main agent first and then the
    files of the subagents by name, because a record that two files hold gives one event, from
    the first copy that sits in the file of the agent that it names, with the usage of every
    copy of a line of a response (subagents.py › `deduplicate`). A session is settled when none
    of its files changed for the settle time; only a settled session reads its last line
    without a line break, and every event of a settled session is complete. A session that
    holds an event back, or whose last line stayed unread, names itself in the held-back
    sessions of the result, so that the next ingestion reads it again although its files did
    not change. One warning names each record type and format version that the adapter does
    not know, in any file of any session of the reading; an entrypoint value or a tool
    name that the adapter does not know warns when a record that carries it reaches the
    mapping — a record without a valid instant, or a meta record, skips first. A
    record whose message is not an object, or a record of a type that gives events whose
    `timestamp` is absent or is not an instant with an offset, warns like a line that is not
    valid JSON: the mapping names the order of its file, the reading the path, and the
    records of a file that give no event, from either cause, are counted together, the
    first 10 in the order of their lines by name and one warning with the count of all of
    them when the file holds more. A file of a session that is gone at
    the reading — the agent tool deleted it after the selection named the session — gives
    no event, no unread line, and one warning that names the file.

    The sessions of the reading that name the same agent tool and the same session
    identifier are the copies of one session, one in each folder that holds it, and are read
    as one session (ingestion.md › Adapters): each copy is mapped on its own, and the session
    keeps one event by event key, from the copy that reads more records of the event — the
    lines of its response, the record of its call and that of its result, or its own record —
    or, when the counts are equal, from the first copy that gives it in the order of the
    sessions given. The session is settled when no file of any copy changed for the settle
    time; each event of that one list is complete by the files of the copy that gives it,
    and the session holds an event back when any copy does. A copy is behind another when
    the other gives every event key that it gives, as the same event or as one that reads
    more records, and it holds no key that the other lacks. Each pair of copies, before the
    settle time keeps any event back, gives one warning: `ambiguous_session_folder` when each
    copy is behind the other, the same events; nothing when one copy is behind the other;
    `session_copies_differ` when neither is, because each holds a key that the other lacks,
    or because under a key that both hold they give two different events that read the same
    number of records — two different events under one identifier that the adapter makes
    among them. The events that two sessions of the reading share move to the original of
    their pair, and the events that stay in a forked session name the session and the
    instant that its history was copied from. The result names, for each event, the copy
    that gave it.
    """
    events: list[Event] = []
    warnings: list[dict] = []
    unknown_tools: set[str] = set()
    held_back: set[tuple[str, str]] = set()
    seen: set[tuple[str, str]] = set()
    read: dict[tuple[str, str], list[Event]] = {}
    origin: dict[int, int] = {}
    positions: dict[tuple[str, str], list[int]] = {}
    for position, session in enumerate(sessions):
        positions.setdefault((session.tool, session.session_id), []).append(position)
    for key, places in positions.items():
        copies = [sessions[position] for position in places]
        settled = _is_settled(copies, context)
        files: list[tuple[str, Path]] = []
        rows: list[list[SessionRecord]] = []
        mapped: list[list[Event]] = []
        counted: list[list[int]] = []
        unread = False
        for copy in copies:
            copy_files = _files_of(copy)
            copy_rows: list[SessionRecord] = []
            invalid: dict[int, list[int]] = {}
            for order, (agent, path) in enumerate(copy_files, start=len(files)):
                records, line_unread, invalid[order], placed = _read_lines(path, settled)
                unread = unread or line_unread
                copy_rows.extend(
                    SessionRecord(agent, order, number, record) for number, record in records)
                for _, warning in placed:
                    _add_warning(warning, seen, warnings)
            files.extend(copy_files)
            copy_rows, copy_warnings = deduplicate(copy_rows)
            copy_events, session_warnings = map_session(copy_rows, copy.tool, context.machine)
            link_subagents(copy_events, copy_rows)
            rows.append(copy_rows)
            mapped.append(copy_events)
            counted.append(records_of(copy_events, copy_rows))
            for warning in session_warnings:
                if warning["code"] == "invalid_record":
                    values = warning["values"]
                    invalid.setdefault(values["file"], []).append(values["line"])
            for order, lines in invalid.items():
                warnings.extend(_invalid_warnings(files[order][1], sorted(lines)))
            for warning in copy_warnings:
                _add_warning(warning, seen, warnings)
            for warning in session_warnings:
                if warning["code"] == "invalid_record":
                    continue
                _add_warning(warning, seen, warnings)
                if warning["code"] == "unknown_tool_name":
                    unknown_tools.add(warning["values"]["tool"])
        warnings.extend(_compare_copies(copies, mapped, counted))
        merged = _merge_copies(mapped, counted, places, origin)
        complete: set[int] = set()
        waiting = False
        for position, copy_rows in zip(places, rows):
            part = [event for event in merged if origin[id(event)] == position]
            done, part_waits = complete_events(part, copy_rows, settled)
            complete.update(id(event) for event in done)
            waiting = waiting or part_waits
        read[key] = [event for event in merged if id(event) in complete]
        if waiting or unread:
            held_back.add(key)
    for warning in assign_forks(read, context.native_id_owner):
        _add_warning(warning, seen, warnings)
    for session_events in read.values():
        events.extend(session_events)
    copies_of_events = tuple(origin[id(event)] for event in events)
    return ReadResult(events, held_back, warnings, unknown_tools, copies_of_events)


def _merge_copies(
    mapped: Sequence[list[Event]],
    counted: Sequence[list[int]],
    positions: Sequence[int],
    origin: dict[int, int],
) -> list[Event]:
    """One list of the events of the copies of one session: under each event key, the events
    of the copy that reads the most records of it, or of the first copy by the order of the
    sessions given when the counts are equal; the events keep the order of the copies and of
    their events. `origin` records, by the identity of each event, the position of the copy
    that gave it among the sessions of the reading."""
    giver: dict[EventKey, tuple[int, int]] = {}
    for copy_events, counts, position in zip(mapped, counted, positions):
        for event, count in zip(copy_events, counts):
            key = event_key(event)
            known = giver.get(key)
            if known is None or count > known[0]:
                giver[key] = (count, position)
    merged: list[Event] = []
    for copy_events, counts, position in zip(mapped, counted, positions):
        for event in copy_events:
            if giver[event_key(event)][1] == position:
                merged.append(event)
                origin[id(event)] = position
    return merged


def _compare_copies(
    copies: Sequence[SessionFiles], mapped: Sequence[list[Event]], counted: Sequence[list[int]]
) -> list[dict]:
    """One warning for each pair of copies of one session whose events call for one, in the
    order of the copies: `ambiguous_session_folder` when each copy is behind the other, so
    they give the same events; nothing when one copy is behind the other; `session_copies_differ`
    when neither is (`_behind`)."""
    by_key = [_by_key(copy_events, counts)
              for copy_events, counts in zip(mapped, counted)]
    warnings: list[dict] = []
    for one in range(len(copies)):
        for other in range(one + 1, len(copies)):
            first, second = by_key[one], by_key[other]
            one_behind = _behind(first, second)
            other_behind = _behind(second, first)
            if one_behind and other_behind:
                code = "ambiguous_session_folder"
            elif one_behind or other_behind:
                continue
            else:
                code = "session_copies_differ"
            first_folder, second_folder = _folders_of(copies[one], copies[other])
            warnings.append({"code": code, "values": {
                "session_id": copies[one].session_id,
                "first": str(first_folder), "second": str(second_folder)}})
    return warnings


def _by_key(events: Sequence[Event], counts: Sequence[int]) -> dict[EventKey, tuple[Event, int]]:
    """The events of one copy by event key, each with the number of records of the session
    that it reads; a key that the copy gives twice keeps the first event."""
    keyed: dict[EventKey, tuple[Event, int]] = {}
    for event, count in zip(events, counts):
        keyed.setdefault(event_key(event), (event, count))
    return keyed


def _behind(
    first: Mapping[EventKey, tuple[Event, int]], second: Mapping[EventKey, tuple[Event, int]]
) -> bool:
    """Whether the copy of `first` is behind the copy of `second`: it holds no event key that
    the other lacks, and under each key that both hold the two give the same event, or the
    first reads fewer records of it."""
    return all(key in second and (event == second[key][0] or count < second[key][1])
               for key, (event, count) in first.items())


def _folders_of(first: SessionFiles, second: SessionFiles) -> tuple[Path, Path]:
    """The two folders that a warning names for two copies of one session: their folders of
    native logs, or, when one folder of native logs holds both, their launch folders."""
    if first.folder != second.folder:
        return first.folder, second.folder
    return _launch_folder(first), _launch_folder(second)


def _launch_folder(session: SessionFiles) -> Path:
    """The launch folder that holds the files of a session: the folder of the file of the
    main agent, or the folder three levels above the file of a subagent
    (`<launch folder>/<session>/subagents/agent-<agent>.jsonl`)."""
    if session.main is not None:
        return session.main.parent
    return next(iter(session.subagents.values())).parent.parent.parent


def _add_warning(warning: dict, seen: set[tuple[str, str]], warnings: list[dict]) -> None:
    """Append the warning unless a warning of the same value came before it."""
    key = _warning_key(warning)
    if key is not None:
        if key in seen:
            return
        seen.add(key)
    warnings.append(warning)


def _unknown_type(record: dict, seen: set[tuple[str, str]]) -> dict | None:
    """The warning of a record whose type and format version the adapter does not know, the
    first time that the pair comes; `None` for a known type or a pair already seen."""
    kind = record.get("type", "")
    version = record.get("version", "")
    key = (str(kind), str(version))
    if (isinstance(kind, str) and kind in RECORD_TYPES) or key in seen:
        return None
    seen.add(key)
    return {"code": "unknown_record_type",
            "values": {"type": str(kind), "version": str(version)}}


def _warning_key(warning: dict) -> tuple[str, str] | None:
    """The value that one warning of the adapter names, when warnings of the same value stay to
    one: the record type and format version, the entrypoint value, or the tool name. A warning
    with no value, such as one about a permission on several results, stays to none."""
    code = warning["code"]
    values = warning.get("values", {})
    if code == "unknown_record_type":
        return code, f"{values['type']}|{values['version']}"
    if code == "unknown_entrypoint":
        return code, str(values["value"])
    if code == "unknown_tool_name":
        return code, str(values["tool"])
    return None


def _files_of(session: SessionFiles) -> list[tuple[str, Path]]:
    """The files of a session with the agent whose file each is: the file of the main agent,
    then the files of the subagents by name."""
    files = [("", session.main)] if session.main else []
    files.extend((name, session.subagents[name]) for name in sorted(session.subagents))
    return files


def _is_settled(copies: Sequence[SessionFiles], context: ReadContext) -> bool:
    """Whether no file of any copy of a session changed for the settle time: the newest time
    of change among the files of its copies is at least that far in the past. A file that is
    gone has no time of change and stays out, so a session whose files are all gone is
    settled."""
    moments = []
    for copy in copies:
        for _, path in _files_of(copy):
            try:
                changed = path.stat().st_mtime
            except OSError:
                continue
            moments.append(datetime.fromtimestamp(changed, timezone.utc))
    if not moments:
        return True
    return (context.now - max(moments)).total_seconds() >= context.settle_time

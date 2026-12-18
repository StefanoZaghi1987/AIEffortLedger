"""The mapping of the records of a session to events: the rows of the table of records, the
token counts, the token parts, the request counts, and the price factors of a response, the
outputs of the advisor that a response called, the category of each tool name, the size
counters of a call of a tool of the edit category, and the event identifier of a record
without a native identifier
(claude-code-adapter.md › Records and events, › Tokens, › Requests and price factors,
› Tool categories, › Size counters; event-schema.md › Keys and invariants)."""

from collections.abc import Iterator, Sequence
from typing import Any, NamedTuple

from ...events import Event, format_instant, lowest_version, parse_instant
from .size import size_counters
from .tables import SOURCE, TOOL_CATEGORIES, invocation_of

DECISION_TOOLS: dict[str, str] = {
    "AskUserQuestion": "question",
    "ExitPlanMode": "plan_approval",
}
"""The decision type that each tool whose use also asks for a decision gives."""

ORIGIN_KINDS: dict[str, str] = {
    "task-notification": "task_notification",
    "coordinator": "coordinator",
    "peer": "peer",
}
"""The input origin that each kind of the origin of a record of the person gives."""

TURN_ORIGINS: dict[str, str] = {
    "peer": "peer",
    "task_notification": "task_notification",
}
"""The input origin that each `turnOrigin` of a record of the person without `origin` gives;
`human` leaves the record to the text tags."""

INSTANT_RECORD_TYPES: tuple[str, ...] = ("assistant", "user", "queue-operation")
"""The record types that give events; only a record of these types needs an instant."""

NOTIFICATION_TAG = "<task-notification"
NO_ORIGIN_TAGS: tuple[str, ...] = (
    "<task-notification", "<local-command-stdout", "<local-command-caveat", "<system-reminder",
)
"""The tags with which the text of a record without `origin` is no prompt of the person: a text
that starts with the tag of a task notification is a notification, the other tags give no event."""

INTERRUPTION = "[Request interrupted by user"
"""The text with which a record of the person begins when the person stops the agent turn."""

TOKEN_KEYS: tuple[tuple[str, str], ...] = (
    ("input", "input_tokens"),
    ("output", "output_tokens"),
    ("cache_read", "cache_read_input_tokens"),
)
"""The token category that each key of the usage of a response gives."""

PART_KEYS: tuple[tuple[str, str, str, str], ...] = (
    ("output", "thinking", "output_tokens_details", "thinking_tokens"),
)
"""The token category, the part name, and the usage keys of the object and of the count of
each token part of a response (claude-code-adapter.md › Tokens)."""

ADVISOR_ITEM = "advisor_message"
"""The type of an item of `usage.iterations` that holds the usage of the advisor."""

EXECUTOR_ITEM = "message"
"""The type of an item of `usage.iterations` whose counts the top-level keys already sum."""

ADVISOR_MARK = ":advisor:"
"""The text between the identifier of a response and the position of one of its advisor
outputs (claude-code-adapter.md › Records and events)."""

REQUEST_KEYS: tuple[tuple[str, str], ...] = (
    ("web_search", "web_search_requests"),
    ("web_fetch", "web_fetch_requests"),
)
"""The request type that each key of the server tool usage of a response gives."""

PRICE_KEYS: tuple[str, ...] = ("speed", "service_tier", "inference_geo")
"""The price factors that the usage of a response names."""


class SessionRecord(NamedTuple):
    """One record of the files of a session: the agent whose file holds it, empty for the main
    agent, the order of that file in the session, the number of the line in the file, the
    record, and the other copies of the record in the files of other agents, which the row
    that gives the event holds (claude-code-adapter.md › Session fields)."""

    agent: str
    file_order: int
    line: int
    record: dict[str, Any]
    copies: tuple["SessionRecord", ...] = ()


class _Call(NamedTuple):
    """A use of a tool that the mapping has seen: the record of the agent that asked for it,
    the invocation of that record, the decision that the tool asks for, when one, the event of
    the call, and the input that the call gives to the tool."""

    row: SessionRecord
    invocation: str
    decision_type: str | None
    event: Event
    tool_input: dict[str, Any]


class _Input(NamedTuple):
    """The input event that a record of the person without a result of a tool gives: the kind
    of the event, its input origin for a notification, and its native identifier when the
    record names one."""

    kind: str | None
    origin: str | None
    native_id: str | None


def map_session(
    records: Sequence[SessionRecord], tool: str, machine: str
) -> tuple[list[Event], list[dict]]:
    """The events that the records of one session give, and their warnings: every event carries
    the agent tool and the machine of the session, and the invocation of the entrypoint of its
    own record, because a resumed session can change it, or, when its record shows none, that of
    the last earlier record of its file that shows one (event-schema.md › Fields).

    The records come in the order of the files of the session and of the lines in each file; a
    response that the source writes on several lines becomes one `agent_output` with the largest
    token counts, token parts, and request counts and the price factors of the last line that
    gives each, and one `agent_output` more for each advisor item of its usage, with the
    timestamp and the invocation of the response. The copies that a row holds are lines of the
    same response at their own places in that order, for the usage alone; the row gives the
    rest of the event (event-schema.md › Keys and invariants). Once the usage of each response
    is merged, every event takes the lowest schema version that holds its kind and its fields
    (event-schema.md › Encoding).

    A record of the agent whose `message` is not an object gives no event and one `invalid_record`
    warning, which names the order of the file of the session instead of the file, because the
    mapping does not know the file; the reading names the file. A record of a type that gives
    events (`assistant`, `user`, `queue-operation`) whose `timestamp` is absent or is not an
    instant with an offset gives no event and the same warning; a record of another type needs
    no instant.

    A record of the person gives the events of the rows of its kind: the result of each use of a
    tool that it holds, the decision of the person that the result of a question or of a plan
    approval gives, the request of a decision and the decision that a permission gives, the
    notification of a machine origin, by `origin.kind` or by the `turnOrigin` of a record without
    `origin`, and, without a result of a tool and without a machine origin, its prompt, its
    notification, or its interruption; a message that the person typed while the agent worked
    gives a queued message. An origin or a permission source that no row names gives one warning
    that names the value, once per value.
    """
    identifiers = event_identifiers(records)
    invocations = _record_invocations(records)
    warnings: list[dict] = []
    seen_entrypoints: set[str] = set()
    seen_tools: set[str] = set()
    seen_origins: set[str] = set()
    seen_sources: set[str] = set()
    calls: dict[Any, _Call] = {}
    events: list[Event] = []
    responses: dict[tuple, Event] = {}
    advisors: list[tuple[Event, Event]] = []
    fallbacks: dict[tuple, int] = {}
    pending: dict[tuple, list[SessionRecord]] = {}
    lines: list[tuple[SessionRecord, SessionRecord | None]] = [(row, None) for row in records]
    lines.extend((copy, row) for row in records for copy in row.copies)
    for row, kept in sorted(lines, key=lambda item: (item[0].file_order, item[0].line)):
        if kept is not None:
            _merge_copy(row, kept, responses, pending, events, advisors, warnings, fallbacks)
            continue
        record = row.record
        if _meta_without_event(record):
            continue
        if _instant_of(record) is None:
            if record.get("type") in INSTANT_RECORD_TYPES:
                warnings.append({"code": "invalid_record",
                                 "values": {"file": row.file_order, "line": row.line}})
            continue
        _warn_unknown_invocation(record, seen_entrypoints, warnings)
        invocation = invocations[(row.file_order, row.line)]
        kind = record.get("type")
        if kind == "assistant":
            _map_response(
                row, tool, machine, invocation, identifiers, responses, events,
                seen_tools, calls, warnings, fallbacks, advisors, pending)
        elif kind == "user":
            _map_person(row, tool, machine, invocation, identifiers, calls, seen_origins,
                        seen_sources, events, warnings)
        elif kind == "queue-operation":
            _map_queued(row, tool, machine, invocation, identifiers, events)
    for key, count in fallbacks.items():
        tokens = responses[key]["tokens"]
        _keep_largest(tokens, "cache_write_5m", count - tokens.get("cache_write_1h", 0))
    for advisor, response in advisors:
        advisor["timestamp"] = response["timestamp"]
        advisor["invocation"] = response["invocation"]
    for event in events:
        for field in ("tokens", "token_parts", "requests", "price_factors"):
            if event.get(field) == {}:
                del event[field]
        event["schema_version"] = lowest_version(event["kind"], event)
    return events, warnings


def event_identifiers(records: Sequence[SessionRecord]) -> dict[tuple[int, int], str]:
    """The event identifier of every record that gives an event without a native identifier, by
    the file order and line of its record: the kind of the event, the instant as the event
    stores it, and the position of the record among those with the same kind and instant, in the
    order of the files of the session and of the lines in each file (event-schema.md › Keys and
    invariants)."""
    identifiers: dict[tuple[int, int], str] = {}
    counted: dict[tuple[str, str], int] = {}
    invocations = _record_invocations(records)
    for row in sorted(records, key=lambda item: (item.file_order, item.line)):
        record = row.record
        instant = _instant_of(record)
        if _meta_without_event(record) or instant is None:
            continue
        for kind, native_id in _events_of(row, invocations[(row.file_order, row.line)]):
            if native_id is not None:
                continue
            position = counted.get((kind, instant), 0)
            counted[(kind, instant)] = position + 1
            identifiers[(row.file_order, row.line)] = f"{kind}:{instant}:{position}"
    return identifiers


def _record_invocations(records: Sequence[SessionRecord]) -> dict[tuple[int, int], str]:
    """The invocation of every record, by its file order and line: that of its entrypoint, or,
    for a record without `entrypoint`, that of the last earlier record of its file whose
    entrypoint gives one, `unknown` when there is none; an entrypoint that no invocation gives is
    `unknown` and gives nothing to inherit (claude-code-adapter.md › Session fields)."""
    invocations: dict[tuple[int, int], str] = {}
    shown: dict[int, str] = {}
    for row in sorted(records, key=lambda item: (item.file_order, item.line)):
        place = (row.file_order, row.line)
        if row.record.get("entrypoint") is None:
            invocations[place] = shown.get(row.file_order, "unknown")
            continue
        invocation, warning = invocation_of(row.record)
        if warning is None:
            shown[row.file_order] = invocation
        invocations[place] = invocation
    return invocations


def _message_of(record: dict[str, Any]) -> dict[str, Any] | None:
    """The message of a record when it is an object that the mapping reads, else None."""
    message = record.get("message")
    return message if isinstance(message, dict) else None


def _model_of(message: dict[str, Any]) -> str | None:
    """The model of a response when the mapping maps it: a non-empty string that does not start
    with `<`; every other value of the model gives no event (claude-code-adapter.md › Records
    and events)."""
    model = message.get("model")
    if not (isinstance(model, str) and model) or model.startswith("<"):
        return None
    return model


def _native_id_of(message: dict[str, Any]) -> str | None:
    """The native identifier of a response: its `message.id` when it is a non-empty string,
    else None, so that an empty or absent identifier falls to the identifier of its record at
    every site that derives it (event-schema.md › Keys and invariants)."""
    message_id = message.get("id")
    return message_id if isinstance(message_id, str) and message_id else None


def _response_key(row: SessionRecord) -> tuple[str, ...] | None:
    """The name that the lines of one response share: the native identifier of the message of
    the model, or the place of the row when the record gives none; a record that gives no
    response of a model names none. The completeness of the reading pairs the lines of one
    response with the same name (claude-code-adapter.md › Complete events)."""
    message = _message_of(row.record)
    if message is None or _model_of(message) is None:
        return None
    native_id = _native_id_of(message)
    if native_id is not None:
        return ("id", native_id)
    return ("row", row.file_order, row.line)


def _events_of(row: SessionRecord, invocation: str) -> Iterator[tuple[str, str | None]]:
    """The kind and the native identifier of every event that a record of the given invocation
    gives, for the rows that the mapping knows; an event whose native identifier is None takes
    the identifier of its record instead."""
    record = row.record
    kind = record.get("type")
    if kind == "assistant":
        message = _message_of(record)
        if message is None or _model_of(message) is None:
            return
        yield "agent_output", _native_id_of(message)
        for part in _parts(message):
            part_type = part.get("type")
            if part_type == "tool_use":
                call_id = part.get("id")
                yield "tool_call", f"tool_call:{call_id}"
                decision = DECISION_TOOLS.get(part.get("name"))
                if decision is not None:
                    yield "decision_request", f"decision_request:{decision}:{call_id}"
            elif part_type in ("server_tool_use", "mcp_tool_use"):
                yield "tool_call", f"tool_call:{part.get('id')}"
    elif kind == "user":
        results = _tool_results_of(record)
        for part in results:
            yield "tool_result", f"tool_result:{part.get('tool_use_id')}"
        mapped, warning = _origin_of(record)
        if mapped is not None:
            yield "notification", _uuid_of(record)
        elif warning is None and not results:
            found = _input_of(record, row.agent, invocation)
            if found.kind is not None:
                yield found.kind, found.native_id
    elif kind == "queue-operation":
        if _queued_of(record):
            yield "queued_message", None


def _map_response(
    row: SessionRecord,
    tool: str,
    machine: str,
    invocation: str,
    identifiers: dict[tuple[int, int], str],
    responses: dict[tuple, Event],
    events: list[Event],
    seen_tools: set[str],
    calls: dict[Any, _Call],
    warnings: list[dict],
    fallbacks: dict[tuple, int],
    advisors: list[tuple[Event, Event]],
    pending: dict[tuple, list[SessionRecord]],
) -> None:
    """Map one record of the agent: its response, the outputs of the advisor that its usage
    holds, and one event for each use of a tool that its content holds, whose call the mapping
    remembers for the rows of its result. The first line of a response takes first the usage
    of the copies that came before it. A `message` that is not an object gives no event and
    one `invalid_record` warning."""
    message = _message_of(row.record)
    if message is None:
        warnings.append({"code": "invalid_record",
                         "values": {"file": row.file_order, "line": row.line}})
        return
    model = _model_of(message)
    if model is None:
        return
    native_id = _native_id_of(message)
    key = _response_key(row)
    output = responses.get(key)
    if output is None:
        output = _skeleton(row, "agent_output", "agent", tool, machine, invocation,
                           identifiers, native_id)
        output["model"] = model
        responses[key] = output
        events.append(output)
        for copy in pending.pop(key, []):
            _merge_usage(copy, output, key, responses, events, advisors, warnings, fallbacks)
    output["timestamp"] = _instant_of(row.record)
    output["invocation"] = invocation
    _merge_usage(row, output, key, responses, events, advisors, warnings, fallbacks)
    for part in _parts(message):
        part_type = part.get("type")
        if part_type == "tool_use":
            decision = DECISION_TOOLS.get(part.get("name"))
            call = _tool_call(row, part, tool, machine, invocation,
                              identifiers, seen_tools, warnings)
            events.append(call)
            tool_input = part.get("input")
            calls[part.get("id")] = _Call(row, invocation, decision, call,
                                          tool_input if isinstance(tool_input, dict) else {})
            if decision is not None:
                call_id = part.get("id")
                event = _skeleton(row, "decision_request", "agent", tool, machine,
                                  invocation, identifiers,
                                  f"decision_request:{decision}:{call_id}")
                event["decision_type"] = decision
                event["call_id"] = call_id
                events.append(event)
        elif part_type in ("server_tool_use", "mcp_tool_use"):
            events.append(_tool_call(row, part, tool, machine, invocation,
                                     identifiers, seen_tools, warnings))


def _merge_copy(
    copy: SessionRecord,
    kept: SessionRecord,
    responses: dict[tuple, Event],
    pending: dict[tuple, list[SessionRecord]],
    events: list[Event],
    advisors: list[tuple[Event, Event]],
    warnings: list[dict],
    fallbacks: dict[tuple, int],
) -> None:
    """Take the usage of a copy of a line into the response of the row that gives the event,
    because the copies of a line are lines of the same response; a copy that comes before the
    first line of its response waits for it (event-schema.md › Keys and invariants)."""
    key = _response_key(kept)
    if key is None or kept.record.get("type") != "assistant":
        return
    output = responses.get(key)
    if output is None:
        pending.setdefault(key, []).append(copy)
    else:
        _merge_usage(copy, output, key, responses, events, advisors, warnings, fallbacks)


def _merge_usage(
    row: SessionRecord,
    output: Event,
    key: tuple,
    responses: dict[tuple, Event],
    events: list[Event],
    advisors: list[tuple[Event, Event]],
    warnings: list[dict],
    fallbacks: dict[tuple, int],
) -> None:
    """Take the usage of one line of a response into its output and into the outputs of its
    advisor."""
    message = _message_of(row.record)
    usage = message.get("usage") if message is not None else None
    if isinstance(usage, dict):
        _keep_fallback(fallbacks, key, _merge_tokens(output, usage))
        _merge_token_parts(output, usage)
        _merge_requests(output, usage)
        _merge_price_factors(output, usage)
        _merge_advisors(row, output, usage, key, responses, events, advisors, warnings,
                        fallbacks)


def _map_person(
    row: SessionRecord,
    tool: str,
    machine: str,
    invocation: str,
    identifiers: dict[tuple[int, int], str],
    calls: dict[Any, _Call],
    seen_origins: set[str],
    seen_sources: set[str],
    events: list[Event],
    warnings: list[dict],
) -> None:
    """Map a record of the person: the event of each result of a tool that it holds, the size
    counters that each result gives to the event of its call, the decisions that its results
    and its permission give, the notification of a machine origin (`_origin_of`), which every
    record of the person takes, and, without a result of a tool and without a machine origin,
    the prompt, notification, or interruption of its input."""
    record = row.record
    results = _tool_results_of(record)
    use_result = record.get("toolUseResult")
    if not isinstance(use_result, dict):
        use_result = {}
    for part in results:
        tool_use_id = part.get("tool_use_id")
        event = _skeleton(row, "tool_result", "system", tool, machine, invocation,
                          identifiers, f"tool_result:{tool_use_id}")
        event["call_id"] = tool_use_id
        events.append(event)
        held = calls.get(tool_use_id)
        if held is not None:
            held.event.update(size_counters(
                held.event.get("tool_name", ""), held.tool_input, use_result,
                part.get("is_error") is True))
    _map_decisions(row, results, tool, machine, invocation, calls, identifiers, events)
    _map_permission(row, results, tool, machine, invocation, calls, identifiers,
                    seen_sources, events, warnings)
    mapped, warning = _origin_of(record)
    if warning is not None:
        _warn_once_by_origin(warning, seen_origins, warnings)
    if mapped is not None:
        event = _skeleton(row, "notification", "system", tool, machine, invocation,
                          identifiers, _uuid_of(record))
        event["input_origin"] = mapped
        events.append(event)
    if not results and mapped is None and warning is None:
        found = _input_of(record, row.agent, invocation)
        if found.kind is not None:
            actor = "system" if found.kind == "notification" else "human"
            event = _skeleton(row, found.kind, actor, tool, machine, invocation,
                              identifiers, found.native_id)
            if found.origin is not None:
                event["input_origin"] = found.origin
            events.append(event)


def _warn_once_by_origin(warning: dict, seen_origins: set[str], warnings: list[dict]) -> None:
    """Keep a warning of the input of a record of the person: an origin value that no row names
    warns once per value, whether `origin.kind` or `turnOrigin` gives it."""
    if warning["code"] == "unknown_origin_kind":
        if warning["values"]["kind"] in seen_origins:
            return
        seen_origins.add(warning["values"]["kind"])
    warnings.append(warning)


def _map_decisions(
    row: SessionRecord,
    results: list[dict[str, Any]],
    tool: str,
    machine: str,
    invocation: str,
    calls: dict[Any, _Call],
    identifiers: dict[tuple[int, int], str],
    events: list[Event],
) -> None:
    """The decision of the person that the result of a question or of a plan approval gives,
    when the call that asked for it is among the records of the session."""
    for part in results:
        call_id = part.get("tool_use_id")
        held = calls.get(call_id)
        if held is None or held.decision_type is None:
            continue
        event = _skeleton(row, "decision", "human", tool, machine, invocation, identifiers,
                          f"decision:{held.decision_type}:{call_id}")
        event["decision_type"] = held.decision_type
        event["call_id"] = call_id
        events.append(event)


def _map_permission(
    row: SessionRecord,
    results: list[dict[str, Any]],
    tool: str,
    machine: str,
    invocation: str,
    calls: dict[Any, _Call],
    identifiers: dict[tuple[int, int], str],
    seen_sources: set[str],
    events: list[Event],
    warnings: list[dict],
) -> None:
    """The request of a decision and the decision that the permission of the record gives: a
    rule of the configuration gives neither, a source that no row names gives one warning per
    value, a permission on a record with more than one result names no use of a tool, and the
    permission on the result of a question or of a plan approval is the answer that the
    decision of its question gives already."""
    decision = row.record.get("permissionDecision")
    if not isinstance(decision, dict):
        return
    source = decision.get("source")
    if len(results) > 1:
        warnings.append({"code": "multi_tool_result_permission", "values": {}})
        return
    if not results:
        return
    if source == "config":
        return
    if not (isinstance(source, str) and source.startswith("user")):
        if isinstance(source, str) and source not in seen_sources:
            seen_sources.add(source)
            warnings.append(
                {"code": "unknown_permission_source", "values": {"source": source}})
        return
    tool_use_id = results[0].get("tool_use_id")
    held = calls.get(tool_use_id)
    if held is not None and held.decision_type is not None:
        return
    event = _skeleton(row, "decision", "human", tool, machine, invocation, identifiers,
                      f"decision:permission:{tool_use_id}")
    event["decision_type"] = "permission"
    event["call_id"] = tool_use_id
    events.append(event)
    if held is None:
        return
    request = _skeleton(held.row, "decision_request", "agent", tool, machine,
                        held.invocation, identifiers,
                        f"decision_request:permission:{tool_use_id}")
    request["decision_type"] = "permission"
    request["call_id"] = tool_use_id
    events.append(request)


def _map_queued(
    row: SessionRecord,
    tool: str,
    machine: str,
    invocation: str,
    identifiers: dict[tuple[int, int], str],
    events: list[Event],
) -> None:
    """Map the message that a person typed while the agent worked, which the record holds."""
    if _queued_of(row.record):
        events.append(_skeleton(row, "queued_message", "human", tool, machine, invocation,
                                identifiers, None))


def _tool_call(
    row: SessionRecord,
    part: dict[str, Any],
    tool: str,
    machine: str,
    invocation: str,
    identifiers: dict[tuple[int, int], str],
    seen_tools: set[str],
    warnings: list[dict],
) -> Event:
    """The event of one use of a tool, with its category and, for a name that no category of the
    table lists, a warning that names it."""
    call_id = part.get("id")
    event = _skeleton(row, "tool_call", "agent", tool, machine, invocation, identifiers,
                      f"tool_call:{call_id}")
    event["call_id"] = call_id
    name = part.get("name")
    if isinstance(name, str):
        event["tool_name"] = name
        category = TOOL_CATEGORIES.get(name)
        if category is None:
            category = "other"
            if name not in seen_tools:
                seen_tools.add(name)
                warnings.append({"code": "unknown_tool_name", "values": {"tool": name}})
        event["tool_category"] = category
    return event


def _skeleton(
    row: SessionRecord,
    kind: str,
    actor: str,
    tool: str,
    machine: str,
    invocation: str,
    identifiers: dict[tuple[int, int], str],
    native_id: str | None,
) -> Event:
    """The fields that every event of the adapter holds, from its own record; a field that the
    record does not give stays absent, never null."""
    record = row.record
    event: Event = {
        "source": SOURCE,
        "kind": kind,
        "actor": actor,
        "timestamp": _instant_of(record),
        "invocation": invocation,
        "agent_id": _agent_id(row, record),
        "machine": machine,
        "tool": tool,
    }
    if native_id is not None:
        event["native_id"] = native_id
        event["event_uid"] = native_id
    else:
        event["event_uid"] = identifiers[(row.file_order, row.line)]
    version = record.get("version")
    if isinstance(version, str) and version:
        event["source_format"] = version
    session_id = record.get("sessionId")
    if isinstance(session_id, str) and session_id:
        event["session_id"] = session_id
    cwd = record.get("cwd")
    if isinstance(cwd, str) and cwd:
        event["cwd"] = cwd
    branch = record.get("gitBranch")
    if isinstance(branch, str) and branch:
        event["branch"] = branch
    return event


def _merge_tokens(event: Event, usage: dict[str, Any]) -> int | None:
    """Take the largest value of each token category among the lines read so far, and return the
    count that a line without `cache_creation` gives for its cache write, or None. The caller
    keeps the largest such count and, when the response is complete, derives the count of the
    cache write of five minutes as that count without the largest write of one hour that any
    line of the response gives, whatever the order of the lines (claude-code-adapter.md ›
    Tokens)."""
    tokens = event.setdefault("tokens", {})
    for category, key in TOKEN_KEYS:
        _keep_largest(tokens, category, usage.get(key))
    creation = usage.get("cache_creation")
    creation = creation if isinstance(creation, dict) else None
    write_1h = creation.get("ephemeral_1h_input_tokens") if creation else None
    write_5m = creation.get("ephemeral_5m_input_tokens") if creation else None
    _keep_largest(tokens, "cache_write_1h", write_1h)
    _keep_largest(tokens, "cache_write_5m", write_5m)
    if write_5m is None and creation is None:
        total = usage.get("cache_creation_input_tokens")
        if isinstance(total, int) and not isinstance(total, bool):
            return total
    return None


def _merge_token_parts(event: Event, usage: dict[str, Any]) -> None:
    """Take the largest count of each token part among the lines read so far; a count of zero
    is not written, and a part is never a token category of its own (claude-code-adapter.md ›
    Tokens)."""
    for category, part, holder, key in PART_KEYS:
        details = usage.get(holder)
        value = details.get(key) if isinstance(details, dict) else None
        if isinstance(value, int) and not isinstance(value, bool) and value > 0:
            parts = event.setdefault("token_parts", {}).setdefault(category, {})
            if part not in parts or value > parts[part]:
                parts[part] = value


def _merge_advisors(
    row: SessionRecord,
    output: Event,
    usage: dict[str, Any],
    key: tuple,
    responses: dict[tuple, Event],
    events: list[Event],
    advisors: list[tuple[Event, Event]],
    warnings: list[dict],
    fallbacks: dict[tuple, int],
) -> None:
    """Take the usage of each `advisor_message` item of `usage.iterations` into the output of
    the advisor at the position of the item among the advisor items of the response: the
    first line that holds the position writes the output, with the model of the item and the
    fields of the response, and each line keeps the largest value of each token category
    (claude-code-adapter.md › Tokens). An advisor item without a model gives no output and
    keeps its position; such an item, an item of another type than the executor and the
    advisor, and a list of items that is not a list give one warning of an unknown structure
    for the line."""
    items = usage.get("iterations")
    if items is None:
        return
    unknown = not isinstance(items, list)
    position = 0
    for item in items if isinstance(items, list) else []:
        kind = item.get("type") if isinstance(item, dict) else None
        if kind == EXECUTOR_ITEM:
            continue
        if kind != ADVISOR_ITEM:
            unknown = True
            continue
        model = _model_of(item)
        advisor_key = (*key, "advisor", position)
        position += 1
        if model is None:
            unknown = True
            continue
        advisor = responses.get(advisor_key)
        if advisor is None:
            advisor = _advisor_output(output, model, position - 1)
            responses[advisor_key] = advisor
            events.append(advisor)
            advisors.append((advisor, output))
        _keep_fallback(fallbacks, advisor_key, _merge_tokens(advisor, item))
    if unknown:
        warnings.append(_unknown_structure(row.record))


def _advisor_output(response: Event, model: str, position: int) -> Event:
    """The output of the advisor at a position of a response: the fields of the response but
    its usage, the model of the item, and the event identifier of the response, then
    `:advisor:` and the position, which is its native identifier when the response has one
    (claude-code-adapter.md › Records and events)."""
    usage_fields = ("model", "tokens", "token_parts", "requests", "price_factors",
                    "native_id", "event_uid")
    advisor = {name: value for name, value in response.items() if name not in usage_fields}
    advisor["model"] = model
    identifier = f"{response['event_uid']}{ADVISOR_MARK}{position}"
    if "native_id" in response:
        advisor["native_id"] = identifier
    advisor["event_uid"] = identifier
    return advisor


def advised_response(identifier: str) -> str | None:
    """The identifier of the response whose advisor output the identifier names, or None for
    the identifier of any other event: an advisor output is complete with its response, and a
    copy of the record of the response is a copy of its advisor outputs too."""
    head, mark, position = identifier.rpartition(ADVISOR_MARK)
    return head if mark and position.isdigit() else None


def _unknown_structure(record: dict[str, Any]) -> dict:
    """The warning for a structure of a known record type that the adapter does not know: the
    record type and the format version (ingestion.md › Adapters)."""
    return {"code": "unknown_record_type",
            "values": {"type": str(record.get("type", "")),
                       "version": str(record.get("version", ""))}}


def _keep_fallback(fallbacks: dict[tuple, int], key: tuple, count: int | None) -> None:
    """Keep the largest count of a cache write that a line without `cache_creation` gives."""
    if count is not None and (key not in fallbacks or count > fallbacks[key]):
        fallbacks[key] = count


def _keep_largest(tokens: dict[str, int], category: str, value: Any) -> None:
    """Keep the largest whole number seen for the category; a key that no line gives leaves the
    category absent."""
    if isinstance(value, int) and not isinstance(value, bool):
        if category not in tokens or value > tokens[category]:
            tokens[category] = value


def _merge_requests(event: Event, usage: dict[str, Any]) -> None:
    """Take the largest count of each request type among the lines read so far; a count of zero
    is not written (event-schema.md › Fields)."""
    server = usage.get("server_tool_use")
    if not isinstance(server, dict):
        return
    requests = event.setdefault("requests", {})
    for name, key in REQUEST_KEYS:
        value = server.get(key)
        if isinstance(value, int) and not isinstance(value, bool) and value > 0:
            if name not in requests or value > requests[name]:
                requests[name] = value


def _merge_price_factors(event: Event, usage: dict[str, Any]) -> None:
    """Take the value of the last line read that gives each price factor, as text; a value of
    empty text is no value (claude-code-adapter.md › Requests and price factors)."""
    factors = event.setdefault("price_factors", {})
    for name in PRICE_KEYS:
        value = usage.get(name)
        if value is not None and str(value):
            factors[name] = str(value)


def _parts(message: Any) -> list[dict[str, Any]]:
    """The parts of the content of a message, as far as they are objects."""
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, list):
        return []
    return [part for part in content if isinstance(part, dict)]


def _tool_results_of(record: dict[str, Any]) -> list[dict[str, Any]]:
    """The blocks with the result of a tool that a record of the person holds."""
    return [part for part in _parts(record.get("message"))
            if part.get("type") == "tool_result"]


def _text_of(record: dict[str, Any]) -> str | None:
    """The text of a record of the person: the text of the content of its message — one
    string, or the joined texts of the `text` blocks of a list of blocks."""
    message = record.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    return _content_text(content)


def _content_text(content: Any) -> str | None:
    """The text of the content of a record of the person or of a message in the queue: the
    content itself when it is one string, or, when it is a list of blocks, the texts of its
    `text` blocks joined; a block of another type gives no text, so a list without a `text`
    block has no text."""
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return None
    texts = [part["text"] for part in content
             if isinstance(part, dict) and part.get("type") == "text"
             and isinstance(part.get("text"), str)]
    return "".join(texts) if texts else None


def _uuid_of(record: dict[str, Any]) -> str | None:
    """The native identifier of a record of the person: its `uuid` when it is a non-empty
    string, else None, so that a record without one falls to the identifier of its record
    (event-schema.md › Keys and invariants)."""
    uuid_value = record.get("uuid")
    return uuid_value if isinstance(uuid_value, str) and uuid_value else None


def _interrupted(record: dict[str, Any]) -> bool:
    """Whether the text of a record of the person begins with the text of an interruption."""
    text = _text_of(record)
    return text is not None and text.lstrip().startswith(INTERRUPTION)


def _machine_origin_of(record: dict[str, Any]) -> tuple[str | None, dict | None]:
    """The input origin that the kind of the origin of a record of the person gives, and the
    warning when no row names the kind or when the origin is not an object with a text kind; a
    kind `human` gives neither."""
    origin = record.get("origin")
    kind = origin.get("kind") if isinstance(origin, dict) else None
    if not isinstance(kind, str):
        return None, _unknown_structure(record)
    mapped = ORIGIN_KINDS.get(kind)
    if mapped is not None or kind == "human":
        return mapped, None
    return None, {"code": "unknown_origin_kind", "values": {"kind": kind}}


def _turn_origin_of(record: dict[str, Any]) -> tuple[str | None, dict | None]:
    """The input origin that the `turnOrigin` of a record of the person gives, and the warning
    when no row names its value or when it is not a text; a `turnOrigin` `human`, or none,
    gives neither."""
    if "turnOrigin" not in record:
        return None, None
    turn = record["turnOrigin"]
    if not isinstance(turn, str):
        return None, _unknown_structure(record)
    mapped = TURN_ORIGINS.get(turn)
    if mapped is not None or turn == "human":
        return mapped, None
    return None, {"code": "unknown_origin_kind", "values": {"kind": turn}}


def _origin_of(record: dict[str, Any]) -> tuple[str | None, dict | None]:
    """The input origin of a machine that a record of the person gives, and the warning of an
    origin value that no row names or of an origin whose structure is not known: those of
    `origin` when the record has `origin`, else those of its `turnOrigin`, whether or not the
    record holds results of tools; a warning drops the input event alone
    (claude-code-adapter.md › Records and events)."""
    if "origin" in record:
        return _machine_origin_of(record)
    return _turn_origin_of(record)


def _meta_without_event(record: dict[str, Any]) -> bool:
    """Whether a record is one with `isMeta` that gives no event: every such record but a
    record of the person of a machine origin, by `origin.kind` or by `turnOrigin`, which Claude
    Code marks with `isMeta` too and which wakes the agent all the same
    (claude-code-adapter.md › Records and events, metrics.md › Agent time)."""
    if not record.get("isMeta"):
        return False
    if record.get("type") != "user":
        return True
    return _origin_of(record)[0] is None


def _input_of(record: dict[str, Any], agent: str, invocation: str) -> _Input:
    """The input event that a record of the person without a result of a tool and without a
    machine origin gives: a prompt of an event of interactive or unknown invocation, the
    notification of a scripted input or of the input that the starting agent gives to a
    subagent, or the interruption of the person, which replaces the prompt. The caller has
    taken the machine origins and the warning of an origin that no row names or whose structure
    is not known (`_origin_of`) (claude-code-adapter.md › Records and events)."""
    native = _uuid_of(record)
    interrupted = _interrupted(record)
    if "origin" not in record:
        text = _text_of(record)
        stripped = text.lstrip() if text is not None else ""
        if stripped.startswith(NOTIFICATION_TAG):
            return _Input("notification", "task_notification", native)
        if stripped.startswith(NO_ORIGIN_TAGS):
            return _Input(None, None, native)
    if agent:
        return _Input("notification", "parent", native)
    if interrupted:
        return _Input("interruption", None, native)
    return _prompt_of(invocation, native)


def _prompt_of(invocation: str, native: str | None) -> _Input:
    """The prompt of the person, or the notification of a scripted input in an event whose
    invocation is neither interactive nor unknown (event-schema.md › Keys and invariants)."""
    if invocation in ("interactive", "unknown"):
        return _Input("prompt", None, native)
    return _Input("notification", "scripted", native)


def _queued_of(record: dict[str, Any]) -> bool:
    """Whether a queue-operation record gives a message in the queue: an enqueue whose content
    is a text — one string, or the joined texts of its `text` blocks — that, after leading
    spaces, does not start with `<` (claude-code-adapter.md › Records and events)."""
    if record.get("operation") != "enqueue":
        return False
    text = _content_text(record.get("content"))
    return text is not None and not text.lstrip().startswith("<")


def _warn_unknown_invocation(
    record: dict[str, Any], seen: set[str], warnings: list[dict]
) -> None:
    """The warning of an entrypoint value of a record that no invocation gives, once per value
    (claude-code-adapter.md › Session fields)."""
    warning = invocation_of(record)[1]
    if warning is not None and warning["values"]["value"] not in seen:
        seen.add(warning["values"]["value"])
        warnings.append(warning)


def _agent_id(row: SessionRecord, record: dict[str, Any]) -> str | None:
    """The agent that the event belongs to: the agent that the record names, or the agent of the
    file that holds it, or the session for the main agent."""
    agent_id = record.get("agentId")
    if isinstance(agent_id, str) and agent_id:
        return agent_id
    if row.agent:
        return row.agent
    session_id = record.get("sessionId")
    return session_id if isinstance(session_id, str) and session_id else None


def _instant_of(record: dict[str, Any]) -> str | None:
    """The instant of a record as the event stores it, or None when the record gives none or
    gives a text that is not an instant with an offset."""
    instant = record.get("timestamp")
    if not isinstance(instant, str) or not instant:
        return None
    try:
        return format_instant(parse_instant(instant))
    except (ValueError, OverflowError):
        return None

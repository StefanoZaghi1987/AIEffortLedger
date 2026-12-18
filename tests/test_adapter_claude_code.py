"""Tests of the `claude_code` adapter: the folders of native logs of its agent tools, the
sessions of a folder of native logs, the reading of the files of a session, the invocation
that each entrypoint of a record gives, the forked sessions of a reading, and the retention
that the settings files of Claude Code give each of its agent tools."""

import ast
import io
import json
import os
import platform
import unittest
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path, PurePosixPath, PureWindowsPath
from unittest import mock

import support
from ai_effort_ledger import adapters
from ai_effort_ledger.adapters import claude_code
from ai_effort_ledger.adapters.claude_code import size, subagents
from ai_effort_ledger.cli.output import Outcome, emit

_HOME = Path("/home/person")
_INSTANT = "2026-03-01T09:15:00.000Z"
_UUID = "3f1c0000-0000-4000-8000-000000000001"
_SETTLE = 14400
_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "claude_code"
_RESPONSE_SESSION = "33333333-3333-5333-9333-333333333333"
_TOOL_USE_SESSION = "88888888-8888-5888-9888-888888888888"
_MOMENT = "2026-03-01T12:00"
_MARKERS = [
    ("absent_tokens", "duskmeadow"),
    ("advisor", "quillmarsh"),
    ("agent_text_result", "wrenlow"),
    ("cache_write_5m", "corrlight"),
    ("categories", "kelpward"),
    ("empty_message_id", "sablefen"),
    ("missing_message", "thornwick"),
    ("model_angle", "gorsevale"),
    ("question_tools", "inkwold"),
    ("queue_blocks", "galewick"),
    ("queue_two", "mosswell"),
    ("requests_price", "emberlot"),
    ("resumed", "nettlefold"),
    ("response_lines", "fennwick"),
    ("server_mcp", "jerquay"),
    ("size_counters", "marlford"),
    ("tool_result", "loomfeather"),
    ("tool_use", "hollowbrook"),
]
_PERSON_MARKERS = [
    ("prompt", "bramblewick"),
    ("decisions", "wexholm"),
    ("interruption", "quinmere"),
    ("interruption_blocks", "dovengate"),
    ("interruption_image", "thistleburn"),
    ("interrupted_records", "ellersmoor"),
    ("meta_records", "ilverton"),
    ("no_event_types", "ombervale"),
    ("notifications", "ferndean"),
    ("notification_with_results", "trelver"),
    ("origin_unknown", "pelmworth"),
    ("parent_input", "netherby"),
    ("prompt_no_uuid", "terswell"),
    ("permission_other", "brantmere"),
    ("permission_person", "harrowdene"),
    ("permission_rule", "sterley"),
    ("permission_two", "ostlewick"),
    ("prompt_headless", "calderbank"),
    ("prompt_no_origin", "skirbeck"),
    ("prompt_no_origin_blocks", "hallowfield"),
    ("queue_tag", "tarnhold"),
    ("unknown_structure", "crowsend"),
    ("question_permission", "quarrowby"),
    ("turn_origin", "vantersley"),
]
_FORK_PROMPT = "3f1c0000-0000-4000-8000-000000000501"
_FORK_OWN = "3f1c0000-0000-4000-8000-000000000504"
_TWO_FOLDERS_OLD = "3f1c0000-0000-4000-8000-000000000541"
_TWO_FOLDERS_NEW = "3f1c0000-0000-4000-8000-000000000542"
_BEFORE = "2026-03-01T09:00:00.000Z"
_BETWEEN = "2026-03-01T09:16:00.000Z"
_LAST_SHARED = "2026-03-01T09:17:00.000Z"
_AFTER = "2026-03-01T09:18:00.000Z"


def _fixture_records(name: str, agent: str = "") -> list[adapters.SessionRecord]:
    """The records of a fixture as the rows of one file of the session, of the main agent
    unless another agent names the file."""
    lines = (_FIXTURES / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
    return [adapters.SessionRecord(agent, 0, number, json.loads(line))
            for number, line in enumerate(lines, start=1) if line.strip()]


def _mapped(name: str) -> tuple[list[dict], list[dict]]:
    """The events and warnings that the mapping of one fixture gives."""
    return claude_code.map_session(_fixture_records(name), "claude-code", "machine-one")


def _of_kind(events: list[dict], kind: str) -> list[dict]:
    """The events of one kind, in the order that the mapping wrote them."""
    return [event for event in events if event["kind"] == kind]


def _counters_of(events: list[dict], call_id: str) -> dict[str, object]:
    """The size counters that the event of one use of a tool holds, without the counter fields
    that it does not hold."""
    calls = {call["call_id"]: call for call in _of_kind(events, "tool_call")}
    call = calls[call_id]
    return {key: call[key] for key in
            ("lines_added", "lines_removed", "file_ext", "size_basis") if key in call}


def _no_owner(session_id: str, native_id: str) -> tuple[str, str] | None:
    """The lookup of a native identifier that names no session in the store."""
    return None


def _places(warnings: list[dict]) -> list[tuple[str, int]]:
    """The file and the line of each warning about a record that is not a valid record."""
    return [(warning["values"]["file"], warning["values"]["line"])
            for warning in warnings if warning["code"] == "invalid_record"]


def _read_session(
    main: list[dict], subagents: dict[str, list[dict]]
) -> adapters.ReadResult:
    """The result of reading one session of identifier `session-1`: the helper writes its
    files into a folder of native logs and settles them before the reading."""
    adapter = claude_code.ClaudeCodeAdapter()
    moment = support.utc(_MOMENT)
    context = adapters.ReadContext("machine-one", moment, _SETTLE, _no_owner)
    with support.TemporaryFolder() as folder:
        projects = folder / "projects"
        projects.mkdir()
        support.write_session(projects, "session-1", main, subagents, folder / "work")
        sessions = adapter.sessions("claude-code", projects)
        past = moment.timestamp() - _SETTLE
        for session in sessions:
            for path in [session.main, *session.subagents.values()]:
                if path is not None:
                    os.utime(path, (past, past))
        return adapter.read_sessions(sessions, context)


def _read_lines(
    main: Sequence[str | dict], subagents: Mapping[str, Sequence[str | dict]]
) -> tuple[adapters.ReadResult, dict[str, str]]:
    """The result of reading one session of identifier `session-1` whose files the helper
    writes by hand, line by line: a text is a line as it stands, a record is a line of JSON
    with the session and the cwd. The files are settled before the reading; the second value
    names the path of each file by its agent, `""` for the main agent."""
    adapter = claude_code.ClaudeCodeAdapter()
    moment = support.utc(_MOMENT)
    context = adapters.ReadContext("machine-one", moment, _SETTLE, _no_owner)
    with support.TemporaryFolder() as folder:
        launch = folder / "projects" / support.LAUNCH_FOLDER
        paths = {"": launch / "session-1.jsonl"}
        paths.update((name, launch / "session-1" / "subagents" / f"agent-{name}.jsonl")
                     for name in subagents)
        past = moment.timestamp() - _SETTLE
        for agent, lines in [("", main), *subagents.items()]:
            written = [line if isinstance(line, str) else json.dumps(
                dict(line, sessionId="session-1", cwd=str(folder / "work"))) for line in lines]
            paths[agent].parent.mkdir(parents=True, exist_ok=True)
            paths[agent].write_text("".join(line + "\n" for line in written), encoding="utf-8")
            os.utime(paths[agent], (past, past))
        sessions = adapter.sessions("claude-code", folder / "projects")
        result = adapter.read_sessions(sessions, context)
    return result, {agent: str(path) for agent, path in paths.items()}


def _invalid_warnings(warnings: list[dict]) -> list[tuple[str, str, int]]:
    """The code, the file, and the line or the count of each warning about the records of a
    file that give no event."""
    return [(warning["code"], warning["values"]["file"],
             warning["values"].get("line", warning["values"].get("count")))
            for warning in warnings
            if warning["code"] in ("invalid_record", "invalid_records_summary")]


def _response_copies(
    main_usage: dict, agent_usage: dict, call_id: str, uuid_value: str, message_id: str
) -> tuple[dict, dict]:
    """The last line of a response in the file of the main agent, written while the response
    streamed, without a stop reason, and its copy in the file of the forked agent
    `acompact-5e1f`, complete, with the agent of that file: the line asks for one use of a
    tool, and the two copies hold the given usages."""
    main_line = support.tool_use(
        "Read", call_id, {"file_path": "invented.txt"}, _INSTANT, uuid_value, message_id)
    main_line["message"]["stop_reason"] = None
    main_line["message"]["usage"] = main_usage
    agent_line = dict(main_line, agentId="acompact-5e1f", isSidechain=True)
    agent_line["message"] = dict(main_line["message"], stop_reason="tool_use", usage=agent_usage)
    return main_line, agent_line


def _record_keys_of(node: ast.AST) -> set[str]:
    """The top-level keys of a record that one node of the code reads: the text constant of a
    `.get`, of an index, or of an `in` test on a name `record` or on an attribute `.record`."""

    def is_record(expression: ast.AST) -> bool:
        return (isinstance(expression, ast.Name) and expression.id == "record") or (
            isinstance(expression, ast.Attribute) and expression.attr == "record")

    def text(expression: ast.AST) -> str | None:
        if isinstance(expression, ast.Constant) and isinstance(expression.value, str):
            return expression.value
        return None

    key: str | None = None
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get" and is_record(node.func.value) and node.args):
        key = text(node.args[0])
    elif isinstance(node, ast.Subscript) and is_record(node.value):
        key = text(node.slice)
    elif (isinstance(node, ast.Compare) and len(node.ops) == 1
          and isinstance(node.ops[0], (ast.In, ast.NotIn)) and is_record(node.comparators[0])):
        key = text(node.left)
    return {key} if key is not None else set()


def _mapped_session(records: list[dict]) -> list[dict]:
    """The events that the mapping of the records of one session gives; the tests of the
    forks build the sessions of a reading out of these events."""
    rows = [adapters.SessionRecord("", 0, number, record)
            for number, record in enumerate(records, start=1)]
    events, _ = claude_code.map_session(rows, "claude-code", "machine-one")
    return events


def _forked_pair() -> tuple[list[dict], list[dict]]:
    """The records of a session and of the forked session that copied its first and its last
    record: the original holds a response of its own between the shared records, and the fork
    holds an input of its own after the last shared record."""
    origin = [
        support.prompt_record(
            "Invented text of the person with the vesperholt word.", _INSTANT, _FORK_PROMPT),
        support.output_record(
            "Invented response text.", _BETWEEN,
            "3f1c0000-0000-4000-8000-000000000502", "msg_origin_own"),
        support.output_record(
            "More invented response text.", _LAST_SHARED,
            "3f1c0000-0000-4000-8000-000000000503", "msg_fork_last"),
    ]
    fork = [
        support.prompt_record(
            "Invented text of the person with the vesperholt word.", _INSTANT, _FORK_PROMPT),
        support.output_record(
            "More invented response text.", _LAST_SHARED,
            "3f1c0000-0000-4000-8000-000000000503", "msg_fork_last"),
        support.prompt_record(
            "Invented input of the person with the cranmoor word.", _AFTER, _FORK_OWN),
    ]
    return origin, fork


def _server_record(call_id: str, uuid_value: str, message_id: str) -> dict:
    """A record of the agent whose content holds one use of a tool that the provider runs
    inside its response; the text is invented."""
    record = support.output_record("Invented provider text.", _INSTANT, uuid_value, message_id)
    record["message"]["content"].append({
        "type": "server_tool_use",
        "id": call_id,
        "name": "web_search",
        "input": {"query": "invented"},
    })
    return record


def _advisor_record(
    instant: str, uuid_value: str, message_id: str, iterations: list[object]
) -> dict:
    """A record of the agent whose usage holds the given items of `iterations`, beside the
    top-level counts of the response; the text is invented."""
    record = support.output_record("Invented advised text.", instant, uuid_value, message_id)
    record["message"]["usage"] = {"input_tokens": 3, "output_tokens": 2,
                                  "iterations": iterations}
    return record


def _advisor_item(**counts: object) -> dict:
    """An item of type `advisor_message` of the usage of a response, with an invented
    model unless the counts give another one or `model=None` leaves it out."""
    item: dict = {"type": "advisor_message", "model": "Invented-Advisor-Model"}
    item.update(counts)
    if item["model"] is None:
        del item["model"]
    return item


def _complete(rows: list[adapters.SessionRecord], settled: bool) -> tuple[list[dict], bool]:
    """What the pipeline of the reading keeps from the rows: the mapping, the link of the
    subagents, and the gate of completeness."""
    events, _ = claude_code.map_session(rows, "claude-code", "machine-one")
    claude_code.link_subagents(events, rows)
    return claude_code.complete_events(events, rows, settled)


_SYSTEM = platform.system()


_COPY_RECORDS = {
    1: ("prompt", "09:15"), 2: ("output", "09:16"), 3: ("prompt", "09:45"),
    4: ("prompt", "10:15"), 5: ("output", "10:16"), 11: ("prompt", "09:25"),
    12: ("output", "09:26"), 13: ("prompt", "09:55"), 14: ("prompt", "10:35"),
    15: ("output", "10:36"),
}
"""The records of the cases of one session identifier in two folders, by their number: each
an invented prompt or output with its own native identifier and its own instant."""


def _copy_record(number: int) -> dict:
    """The record of the given number of `_COPY_RECORDS`."""
    kind, clock = _COPY_RECORDS[number]
    instant = f"2026-03-01T{clock}:00.000Z"
    uuid_value = f"3f1c0000-0000-4000-8000-0000000012{number:02d}"
    if kind == "prompt":
        return support.prompt_record(f"Invented prompt {number}.", instant, uuid_value)
    return support.output_record(f"Invented output {number}.", instant, uuid_value,
                                 f"msg_copy_{number}")


def _copy_native(number: int) -> str:
    """The native identifier of the event of the record of the given number."""
    record = _copy_record(number)
    return record["message"]["id"] if record["type"] == "assistant" else record["uuid"]


def _no_uuid_prompt(entrypoint: str | None) -> dict:
    """A prompt without `uuid` at the instant of the record 4, so that the adapter makes its
    identifier; an entrypoint, or none, tells two such prompts apart by the invocation of
    their events."""
    record = support.prompt_record("Invented prompt without identifier.",
                                   "2026-03-01T10:15:00.000Z", "unused")
    del record["uuid"]
    if entrypoint is not None:
        record["entrypoint"] = entrypoint
    return record


def _response_lines(message_id: str, outputs: Sequence[int]) -> list[dict]:
    """The lines of one response of the model under one native identifier, one by content
    block a minute apart, each with its own `uuid` and its output tokens; the text is
    invented."""
    lines = []
    for number, tokens in enumerate(outputs):
        instant = f"2026-03-01T09:{20 + number:02d}:00.000Z"
        record = support.output_record(f"Invented block {number}.", instant,
                                       f"3f1c0000-0000-4000-8000-0000000013{number:02d}",
                                       message_id)
        record["message"]["usage"] = {"input_tokens": 3, "output_tokens": tokens}
        lines.append(record)
    return lines


def _edit_call_and_result() -> tuple[dict, dict]:
    """A use of `Edit` and the record of the person that holds its result with a patch: the
    two records of the case of a copy stopped between a call and its result; the texts are
    invented."""
    call = support.tool_use(
        "Edit", "toolu_invented_edit",
        {"file_path": "D:\\Work\\Product\\invented.py", "old_string": "alpha",
         "new_string": "beta"},
        "2026-03-01T09:20:00.000Z", "3f1c0000-0000-4000-8000-0000000014a1", "msg_copy_edit")
    result = support.tool_result_record(
        "toolu_invented_edit", "2026-03-01T09:20:05.000Z",
        "3f1c0000-0000-4000-8000-0000000014a2",
        {"structuredPatch": [{"lines": ["-alpha", "+beta"]}]})
    return call, result


def _write_copy(folder: Path, launch: str, records: list[dict],
                cwd: Path | None = None) -> Path:
    """Write one copy of the session `session-1` into a launch folder of a folder of native
    logs, settled at the moment of the tests, and give the launch folder. The records take
    the `cwd` given, or a working folder beside the folder of native logs; two copies of one
    session take the same, because a copy holds the same records."""
    support.write_session(folder, "session-1", records, {},
                          folder.parent / "work" if cwd is None else cwd,
                          launch_folder=launch)
    past = support.utc(_MOMENT).timestamp() - _SETTLE
    os.utime(folder / launch / "session-1.jsonl", (past, past))
    return folder / launch


def _exit_code(warnings: list[dict]) -> int:
    """The exit code that the command gives for an outcome that holds the warnings alone."""
    return emit(Outcome({}, warnings, [], False), "ingest", False, "en",
                io.StringIO(), io.StringIO())


def _pair_warning(code: str, first: Path, second: Path) -> dict:
    """The warning of one pair of copies of the session `session-1`."""
    return {"code": code,
            "values": {"session_id": "session-1", "first": str(first), "second": str(second)}}


def _write_settings(path: Path, values: dict[str, int]) -> Path:
    """Write one settings file of Claude Code, with the given values, into its folder."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(values), encoding="utf-8")
    return path


def _retention_of(
    tool: str,
    folder: Path,
    native_logs: Mapping[str, Sequence[str]] | None = None,
    project_folders: Iterable[str] = (),
    environ: Mapping[str, str] | None = None,
) -> adapters.Retention:
    """The retention that the settings files of a temporary folder give one agent tool: the
    adapter of the tests reads the managed file of the folder, so that no test reads the
    managed file of the machine that runs the tests."""
    return support.adapters_for_tests(folder).retention(
        tool, environ or {}, folder, _SYSTEM, native_logs or {}, project_folders)


class TestMarkerTables(unittest.TestCase):
    """The two tables of marker words of this module against the folder of fixtures: every
    fixture but `invalid_line`, which the tests of the reading open by name, is named in one
    of the tables, so a fixture added to the folder without its marker cannot skip the
    checks that the events of the mapping hold no text."""

    def test_tables_name_every_fixture_but_invalid_line(self) -> None:
        names = [name for name, _ in _MARKERS] + [name for name, _ in _PERSON_MARKERS]
        stems = [path.stem for path in _FIXTURES.glob("*.jsonl") if path.stem != "invalid_line"]
        self.assertEqual(sorted(names), sorted(stems))


class TestSurface(unittest.TestCase):
    """The surface of the adapters package and of the claude_code adapter."""

    def test_adapters_surface(self) -> None:
        self.assertEqual(sorted(adapters.__all__), [
            "ADAPTERS", "Adapter", "ClaudeCodeAdapter", "ENTRYPOINTS", "ReadContext",
            "ReadResult", "Retention", "SOURCE", "SessionFiles", "SessionRecord",
            "TOOL_CATEGORIES", "complete_events", "deduplicate", "event_identifiers",
            "link_subagents", "map_session", "read_file"])
        self.assertEqual(len(adapters.ADAPTERS), 1)
        self.assertIsInstance(adapters.ADAPTERS[0], claude_code.ClaudeCodeAdapter)

    def test_source_and_tools(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        self.assertEqual(adapter.source, "claude-code-jsonl")
        self.assertEqual(adapter.tools, ("claude-code", "claude-desktop"))

    def test_result_types(self) -> None:
        moment = support.utc("2026-03-01T12:00")
        context = adapters.ReadContext("machine-one", moment, _SETTLE, _no_owner)
        self.assertEqual(context, ("machine-one", moment, _SETTLE, _no_owner))
        self.assertEqual(
            adapters.ReadResult([], set(), [], set()), ([], set(), [], set(), ()))
        self.assertEqual(
            adapters.SessionFiles("claude-code", "session-1", Path("/logs"), None, {}),
            ("claude-code", "session-1", Path("/logs"), None, {}))
        self.assertEqual(
            adapters.Retention("cleanupPeriodDays", 30), ("cleanupPeriodDays", 30))


class TestDefaultFolders(unittest.TestCase):
    """The folders of native logs that each agent tool uses on each operating system, as pure
    paths of that system, built also when they do not exist."""

    def test_default_folders(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        found = adapter.default_folders({"CLAUDE_CONFIG_DIR": "/claude-config"}, _HOME, "Linux")
        self.assertEqual(found, {
            "claude-code": [PurePosixPath("/claude-config/projects")],
            "claude-desktop": []})
        found = adapter.default_folders({}, _HOME, "Linux")
        self.assertEqual(found, {
            "claude-code": [PurePosixPath("/home/person/.claude/projects")],
            "claude-desktop": []})
        found = adapter.default_folders(
            {"CLAUDE_CONFIG_DIR": r"C:\Config", "APPDATA": r"C:\Users\Person\AppData\Roaming"},
            Path(r"C:\Users\Person"), "Windows")
        self.assertIsInstance(found["claude-code"][0], PureWindowsPath)
        self.assertNotIsInstance(found["claude-code"][0], Path)
        self.assertEqual(found, {
            "claude-code": [PureWindowsPath(r"C:\Config\projects")],
            "claude-desktop": [PureWindowsPath(
                r"C:\Users\Person\AppData\Roaming\Claude\local-agent-mode-sessions")]})
        found = adapter.default_folders({}, Path(r"C:\Users\Person"), "Windows")
        self.assertEqual(found, {
            "claude-code": [PureWindowsPath(r"C:\Users\Person\.claude\projects")],
            "claude-desktop": [PureWindowsPath(
                r"C:\Users\Person\AppData\Roaming\Claude\local-agent-mode-sessions")]})

    def test_desktop_folder_on_macos(self) -> None:
        found = claude_code.ClaudeCodeAdapter().default_folders({}, _HOME, "Darwin")
        self.assertEqual(found, {
            "claude-code": [PurePosixPath("/home/person/.claude/projects")],
            "claude-desktop": [PurePosixPath(
                "/home/person/Library/Application Support/Claude/"
                "local-agent-mode-sessions")]})


class TestSessions(unittest.TestCase):
    """The sessions that a folder of native logs holds, and the search below the recorded
    folder of Claude Desktop."""

    def test_sessions_of_a_folder(self) -> None:
        """A folder of native logs holds one launch folder for each working folder of its
        sessions, and the sessions lie inside them: a `<session>.jsonl` file is the file of
        the main agent of a session, and `<session>/subagents/agent-<agent>.jsonl` the file
        of one subagent (claude-code-adapter.md › Native logs)."""
        record = support.prompt_record("Invented text.", _INSTANT, _UUID)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            launch = projects / support.LAUNCH_FOLDER
            support.write_session(
                projects, "session-1", [record],
                {"a1": [support.prompt_record("Invented for the agent.", _INSTANT, _UUID)]},
                folder / "work")
            support.write_session(projects, "session-2", [], {"b2": [record]}, folder / "work")
            (launch / "notes.txt").write_text("invented", encoding="utf-8")
            (launch / "plain").mkdir()
            (launch / "plain" / "keep.jsonl").write_text("invented", encoding="utf-8")
            found = claude_code.ClaudeCodeAdapter().sessions("claude-code", projects)
        self.assertEqual(found, [
            adapters.SessionFiles(
                "claude-code", "session-1", projects, launch / "session-1.jsonl",
                {"a1": launch / "session-1" / "subagents" / "agent-a1.jsonl"}),
            adapters.SessionFiles(
                "claude-code", "session-2", projects, None,
                {"b2": launch / "session-2" / "subagents" / "agent-b2.jsonl"}),
        ])

    def test_sessions_of_the_launch_folders_of_a_folder(self) -> None:
        """The sessions of a folder of native logs lie inside its launch folders, one for
        each working folder of a session: the adapter finds the sessions of every launch
        folder, a session with its subagent among them, in the order of their identifiers.
        A `.jsonl` file that lies directly in the folder of native logs is in no launch
        folder, so it is no session (claude-code-adapter.md › Native logs)."""
        record = support.prompt_record("Invented text.", _INSTANT, _UUID)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            support.write_session(projects, "session-1", [record], {"a1": [record]},
                                  folder / "work", launch_folder="D--Work-One")
            support.write_session(projects, "session-2", [record], {},
                                  folder / "work", launch_folder="D--Work-Two")
            (projects / "stray.jsonl").write_text("invented", encoding="utf-8")
            self.assertFalse((projects / "session-1.jsonl").exists())
            self.assertTrue(
                (projects / "D--Work-One" / "session-1" / "subagents"
                 / "agent-a1.jsonl").is_file())
            found = claude_code.ClaudeCodeAdapter().sessions("claude-code", projects)
        self.assertEqual(found, [
            adapters.SessionFiles(
                "claude-code", "session-1", projects,
                projects / "D--Work-One" / "session-1.jsonl",
                {"a1": projects / "D--Work-One" / "session-1" / "subagents"
                 / "agent-a1.jsonl"}),
            adapters.SessionFiles("claude-code", "session-2", projects,
                                  projects / "D--Work-Two" / "session-2.jsonl", {}),
        ])

    def test_sessions_of_a_missing_folder(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            found = adapter.sessions("claude-code", folder / "gone")
            desktop = adapter.sessions("claude-desktop", folder / "also-gone")
        self.assertEqual(found, [])
        self.assertEqual(desktop, [])

    def test_a_folder_lost_after_its_check_holds_no_session(self) -> None:
        """The agent tool can delete the folder of native logs while the walk holds it,
        between the check that found the folder and the listing of its entries — a window
        between two lines of the walk that no test can reach, so the listing raises the
        `FileNotFoundError` that the listing of the deleted folder raises: a folder that
        is not there holds no session, and the walk raises nothing
        (claude-code-adapter.md › Native logs)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            support.write_session(
                projects, "session-1",
                [support.prompt_record("Invented text of the session.", _INSTANT, _UUID)],
                {}, folder / "work")
            listing = Path.iterdir

            def vanishing(source, *arguments, **keywords):
                """The listing of every folder but the one that the agent tool deleted
                between the check and the listing."""
                if source == projects:
                    raise FileNotFoundError(2, "The system cannot find the path specified")
                return listing(source, *arguments, **keywords)

            with mock.patch.object(Path, "iterdir", vanishing):
                found = adapter.sessions("claude-code", projects)
        self.assertEqual(found, [])

    def test_a_session_lost_before_its_subagents_keeps_the_rest(self) -> None:
        """The agent tool can delete the folder of subagents of a session while the walk
        holds it, between the check that found it and the listing of its files — a window
        between two lines of the walk that no test can reach, so the listing raises the
        `FileNotFoundError` that the listing of the deleted folder raises: that session
        holds no subagent, the walk raises nothing, and the sessions that the rest of
        the folder holds are still found, the session of the lost subagents with its
        main file (claude-code-adapter.md › Native logs)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            record = support.prompt_record("Invented text of the session.", _INSTANT, _UUID)
            support.write_session(projects, "session-1", [record], {}, folder / "work")
            support.write_session(projects, "session-2", [record],
                                  {"b2": [record]}, folder / "work")
            subagents = (projects / support.LAUNCH_FOLDER / "session-2" / "subagents")
            listing = Path.glob

            def vanishing(source, *arguments, **keywords):
                """The listing of every folder but the one that the agent tool deleted
                between the check and the listing."""
                if source == subagents:
                    raise FileNotFoundError(2, "The system cannot find the path specified")
                return listing(source, *arguments, **keywords)

            with mock.patch.object(Path, "glob", vanishing):
                found = adapter.sessions("claude-code", projects)
        self.assertEqual(found, [
            adapters.SessionFiles("claude-code", "session-1", projects,
                                  support.session_file(projects, "session-1"), {}),
            adapters.SessionFiles("claude-code", "session-2", projects,
                                  support.session_file(projects, "session-2"), {}),
        ])

    def test_a_launch_folder_lost_before_its_listing_holds_none(self) -> None:
        """The agent tool can delete a launch folder while the walk holds it, between the
        listing of the folder of native logs that found it and its own listing — a window
        between two lines of the walk that no test can reach, so the listing raises the
        `FileNotFoundError` that the listing of the deleted folder raises: that launch
        folder holds no session, the walk raises nothing, and the sessions of the other
        launch folders are still found (claude-code-adapter.md › Native logs)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            record = support.prompt_record("Invented text of the session.", _INSTANT, _UUID)
            support.write_session(projects, "session-1", [record], {"a1": [record]},
                                  folder / "work", launch_folder="D--Work-One")
            support.write_session(projects, "session-2", [record], {},
                                  folder / "work", launch_folder="D--Work-Two")
            lost = projects / "D--Work-One"
            listing = Path.glob

            def vanishing(source, *arguments, **keywords):
                """The listing of every folder but the launch folder that the agent tool
                deleted between the listing of the folder of native logs and its own."""
                if source == lost:
                    raise FileNotFoundError(2, "The system cannot find the path specified")
                return listing(source, *arguments, **keywords)

            with mock.patch.object(Path, "glob", vanishing):
                found = adapter.sessions("claude-code", projects)
        self.assertEqual(found, [
            adapters.SessionFiles("claude-code", "session-2", projects,
                                  projects / "D--Work-Two" / "session-2.jsonl", {}),
        ])

    def test_desktop_folders_are_searched(self) -> None:
        record = support.prompt_record("Invented text.", _INSTANT, _UUID)
        with support.TemporaryFolder() as folder:
            recorded = folder / "Claude" / "local-agent-mode-sessions"
            first = recorded / "one" / ".claude" / "projects"
            second = recorded / "two" / "deep" / ".claude" / "projects"
            support.write_session(first, "session-1", [record], {}, folder / "work")
            support.write_session(second, "session-2", [], {"b2": [record]}, folder / "work")
            found = claude_code.ClaudeCodeAdapter().sessions("claude-desktop", recorded)
        self.assertEqual(found, [
            adapters.SessionFiles(
                "claude-desktop", "session-1", first,
                first / support.LAUNCH_FOLDER / "session-1.jsonl", {}),
            adapters.SessionFiles(
                "claude-desktop", "session-2", second, None,
                {"b2": second / support.LAUNCH_FOLDER / "session-2" / "subagents"
                 / "agent-b2.jsonl"}),
        ])


class TestReadFile(unittest.TestCase):
    """The reading of one file of a native log, line by line, with each line decoded on its
    own."""

    def test_invalid_json_line_warns(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "one.jsonl"
            lines = [
                json.dumps(support.prompt_record("Invented text.", _INSTANT, _UUID)),
                "this line is not JSON",
                json.dumps(support.prompt_record("More invented text.", _INSTANT, _UUID)),
            ]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual([number for number, _ in records], [1, 3])
        self.assertFalse(unread)
        self.assertEqual(
            warnings, [{"code": "invalid_record", "values": {"file": str(path), "line": 2}}])

    def test_invalid_utf8_line_is_invalid_record(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "two.jsonl"
            head = json.dumps(support.prompt_record("Invented text.", _INSTANT, _UUID))
            path.write_bytes(head.encode("utf-8") + b"\n" + b"a line \xff not UTF-8\n")
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual([number for number, _ in records], [1])
        self.assertFalse(unread)
        self.assertEqual(
            warnings, [{"code": "invalid_record", "values": {"file": str(path), "line": 2}}])

    def test_partial_last_line_is_not_read_without_warning(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "three.jsonl"
            first = json.dumps(support.prompt_record("Invented text.", _INSTANT, _UUID))
            second = json.dumps(support.prompt_record("More invented text.", _INSTANT, _UUID))
            path.write_text(first + "\n" + second, encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=False)
            self.assertEqual([number for number, _ in records], [1])
            self.assertTrue(unread)
            self.assertEqual(warnings, [])
            records, unread, warnings = claude_code.read_file(path, settled=True)
            self.assertEqual([number for number, _ in records], [1, 2])
            self.assertFalse(unread)
            self.assertEqual(warnings, [])

    def test_15_bad_lines_give_10_warnings_and_one_summary(self) -> None:
        """A file that holds more lines that give no record than the reading names warns its
        first 10 with the file and the line, and one warning names the count of all the bad
        lines of the file (claude-code-adapter.md › Native logs)."""
        with support.TemporaryFolder() as folder:
            path = folder / "many.jsonl"
            lines = [f"a line {number} that is not JSON" for number in range(1, 16)]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual(records, [])
        self.assertFalse(unread)
        self.assertEqual([warning["code"] for warning in warnings],
                         ["invalid_record"] * 10 + ["invalid_records_summary"])
        self.assertEqual([warning["values"] for warning in warnings[:10]],
                         [{"file": str(path), "line": number} for number in range(1, 11)])
        self.assertEqual(warnings[10], {"code": "invalid_records_summary",
                                        "values": {"file": str(path), "count": 15}})

    def test_the_summary_counts_only_the_lines_that_give_no_record(self) -> None:
        """A line that gives a record is no bad line: the count of the summary names the
        lines that give no record only, and the named lines keep their own numbers."""
        with support.TemporaryFolder() as folder:
            path = folder / "mixed.jsonl"
            good = json.dumps(support.prompt_record("Invented text.", _INSTANT, _UUID))
            lines = [good if number == 5 else f"a line {number} that is not JSON"
                     for number in range(1, 16)]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual([number for number, _ in records], [5])
        self.assertFalse(unread)
        self.assertEqual([warning["values"]["line"] for warning in warnings[:10]],
                         [1, 2, 3, 4, 6, 7, 8, 9, 10, 11])
        self.assertEqual(warnings[10], {"code": "invalid_records_summary",
                                        "values": {"file": str(path), "count": 14}})

    def test_10_bad_lines_need_no_summary(self) -> None:
        """A file whose lines all give no record warns each of the first 10 by name; one
        more bad line brings the summary with its count."""
        for total, codes in ((10, ["invalid_record"] * 10), (11, ["invalid_record"] * 10
                                                            + ["invalid_records_summary"])):
            with self.subTest(total=total), support.TemporaryFolder() as folder:
                path = folder / f"{total}.jsonl"
                lines = [f"a line {number} that is not JSON" for number in range(1, total + 1)]
                path.write_text("\n".join(lines) + "\n", encoding="utf-8")
                records, unread, warnings = claude_code.read_file(path, settled=True)
                self.assertEqual(records, [])
                self.assertFalse(unread)
                self.assertEqual([warning["code"] for warning in warnings], codes)
                if len(codes) == 11:
                    self.assertEqual(warnings[10]["values"],
                                     {"file": str(path), "count": 11})

    def test_a_break_less_last_bad_line_settled_crosses_the_cap(self) -> None:
        """A last line without a line break that gives no record crosses the cap of the named
        lines once the file is settled: the reading reads it, counts it among the bad lines
        of the file, and the summary names the count of all of them; while the file is not
        settled the line stays unread, the count stays at the named 10, and no summary
        fires (claude-code-adapter.md › Native logs)."""
        with support.TemporaryFolder() as folder:
            path = folder / "open.jsonl"
            lines = [f"a line {number} that is not JSON" for number in range(1, 11)]
            path.write_text("\n".join(lines) + "\n" + "a line 11 that is not JSON",
                            encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=True)
            self.assertEqual(records, [])
            self.assertFalse(unread)
            self.assertEqual([warning["code"] for warning in warnings],
                             ["invalid_record"] * 10 + ["invalid_records_summary"])
            self.assertEqual([warning["values"]["line"] for warning in warnings[:10]],
                             list(range(1, 11)))
            self.assertEqual(warnings[10]["values"], {"file": str(path), "count": 11})
            records, unread, warnings = claude_code.read_file(path, settled=False)
            self.assertEqual(records, [])
            self.assertTrue(unread)
            self.assertEqual([warning["code"] for warning in warnings],
                             ["invalid_record"] * 10)

    def test_unknown_record_type_warns_once_per_type_and_version(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "four.jsonl"
            unknown = support.prompt_record("Invented text.", _INSTANT, _UUID)
            unknown["type"] = "new-kind"
            again = support.prompt_record("More invented text.", _INSTANT, _UUID)
            again["type"] = "new-kind"
            other = support.prompt_record("And more invented text.", _INSTANT, _UUID)
            other["type"] = "new-kind"
            other["version"] = "9.9.9"
            known = support.prompt_record("Still invented text.", _INSTANT, _UUID)
            lines = [json.dumps(record) for record in (unknown, again, other, known)]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual(len(records), 4)
        self.assertFalse(unread)
        self.assertEqual(
            [warning["code"] for warning in warnings],
            ["unknown_record_type", "unknown_record_type"])
        self.assertEqual(
            [warning["values"] for warning in warnings],
            [{"type": "new-kind", "version": support.VERSION},
             {"type": "new-kind", "version": "9.9.9"}])


class TestReadSessions(unittest.TestCase):
    """The reading of whole sessions: the warnings of their files, and no event yet."""

    def test_read_sessions_gives_warnings_of_files(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        moment = support.utc("2026-03-01T12:00")
        context = adapters.ReadContext("machine-one", moment, _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            main = support.copy_fixture("invalid_line", projects, folder / "work")
            with main.open("ab") as stream:
                stream.write(b"a line still being written")
            whole = support.copy_fixture("prompt", projects, folder / "work")
            agent = main.parent / "invalid_line" / "subagents" / "agent-a1.jsonl"
            agent.parent.mkdir(parents=True)
            agent.write_text(main.read_text(encoding="utf-8"), encoding="utf-8")
            found = adapter.sessions("claude-code", projects)
            self.assertEqual(
                [session.session_id for session in found], ["invalid_line", "prompt"])
            for path in (main, agent, whole):
                os.utime(path, (moment.timestamp(), moment.timestamp()))
            fresh = adapter.read_sessions(found, context)
            self.assertEqual([event["kind"] for event in fresh.events],
                             ["prompt", "prompt"])
            self.assertEqual(fresh.held_back, {("claude-code", "invalid_line")})
            self.assertEqual(fresh.unknown_tools, set())
            self.assertEqual(_places(fresh.warnings), [(str(main), 2), (str(agent), 2)])
            past = moment.timestamp() - _SETTLE
            for path in (main, agent, whole):
                os.utime(path, (past, past))
            settled = adapter.read_sessions(found, context)
            self.assertEqual([event["kind"] for event in settled.events],
                             ["prompt", "prompt"])
            self.assertEqual(settled.held_back, set())
            self.assertEqual(_places(settled.warnings), [
                (str(main), 2), (str(main), 3), (str(agent), 2), (str(agent), 3)])

    def test_invalid_records_are_merged_by_line_and_capped_by_file(self) -> None:
        """The records of a file that give no event because the mapping finds them invalid
        count with the lines that give no record: the reading names the first 10 of the
        file and one warning counts all of them (claude-code-adapter.md › Native logs)."""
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

    def test_lines_that_are_not_json_are_capped_by_file_in_a_reading(self) -> None:
        """Twelve lines that are not JSON give, through the reading of the session, the first
        10 lines by name and one summary of 12."""
        result, paths = _read_lines([f"a line {number} that is not JSON"
                                     for number in range(1, 13)], {})
        self.assertEqual(_invalid_warnings(result.warnings),
                         [("invalid_record", paths[""], line) for line in range(1, 11)]
                         + [("invalid_records_summary", paths[""], 12)])

    def test_lines_and_records_without_an_instant_merge_in_their_order(self) -> None:
        """Six lines that are not JSON and six records without a valid instant, in either
        order and interleaved, give the first 10 lines of the file in their order and one
        summary of 12."""
        layouts = {
            "lines first": [number <= 6 for number in range(1, 13)],
            "records first": [number > 6 for number in range(1, 13)],
            "lines odd": [number % 2 == 1 for number in range(1, 13)],
            "records odd": [number % 2 == 0 for number in range(1, 13)],
        }
        for layout, not_json in layouts.items():
            with self.subTest(layout=layout):
                lines = [f"a line {number} that is not JSON" if bad else
                         {"type": "user", "uuid": f"n-{number}", "timestamp": "no instant",
                          "message": {"role": "user", "content": "Invented text."}}
                         for number, bad in enumerate(not_json, start=1)]
                result, paths = _read_lines(lines, {})
                self.assertEqual(
                    _invalid_warnings(result.warnings),
                    [("invalid_record", paths[""], line) for line in range(1, 11)]
                    + [("invalid_records_summary", paths[""], 12)])

    def test_the_cap_of_the_named_records_is_by_file(self) -> None:
        """Two files of a session with 8 invalid records each give 16 named records and no
        summary: the 10 named records are counted in each file, not in the session."""
        files = {agent: [f"a line {number} that is not JSON" if number % 2 else
                         {"type": "assistant", "message": "invented",
                          "uuid": f"{agent}-{number}", "timestamp": _INSTANT}
                         for number in range(1, 9)]
                 for agent in ("main", "a1")}
        result, paths = _read_lines(files["main"], {"a1": files["a1"]})
        self.assertEqual(_invalid_warnings(result.warnings),
                         [("invalid_record", paths[agent], line)
                          for agent in ("", "a1") for line in range(1, 9)])

    def test_a_file_gone_after_the_selection_warns_and_gives_no_event(self) -> None:
        """The agent tool can delete a file of a session between the selection that found
        the sessions and the reading of their files: a file that is gone is a file that is
        gone — the reading completes, gives no event from it, and warns once with the file
        (ingestion.md › Frequency names deletion a case that warns and completes)."""
        adapter = claude_code.ClaudeCodeAdapter()
        moment = support.utc(_MOMENT)
        context = adapters.ReadContext("machine-one", moment, _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            support.write_session(
                projects, "session-1",
                [support.prompt_record("Invented text of the kept session.", _INSTANT,
                                       _UUID)],
                {}, folder / "work")
            support.write_session(
                projects, "session-2",
                [support.prompt_record("Invented text of the gone session.", _INSTANT,
                                       _UUID)],
                {}, folder / "work")
            found = adapter.sessions("claude-code", projects)
            past = moment.timestamp() - _SETTLE
            for session in found:
                for path in [session.main, *session.subagents.values()]:
                    if path is not None:
                        os.utime(path, (past, past))
            gone = support.session_file(projects, "session-2")
            gone.unlink()
            result = adapter.read_sessions(found, context)
        self.assertEqual([event["session_id"] for event in result.events], ["session-1"])
        self.assertEqual([event["kind"] for event in result.events], ["prompt"])
        self.assertEqual(result.held_back, set())
        self.assertEqual(
            result.warnings,
            [{"code": "native_log_gone", "values": {"file": str(gone)}}])

    def _context(self) -> adapters.ReadContext:
        return adapters.ReadContext("machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)

    def test_two_launch_folders_with_the_same_events_give_one_event_by_key(self) -> None:
        """Two launch folders of one folder of native logs hold the same session identifier
        in copies that give the same events: the reading reads both, keeps one event by
        event key, and warns `ambiguous_session_folder` with the two launch folders; the
        figures are complete (ingestion.md › Adapters)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            first = _write_copy(projects, "launch-a", [_copy_record(n) for n in (1, 2, 3)])
            second = _write_copy(projects, "launch-b", [_copy_record(n) for n in (1, 2, 3)])
            result = adapter.read_sessions(
                adapter.sessions("claude-code", projects), self._context())
        self.assertEqual([event["native_id"] for event in result.events],
                         [_copy_native(n) for n in (1, 2, 3)])
        self.assertEqual(result.warnings,
                         [_pair_warning("ambiguous_session_folder", first, second)])
        self.assertEqual(result.copies, (0, 0, 0))
        self.assertEqual(_exit_code(result.warnings), 0)

    def test_copies_that_differ_keep_the_events_of_both(self) -> None:
        """Two copies of one session identifier, each with events that the other lacks: the
        reading keeps the events of both, in either order of the sessions given, and warns
        `session_copies_differ`, whose `first` is the copy given first; the figures are not
        complete."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            first = _write_copy(projects, "launch-a", [_copy_record(n) for n in (1, 2, 3)])
            second = _write_copy(projects, "launch-b",
                                 [_copy_record(n) for n in (11, 12, 13)])
            found = adapter.sessions("claude-code", projects)
            in_order = adapter.read_sessions(found, self._context())
            reversed_order = adapter.read_sessions(found[::-1], self._context())
        expected = sorted(_copy_native(n) for n in (1, 2, 3, 11, 12, 13))
        self.assertEqual(sorted(event["native_id"] for event in in_order.events), expected)
        self.assertEqual(sorted(event["native_id"] for event in reversed_order.events),
                         expected)
        self.assertEqual(in_order.warnings,
                         [_pair_warning("session_copies_differ", first, second)])
        self.assertEqual(reversed_order.warnings,
                         [_pair_warning("session_copies_differ", second, first)])
        self.assertEqual(in_order.copies, (0, 0, 0, 1, 1, 1))
        self.assertEqual(_exit_code(in_order.warnings), 3)

    def test_a_copy_that_holds_the_other_warns_nothing(self) -> None:
        """Two folders of native logs that the machine configuration records for one agent
        tool hold one session identifier, one copy with the events of the other and more:
        in either order the reading gives the events of both once and warns nothing."""
        adapter = claude_code.ClaudeCodeAdapter()
        older = support.prompt_record(
            "Invented text of the person with the rayfield word.",
            "2026-03-01T09:00:00.000Z", _TWO_FOLDERS_OLD)
        newer = support.prompt_record(
            "More invented text of the person.", "2026-03-01T09:05:00.000Z", _TWO_FOLDERS_NEW)
        with support.TemporaryFolder() as folder:
            live = folder / "live"
            stale = folder / "stale"
            _write_copy(live, support.LAUNCH_FOLDER, [older, newer])
            _write_copy(stale, support.LAUNCH_FOLDER, [dict(older)])
            live_first = adapter.read_sessions(
                adapter.sessions("claude-code", live)
                + adapter.sessions("claude-code", stale), self._context())
            stale_first = adapter.read_sessions(
                adapter.sessions("claude-code", stale)
                + adapter.sessions("claude-code", live), self._context())
        self.assertEqual([event["native_id"] for event in live_first.events],
                         [_TWO_FOLDERS_OLD, _TWO_FOLDERS_NEW])
        self.assertEqual([event["native_id"] for event in stale_first.events],
                         [_TWO_FOLDERS_OLD, _TWO_FOLDERS_NEW])
        self.assertEqual(stale_first.copies, (0, 1))
        self.assertEqual(live_first.warnings, [])
        self.assertEqual(stale_first.warnings, [])

    def test_the_names_of_the_launch_folders_decide_nothing(self) -> None:
        """A copy with three events and a copy with those and two more give the five events
        and no warning, whichever copy comes first."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            _write_copy(projects, "launch-a", [_copy_record(n) for n in (1, 2, 3)])
            _write_copy(projects, "launch-b", [_copy_record(n) for n in (1, 2, 3, 4, 5)])
            found = adapter.sessions("claude-code", projects)
            results = [adapter.read_sessions(found, self._context()),
                       adapter.read_sessions(found[::-1], self._context())]
        for result in results:
            self.assertEqual(sorted(event["native_id"] for event in result.events),
                             sorted(_copy_native(n) for n in (1, 2, 3, 4, 5)))
            self.assertEqual(result.warnings, [])

    def test_two_projects_folders_of_claude_desktop_are_two_folders(self) -> None:
        """Two `.claude/projects/` folders below one recorded folder of Claude Desktop hold
        the same session identifier in two copies of the same records: one event by key, and
        `ambiguous_session_folder` names the two `.claude/projects/` folders."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            recorded = folder / "recorded"
            one = recorded / "one" / ".claude" / "projects"
            two = recorded / "two" / ".claude" / "projects"
            for projects in (one, two):
                _write_copy(projects, support.LAUNCH_FOLDER,
                            [_copy_record(n) for n in (1, 2, 3)], cwd=folder / "work")
            result = adapter.read_sessions(
                adapter.sessions("claude-desktop", recorded), self._context())
        self.assertEqual([event["native_id"] for event in result.events],
                         [_copy_native(n) for n in (1, 2, 3)])
        self.assertEqual(result.warnings,
                         [_pair_warning("ambiguous_session_folder", one, two)])

    def test_a_made_identifier_after_the_difference_can_count_twice(self) -> None:
        """The limit of the made identifiers: a prompt S without native identifier comes
        after the copies differ, at a position among the prompts of its instant that differs
        between the copies, and a prompt W without native identifier stands before it in
        the second copy alone. The adapter makes the identifier of S end in `:0` in the first
        copy and in `:1` in the second, and that of W end in `:0`: one event by key keeps S
        twice and W never. The pair differs, so `session_copies_differ` names it and the
        figures are not complete (exit code 3)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            first = _write_copy(projects, "launch-a",
                                [_copy_record(n) for n in (1, 2, 3, 14, 15)]
                                + [_no_uuid_prompt("cli")])
            second = _write_copy(projects, "launch-b",
                                 [_copy_record(n) for n in (1, 2, 3, 4, 5)]
                                 + [_no_uuid_prompt(None), _no_uuid_prompt("cli")])
            result = adapter.read_sessions(
                adapter.sessions("claude-code", projects), self._context())
        self.assertEqual(len(result.events), 9)
        made = [event for event in result.events if "native_id" not in event]
        self.assertEqual([(event["event_uid"][-2:], event["invocation"]) for event in made],
                         [(":0", "interactive"), (":1", "interactive")])
        self.assertEqual(result.warnings,
                         [_pair_warning("session_copies_differ", first, second)])
        self.assertEqual(_exit_code(result.warnings), 3)

    def test_two_events_under_one_made_identifier_make_the_copies_differ(self) -> None:
        """Two copies with the same event keys, whose prompt without native identifier is S
        in one copy and W in the other under one made identifier, differ: the warning is
        `session_copies_differ`, never `ambiguous_session_folder`, and the figures are not
        complete."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            first = _write_copy(projects, "launch-a",
                                [_copy_record(n) for n in (1, 2, 3)] + [_no_uuid_prompt("cli")])
            second = _write_copy(projects, "launch-b",
                                 [_copy_record(n) for n in (1, 2, 3)]
                                 + [_no_uuid_prompt(None)])
            result = adapter.read_sessions(
                adapter.sessions("claude-code", projects), self._context())
        self.assertEqual(len(result.events), 4)
        self.assertEqual([event["invocation"] for event in result.events
                          if "native_id" not in event], ["interactive"])
        self.assertEqual(result.warnings,
                         [_pair_warning("session_copies_differ", first, second)])
        self.assertEqual(_exit_code(result.warnings), 3)

    def test_three_copies_give_one_warning_by_pair(self) -> None:
        """Three launch folders that hold one session identifier in copies that give the
        same events: one event by key, and one warning by pair of copies, in the order of the
        copies."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            launches = [_write_copy(projects, name, [_copy_record(n) for n in (1, 2, 3)])
                        for name in ("launch-a", "launch-b", "launch-c")]
            result = adapter.read_sessions(
                adapter.sessions("claude-code", projects), self._context())
        self.assertEqual(len(result.events), 3)
        a, b, c = launches
        self.assertEqual(result.warnings, [
            _pair_warning("ambiguous_session_folder", a, b),
            _pair_warning("ambiguous_session_folder", a, c),
            _pair_warning("ambiguous_session_folder", b, c)])

    def test_a_copy_stopped_in_a_response_gives_place_to_the_whole_copy(self) -> None:
        """A copy stopped after the first line of a response of two lines, and a later copy
        with the whole response and a later prompt: in either order the response is the event
        of the copy with more lines of it, with the output tokens of the whole response, and
        the pair warns nothing: the stopped copy is behind the other, as a copy that holds
        fewer events is (ingestion.md › Adapters)."""
        adapter = claude_code.ClaudeCodeAdapter()
        stopped = [_copy_record(1)] + _response_lines("msg_copy_streamed", (5,))
        later = ([_copy_record(1)] + _response_lines("msg_copy_streamed", (5, 50))
                 + [_copy_record(3)])
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            _write_copy(projects, "launch-a", stopped)
            _write_copy(projects, "launch-b", later)
            found = adapter.sessions("claude-code", projects)
            results = [adapter.read_sessions(found, self._context()),
                       adapter.read_sessions(found[::-1], self._context())]
        for result in results:
            self.assertEqual([event["tokens"] for event in result.events
                              if event["native_id"] == "msg_copy_streamed"],
                             [{"input": 3, "output": 50}])
            self.assertEqual(len(result.events), 3)
            self.assertEqual(result.warnings, [])
            self.assertEqual(_exit_code(result.warnings), 0)
        self.assertEqual(results[0].copies, (0, 1, 1))
        self.assertEqual(results[1].copies, (0, 0, 0))

    def test_a_whole_response_beside_its_stopped_copy_warns_nothing(self) -> None:
        """The stopped copy and a later copy that ends after the whole response give the same
        event keys and two events under the key of the response: the pair is not one that
        gives the same events, and the stopped copy is behind the other, so it warns
        nothing, as the pair of the test before."""
        adapter = claude_code.ClaudeCodeAdapter()
        stopped = [_copy_record(1)] + _response_lines("msg_copy_streamed", (5,))
        later = [_copy_record(1)] + _response_lines("msg_copy_streamed", (5, 50))
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            _write_copy(projects, "launch-a", stopped)
            _write_copy(projects, "launch-b", later)
            found = adapter.sessions("claude-code", projects)
            results = [adapter.read_sessions(found, self._context()),
                       adapter.read_sessions(found[::-1], self._context())]
        for result in results:
            self.assertEqual([event["tokens"] for event in result.events
                              if event["native_id"] == "msg_copy_streamed"],
                             [{"input": 3, "output": 50}])
            self.assertEqual(result.warnings, [])
            self.assertEqual(_exit_code(result.warnings), 0)

    def test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other(self) -> None:
        """A copy that holds a use of a tool of the edit category without its result, and a
        copy with the result: the call is the event of the copy with the result, which holds
        more records of it, with its size counters, in either order, and the pair warns
        nothing."""
        adapter = claude_code.ClaudeCodeAdapter()
        call, result = _edit_call_and_result()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            _write_copy(projects, "launch-a", [call])
            _write_copy(projects, "launch-b", [call, result])
            found = adapter.sessions("claude-code", projects)
            results = [adapter.read_sessions(found, self._context()),
                       adapter.read_sessions(found[::-1], self._context())]
        for result_of in results:
            calls = [event for event in result_of.events if event["kind"] == "tool_call"]
            self.assertEqual(len(calls), 1)
            self.assertEqual({name: calls[0].get(name) for name in (
                "lines_added", "lines_removed", "size_basis", "file_ext")},
                {"lines_added": 1, "lines_removed": 1, "size_basis": "patch",
                 "file_ext": "py"})
            self.assertEqual(result_of.warnings, [])
            self.assertEqual(_exit_code(result_of.warnings), 0)

    def test_two_different_events_with_the_same_records_make_the_copies_differ(self) -> None:
        """Two copies with the same event keys whose response has one line in each and two
        different outputs: no count of records tells the copies apart, so the pair differs:
        `session_copies_differ`, and the figures are not complete (exit code 3)."""
        adapter = claude_code.ClaudeCodeAdapter()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            first = _write_copy(projects, "launch-a",
                                [_copy_record(1), *_response_lines("msg_copy_one", (5,)),
                                 _copy_record(3)])
            second = _write_copy(projects, "launch-b",
                                 [_copy_record(1), *_response_lines("msg_copy_one", (50,)),
                                  _copy_record(3)])
            found = adapter.sessions("claude-code", projects)
            results = [adapter.read_sessions(found, self._context()),
                       adapter.read_sessions(found[::-1], self._context())]
        for result, (one, other) in zip(results, ((first, second), (second, first))):
            self.assertEqual(result.warnings,
                             [_pair_warning("session_copies_differ", one, other)])
            self.assertEqual(_exit_code(result.warnings), 3)


class TestRecordsWithoutInstant(unittest.TestCase):
    """The records that give no event need no instant; an unknown type warns once."""

    def test_reading_warns_once_for_unknown_type_and_never_for_known_no_event_type(
        self
    ) -> None:
        unknown = {"type": "invented-record-type", "version": support.VERSION}
        mode = {"type": "permission-mode", "sessionId": "session-1"}
        result = _read_session([unknown, mode], {})
        self.assertEqual(result.events, [])
        self.assertEqual([w["code"] for w in result.warnings], ["unknown_record_type"])


class TestEntrypoints(unittest.TestCase):
    """The invocation that each value of the entrypoint of a record gives."""

    def test_entrypoints(self) -> None:
        self.assertEqual(claude_code.ENTRYPOINTS, {
            "cli": "interactive",
            "local-agent": "interactive",
            "sdk-cli": "headless",
            "sdk-ts": "headless",
            "sdk-py": "headless",
        })
        of = claude_code.invocation_of
        self.assertEqual(of({"entrypoint": "cli"}), ("interactive", None))
        self.assertEqual(of({"entrypoint": "local-agent"}), ("interactive", None))
        self.assertEqual(of({"entrypoint": "sdk-cli"}), ("headless", None))
        self.assertEqual(of({"entrypoint": "sdk-ts"}), ("headless", None))
        self.assertEqual(of({"entrypoint": "sdk-py"}), ("headless", None))
        self.assertEqual(
            of({"entrypoint": "x-new"}),
            ("unknown", {"code": "unknown_entrypoint", "values": {"value": "x-new"}}))
        self.assertEqual(of({}), ("unknown", None))


class TestMapping(unittest.TestCase):
    """The mapping of the records of the agent to events, one test for each row of the table of
    records and of the tables of token categories, and price factors, from its fixture."""

    def test_response_on_three_lines_is_one_agent_output(self) -> None:
        events, warnings = _mapped("response_lines")
        self.assertEqual(warnings, [])
        outputs = _of_kind(events, "agent_output")
        self.assertEqual(len(outputs), 1)
        out = outputs[0]
        self.assertEqual(out["native_id"], "msg_response_01")
        self.assertEqual(out["event_uid"], "msg_response_01")
        self.assertEqual(out["tokens"], {"input": 30, "output": 20, "cache_read": 7,
                                         "cache_write_5m": 3, "cache_write_1h": 2})
        self.assertEqual(out["timestamp"], "2026-11-19T09:00:00.300Z")
        self.assertEqual(out["source"], "claude-code-jsonl")
        self.assertEqual(out["source_format"], support.VERSION)
        self.assertEqual(out["session_id"], _RESPONSE_SESSION)
        self.assertEqual(out["actor"], "agent")
        self.assertEqual(out["invocation"], "interactive")
        self.assertEqual(out["agent_id"], _RESPONSE_SESSION)
        self.assertEqual(out["machine"], "machine-one")
        self.assertEqual(out["tool"], "claude-code")
        self.assertEqual(len(events), 1)

    def test_cache_write_5m_without_cache_creation(self) -> None:
        events, _ = _mapped("cache_write_5m")
        out = _of_kind(events, "agent_output")[0]
        self.assertEqual(out["tokens"], {"input": 5, "output": 6, "cache_write_5m": 100})
        self.assertNotIn("cache_write_1h", out["tokens"])

    def test_cache_write_5m_fallback_takes_the_response_write_1h(self) -> None:
        first = support.output_record("First invented word.", _INSTANT, _UUID, "msg_mixed_01")
        first["message"]["usage"] = {"cache_creation": {"ephemeral_1h_input_tokens": 9}}
        second = support.output_record("Second invented word.", _INSTANT, _UUID, "msg_mixed_01")
        second["message"]["usage"] = {"cache_creation_input_tokens": 14}
        rows = [adapters.SessionRecord("", 0, 1, first),
                adapters.SessionRecord("", 0, 2, second)]
        events, _ = claude_code.map_session(rows, "claude-code", "machine-one")
        out = _of_kind(events, "agent_output")[0]
        self.assertEqual(out["tokens"], {"cache_write_1h": 9, "cache_write_5m": 5})

    def test_absent_token_key_is_absent(self) -> None:
        events, _ = _mapped("absent_tokens")
        out = _of_kind(events, "agent_output")[0]
        self.assertEqual(out["tokens"], {"input": 5, "output": 6})
        self.assertNotIn("cache_read", out["tokens"])
        self.assertNotIn("cache_write_5m", out["tokens"])
        self.assertNotIn("cache_write_1h", out["tokens"])
        self.assertNotIn("requests", out)
        self.assertNotIn("price_factors", out)

    def test_requests_and_price_factors(self) -> None:
        events, warnings = _mapped("requests_price")
        self.assertEqual(warnings, [])
        out = _of_kind(events, "agent_output")[0]
        self.assertEqual(len(_of_kind(events, "agent_output")), 1)
        self.assertEqual(out["requests"], {"web_search": 2})
        self.assertEqual(out["price_factors"], {"speed": "high", "service_tier": "standard"})
        self.assertEqual(out["tokens"], {"input": 12, "output": 6})

    def test_advisor_items_give_their_own_agent_outputs(self) -> None:
        # the usage of the advisor is in no top-level count: each advisor_message item gives
        # its own agent_output with its model and its tokens, the largest value of each
        # category over the lines for each position, and the timestamp of the response
        events, warnings = _mapped("advisor")
        self.assertEqual(warnings, [])
        outputs = {out["event_uid"]: out for out in _of_kind(events, "agent_output")}
        self.assertEqual(sorted(outputs), ["msg_advisor_01", "msg_advisor_01:advisor:0",
                                           "msg_advisor_01:advisor:1"])
        response = outputs["msg_advisor_01"]
        self.assertEqual(response["model"], "Invented-Model")
        self.assertEqual(response["tokens"], {"input": 10, "output": 12, "cache_read": 100})
        first = outputs["msg_advisor_01:advisor:0"]
        self.assertEqual(first["native_id"], "msg_advisor_01:advisor:0")
        self.assertEqual(first["model"], "Invented-Advisor-Model")
        self.assertEqual(first["tokens"], {"input": 200, "output": 40, "cache_read": 50,
                                           "cache_write_5m": 0, "cache_write_1h": 0})
        second = outputs["msg_advisor_01:advisor:1"]
        self.assertEqual(second["native_id"], "msg_advisor_01:advisor:1")
        self.assertEqual(second["tokens"], {"input": 300, "output": 20, "cache_read": 0,
                                            "cache_write_5m": 6})
        for advisor in (first, second):
            self.assertEqual(advisor["timestamp"], "2026-11-19T11:00:00.300Z")
            self.assertEqual(advisor["timestamp"], response["timestamp"])
            for field in ("session_id", "agent_id", "invocation", "tool", "machine", "cwd",
                          "branch", "source", "source_format", "actor"):
                self.assertEqual(advisor[field], response[field], field)
            for field in ("requests", "price_factors", "token_parts"):
                self.assertNotIn(field, advisor)
        calls = _of_kind(events, "tool_call")
        self.assertEqual([(call["tool_name"], call["tool_category"]) for call in calls],
                         [("advisor", "other")])

    def test_thinking_tokens_are_a_part_of_the_output(self) -> None:
        # the largest thinking count over the lines is the token part output > thinking
        events, _ = _mapped("advisor")
        response = [out for out in _of_kind(events, "agent_output")
                    if out["event_uid"] == "msg_advisor_01"][0]
        self.assertEqual(response["token_parts"], {"output": {"thinking": 3}})
        self.assertEqual(response["schema_version"], 2)

    def test_each_event_takes_its_lowest_schema_version(self) -> None:
        # an agent output with token parts takes 2, every other event 1, its advisor outputs too
        mapped, _ = _mapped("advisor")
        with_parts = [event for event in _of_kind(mapped, "agent_output")
                      if "token_parts" in event]
        self.assertEqual({event["schema_version"] for event in with_parts}, {2})
        self.assertEqual(
            {event["schema_version"] for event in mapped if "token_parts" not in event}, {1})

    def test_thinking_count_of_zero_is_not_written(self) -> None:
        record = support.output_record("Invented text.", _INSTANT, _UUID, "msg_think_01")
        record["message"]["usage"] = {"output_tokens": 4,
                                      "output_tokens_details": {"thinking_tokens": 0}}
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual(warnings, [])
        self.assertNotIn("token_parts", events[0])
        self.assertEqual(events[0]["tokens"], {"output": 4})

    def test_price_factor_of_empty_text_is_not_written(self) -> None:
        # the advisor fixture gives inference_geo as empty text on both lines
        events, _ = _mapped("advisor")
        response = [out for out in _of_kind(events, "agent_output")
                    if out["event_uid"] == "msg_advisor_01"][0]
        self.assertEqual(response["price_factors"], {"service_tier": "standard"})
        first = support.output_record("First invented word.", _INSTANT, _UUID, "msg_geo_01")
        first["message"]["usage"] = {"inference_geo": "global"}
        second = support.output_record("Second invented word.", _INSTANT, _UUID, "msg_geo_01")
        second["message"]["usage"] = {"inference_geo": ""}
        rows = [adapters.SessionRecord("", 0, 1, first),
                adapters.SessionRecord("", 0, 2, second)]
        events, _ = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(events[0]["price_factors"], {"inference_geo": "global"})
        only = support.output_record("Invented word.", _INSTANT, _UUID, "msg_geo_02")
        only["message"]["usage"] = {"inference_geo": ""}
        events, _ = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, only)], "claude-code", "machine-one")
        self.assertNotIn("price_factors", events[0])

    def test_advisor_item_without_model_warns_and_keeps_its_position(self) -> None:
        record = _advisor_record(_INSTANT, _UUID, "msg_nomodel_01", [
            {"type": "message", "input_tokens": 3, "output_tokens": 2},
            _advisor_item(model=None, input_tokens=7),
            _advisor_item(input_tokens=9),
        ])
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual(warnings, [{"code": "unknown_record_type",
                                     "values": {"type": "assistant", "version": "2.1.0"}}])
        outputs = _of_kind(events, "agent_output")
        self.assertEqual([out["event_uid"] for out in outputs],
                         ["msg_nomodel_01", "msg_nomodel_01:advisor:1"])
        self.assertEqual(outputs[-1]["tokens"], {"input": 9})

    def test_item_of_another_type_warns_and_gives_no_event(self) -> None:
        record = _advisor_record(_INSTANT, _UUID, "msg_other_01", [
            {"type": "message", "input_tokens": 3, "output_tokens": 2},
            {"type": "invented_message", "model": "Invented-Model", "input_tokens": 5},
            "not an object",
        ])
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual(warnings, [{"code": "unknown_record_type",
                                     "values": {"type": "assistant", "version": "2.1.0"}}])
        self.assertEqual([out["event_uid"] for out in events], ["msg_other_01"])

    def test_advisor_of_a_response_without_message_id(self) -> None:
        # the event identifier of the advisor output extends the event identifier of its
        # response, and the advisor output takes no position among the responses
        first = _advisor_record(_INSTANT, _UUID, "", [_advisor_item(input_tokens=4)])
        second = support.output_record("Second invented word.", _INSTANT,
                                       "3f1c0000-0000-4000-8000-000000000611", "")
        rows = [adapters.SessionRecord("", 0, 1, first),
                adapters.SessionRecord("", 0, 2, second)]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(warnings, [])
        uids = [out["event_uid"] for out in _of_kind(events, "agent_output")]
        self.assertEqual(sorted(uids), [
            "agent_output:2026-03-01T09:15:00.000Z:0",
            "agent_output:2026-03-01T09:15:00.000Z:0:advisor:0",
            "agent_output:2026-03-01T09:15:00.000Z:1",
        ])
        self.assertFalse(any("native_id" in out for out in events))

    def test_model_starting_with_angle_bracket_gives_no_event(self) -> None:
        events, warnings = _mapped("model_angle")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [])

    def test_record_without_message_warns_and_gives_no_event(self) -> None:
        events, warnings = _mapped("missing_message")
        self.assertEqual(
            warnings, [{"code": "invalid_record", "values": {"file": 0, "line": 2}}])
        outputs = _of_kind(events, "agent_output")
        self.assertEqual([out["native_id"] for out in outputs], ["msg_missing_01"])
        self.assertEqual(len(events), 1)

    def test_malformed_timestamp_warns_and_gives_no_event(self) -> None:
        rows = [
            adapters.SessionRecord(
                "", 0, 1,
                support.output_record("First invented word.", "not an instant",
                                      "3f1c0000-0000-4000-8000-000000000101", "msg_bad_01")),
            adapters.SessionRecord(
                "", 0, 2,
                support.output_record("Second invented word.", "2026-03-01T09:15:00",
                                      "3f1c0000-0000-4000-8000-000000000102", "msg_bad_02")),
            adapters.SessionRecord(
                "", 0, 3,
                support.output_record("Third invented word.", _INSTANT,
                                      "3f1c0000-0000-4000-8000-000000000103", "msg_good_01")),
        ]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(warnings, [
            {"code": "invalid_record", "values": {"file": 0, "line": 1}},
            {"code": "invalid_record", "values": {"file": 0, "line": 2}},
        ])
        self.assertEqual([event["native_id"] for event in events], ["msg_good_01"])

    def test_missing_timestamp_warns_and_gives_no_event(self) -> None:
        record = support.prompt_record("First invented word.", _INSTANT, _UUID)
        del record["timestamp"]
        rows = [adapters.SessionRecord("", 0, 1, record)]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(
            warnings, [{"code": "invalid_record", "values": {"file": 0, "line": 1}}])
        self.assertEqual(events, [])

    def test_record_that_gives_no_event_needs_no_instant(self) -> None:
        rows = [
            adapters.SessionRecord("", 0, 1, {"type": "permission-mode", "sessionId": _UUID}),
            adapters.SessionRecord("", 0, 2, {"type": "last-prompt", "sessionId": _UUID}),
            adapters.SessionRecord("", 0, 3, {"type": "invented-record-type"}),
        ]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(events, [])
        self.assertEqual([w for w in warnings if w["code"] == "invalid_record"], [])

    def test_instant_that_overflows_warns_and_gives_no_event(self) -> None:
        record = support.prompt_record(
            "First invented word.", "0001-01-01T00:00:00+01:00", _UUID)
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual(events, [])
        self.assertEqual(
            warnings, [{"code": "invalid_record", "values": {"file": 0, "line": 1}}])

    def test_cache_write_5m_fallback_does_not_depend_on_the_line_order(self) -> None:
        first = support.output_record("First invented word.", _INSTANT, _UUID, "msg_mixed_01")
        first["message"]["usage"] = {"cache_creation_input_tokens": 14}
        second = support.output_record("Second invented word.", _INSTANT, _UUID, "msg_mixed_01")
        second["message"]["usage"] = {"cache_creation": {"ephemeral_1h_input_tokens": 9}}
        rows = [adapters.SessionRecord("", 0, 1, first),
                adapters.SessionRecord("", 0, 2, second)]
        events, _ = claude_code.map_session(rows, "claude-code", "machine-one")
        out = _of_kind(events, "agent_output")[0]
        self.assertEqual(out["tokens"], {"cache_write_1h": 9, "cache_write_5m": 5})

    def test_empty_message_id_takes_the_identifier_of_the_record(self) -> None:
        events, warnings = _mapped("empty_message_id")
        self.assertEqual(warnings, [])
        outputs = _of_kind(events, "agent_output")
        self.assertEqual(len(outputs), 1)
        self.assertNotIn("native_id", outputs[0])
        self.assertEqual(outputs[0]["event_uid"], "agent_output:2026-11-19T09:50:00.000Z:0")

    def test_tool_use_gives_tool_call(self) -> None:
        events, warnings = _mapped("tool_use")
        self.assertEqual(warnings, [])
        calls = _of_kind(events, "tool_call")
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call["native_id"], "tool_call:toolu_a1")
        self.assertEqual(call["event_uid"], "tool_call:toolu_a1")
        self.assertEqual(call["call_id"], "toolu_a1")
        self.assertEqual(call["tool_name"], "Edit")
        self.assertEqual(call["tool_category"], "edit")
        self.assertEqual(call["actor"], "agent")
        self.assertEqual(call["timestamp"], "2026-11-19T10:00:00.000Z")
        self.assertEqual(call["session_id"], _TOOL_USE_SESSION)
        self.assertEqual(len(_of_kind(events, "agent_output")), 1)

    def test_question_tool_use_gives_decision_request(self) -> None:
        events, warnings = _mapped("question_tools")
        self.assertEqual(warnings, [])
        questions = _of_kind(events, "decision_request")
        self.assertEqual(len(questions), 2)
        first, second = questions
        self.assertEqual(first["native_id"], "decision_request:question:toolu_q1")
        self.assertEqual(first["decision_type"], "question")
        self.assertEqual(first["call_id"], "toolu_q1")
        self.assertEqual(first["actor"], "agent")
        self.assertEqual(first["timestamp"], "2026-11-19T10:05:00.000Z")
        self.assertEqual(second["native_id"], "decision_request:plan_approval:toolu_q2")
        self.assertEqual(second["decision_type"], "plan_approval")
        self.assertEqual(second["call_id"], "toolu_q2")
        self.assertEqual(
            [call["tool_category"] for call in _of_kind(events, "tool_call")],
            ["decide", "decide"])
        self.assertEqual(len(_of_kind(events, "agent_output")), 1)

    def test_categories(self) -> None:
        self.assertEqual(claude_code.TOOL_CATEGORIES, {
            "Edit": "edit", "Write": "edit", "MultiEdit": "edit", "NotebookEdit": "edit",
            "Bash": "execute", "PowerShell": "execute",
            "Read": "read",
            "Grep": "search", "Glob": "search",
            "WebFetch": "web", "WebSearch": "web",
            "Agent": "delegate", "Task": "delegate", "SendMessage": "delegate",
            "SubagentHandback": "delegate", "ListAgents": "delegate",
            "AskUserQuestion": "decide", "ExitPlanMode": "decide",
            "ToolSearch": "other", "Skill": "other", "TodoWrite": "other",
            "TaskCreate": "other", "TaskUpdate": "other", "TaskStop": "other",
            "Monitor": "other", "ListMcpResourcesTool": "other", "advisor": "other",
        })
        rows = [
            ("toolu_c01", "Edit", "edit"), ("toolu_c02", "Write", "edit"),
            ("toolu_c03", "MultiEdit", "edit"), ("toolu_c04", "NotebookEdit", "edit"),
            ("toolu_c05", "Bash", "execute"), ("toolu_c06", "PowerShell", "execute"),
            ("toolu_c07", "Read", "read"), ("toolu_c08", "Grep", "search"),
            ("toolu_c09", "Glob", "search"), ("toolu_c10", "WebFetch", "web"),
            ("toolu_c11", "WebSearch", "web"), ("toolu_c12", "Agent", "delegate"),
            ("toolu_c13", "Task", "delegate"), ("toolu_c14", "SendMessage", "delegate"),
            ("toolu_c15", "SubagentHandback", "delegate"),
            ("toolu_c16", "ListAgents", "delegate"),
            ("toolu_c17", "AskUserQuestion", "decide"),
            ("toolu_c18", "ExitPlanMode", "decide"),
            ("toolu_c19", "ToolSearch", "other"), ("toolu_c20", "Skill", "other"),
            ("toolu_c21", "TodoWrite", "other"), ("toolu_c22", "TaskCreate", "other"),
            ("toolu_c23", "TaskUpdate", "other"), ("toolu_c24", "TaskStop", "other"),
            ("toolu_c25", "Monitor", "other"),
            ("toolu_c26", "ListMcpResourcesTool", "other"),
            ("toolu_mcp", "mcp__x__y", "other"),
        ]
        events, warnings = _mapped("categories")
        calls = {call["call_id"]: call for call in _of_kind(events, "tool_call")}
        self.assertEqual(len(calls), len(rows))
        for call_id, name, category in rows:
            self.assertEqual(calls[call_id]["tool_name"], name)
            self.assertEqual(calls[call_id]["tool_category"], category)
        self.assertEqual(
            warnings, [{"code": "unknown_tool_name", "values": {"tool": "mcp__x__y"}}])

    def test_server_and_mcp_tool_use(self) -> None:
        events, warnings = _mapped("server_mcp")
        calls = _of_kind(events, "tool_call")
        self.assertEqual(len(calls), 2)
        first, second = calls
        self.assertEqual(first["native_id"], "tool_call:srvtool_01")
        self.assertEqual(first["call_id"], "srvtool_01")
        self.assertEqual(first["tool_name"], "web_search")
        self.assertEqual(first["tool_category"], "other")
        self.assertEqual(second["native_id"], "tool_call:mcptool_01")
        self.assertEqual(second["call_id"], "mcptool_01")
        self.assertEqual(second["tool_name"], "mcp__books__lookup")
        self.assertEqual(second["tool_category"], "other")
        self.assertEqual(warnings, [
            {"code": "unknown_tool_name", "values": {"tool": "web_search"}},
            {"code": "unknown_tool_name", "values": {"tool": "mcp__books__lookup"}},
        ])

    def test_tool_result_row(self) -> None:
        events, warnings = _mapped("tool_result")
        self.assertEqual(warnings, [])
        results = _of_kind(events, "tool_result")
        self.assertEqual(len(results), 1)
        result = results[0]
        self.assertEqual(result["native_id"], "tool_result:toolu_a1")
        self.assertEqual(result["event_uid"], "tool_result:toolu_a1")
        self.assertEqual(result["call_id"], "toolu_a1")
        self.assertEqual(result["actor"], "system")
        self.assertEqual(result["timestamp"], "2026-11-19T10:15:00.000Z")
        self.assertEqual(result["invocation"], "interactive")
        self.assertEqual(len(events), 1)

    def test_text_result_names_no_subagent(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        past = support.utc(_MOMENT).timestamp() - _SETTLE
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            main = support.copy_fixture("agent_text_result", projects, folder / "work")
            os.utime(main, (past, past))
            found = adapter.read_sessions(adapter.sessions("claude-code", projects), context)
        self.assertEqual(found.warnings, [])
        self.assertEqual(found.held_back, set())
        self.assertEqual(
            [event["kind"] for event in found.events],
            ["agent_output", "tool_call", "tool_result"])
        out, call, result = found.events
        self.assertEqual(out["actor"], "agent")
        self.assertEqual(out["native_id"], "msg_agent_text_01")
        self.assertEqual(out["event_uid"], "msg_agent_text_01")
        self.assertEqual(out["timestamp"], "2026-11-19T13:00:00.000Z")
        self.assertEqual(out["model"], "Invented-Model")
        self.assertNotIn("tokens", out)
        self.assertNotIn("requests", out)
        self.assertNotIn("price_factors", out)
        self.assertEqual(call["native_id"], "tool_call:toolu_w1")
        self.assertEqual(call["event_uid"], "tool_call:toolu_w1")
        self.assertEqual(call["call_id"], "toolu_w1")
        self.assertEqual(call["tool_name"], "Agent")
        self.assertEqual(call["tool_category"], "delegate")
        self.assertEqual(call["timestamp"], "2026-11-19T13:00:00.000Z")
        self.assertEqual(_counters_of(found.events, "toolu_w1"), {})
        self.assertEqual(result["kind"], "tool_result")
        self.assertEqual(result["actor"], "system")
        self.assertEqual(result["native_id"], "tool_result:toolu_w1")
        self.assertEqual(result["event_uid"], "tool_result:toolu_w1")
        self.assertEqual(result["call_id"], "toolu_w1")
        self.assertEqual(result["timestamp"], "2026-11-19T13:05:00.000Z")
        for event in found.events:
            self.assertEqual(event["schema_version"], 1)
            self.assertEqual(event["source"], "claude-code-jsonl")
            self.assertEqual(event["invocation"], "interactive")
            self.assertEqual(event["agent_id"], "7d7d7d7d-7d7d-57d7-97d7-7d7d7d7d7d7d")
            self.assertEqual(event["source_format"], "2.1.0")
            self.assertEqual(event["session_id"], "7d7d7d7d-7d7d-57d7-97d7-7d7d7d7d7d7d")
            self.assertEqual(event["cwd"], str(folder / "work"))
            self.assertEqual(event["branch"], "main")
            self.assertEqual(event["machine"], "machine-one")
            self.assertEqual(event["tool"], "claude-code")
            self.assertNotIn("parent_agent_id", event)
            self.assertNotIn("subagent_mode", event)

    def test_position_counts_across_files(self) -> None:
        moment = "2026-11-19T11:00:00.500Z"
        rows = [
            adapters.SessionRecord("", 0, 1,
                                   support.queue_record("First invented word.", moment)),
            adapters.SessionRecord("", 0, 2,
                                   support.queue_record("Second invented word.", moment)),
            adapters.SessionRecord("b-second", 2, 1,
                                   support.queue_record("Third invented word.", moment)),
            adapters.SessionRecord("a-first", 1, 1,
                                   support.queue_record("Fourth invented word.", moment)),
        ]
        identifiers = claude_code.event_identifiers(rows)
        self.assertEqual(identifiers, {
            (0, 1): f"queued_message:{moment}:0",
            (0, 2): f"queued_message:{moment}:1",
            (1, 1): f"queued_message:{moment}:2",
            (2, 1): f"queued_message:{moment}:3",
        })

    def test_event_identifier_text(self) -> None:
        identifiers = claude_code.event_identifiers(_fixture_records("queue_two"))
        self.assertEqual(identifiers, {
            (0, 1): "queued_message:2026-11-19T08:30:00.125Z:0",
            (0, 2): "queued_message:2026-11-19T08:30:00.125Z:1",
        })

    def test_invocation_of_each_record(self) -> None:
        events, warnings = _mapped("resumed")
        self.assertEqual(warnings, [])
        outputs = _of_kind(events, "agent_output")
        self.assertEqual([out["invocation"] for out in outputs], ["interactive", "headless"])
        self.assertEqual(
            [out["native_id"] for out in outputs], ["msg_resumed_01", "msg_resumed_02"])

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
        # no record before shows one: `unknown`, without a warning
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, queued), adapters.SessionRecord("", 0, 2, prompt)],
            "claude-code", "machine-one")
        self.assertEqual([(event["kind"], event["invocation"]) for event in events],
                         [("queued_message", "unknown"), ("prompt", "interactive")])
        self.assertEqual(warnings, [])
        # a record of another file gives nothing to inherit
        events, _ = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, prompt), adapters.SessionRecord("", 1, 1, queued)],
            "claude-code", "machine-one")
        self.assertEqual([event["invocation"] for event in events], ["interactive", "unknown"])
        # a value that no invocation gives warns, gives `unknown`, and is no value to inherit
        strange = {**support.queue_record("Invented strange text.", "2026-11-19T08:32:00.000Z"),
                   "entrypoint": "x-new"}
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, prompt), adapters.SessionRecord("", 0, 2, strange),
             adapters.SessionRecord("", 0, 3, queued)],
            "claude-code", "machine-one")
        self.assertEqual([event["invocation"] for event in events],
                         ["interactive", "unknown", "interactive"])
        self.assertEqual(warnings, [{"code": "unknown_entrypoint", "values": {"value": "x-new"}}])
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
        # a meta record, or one without a valid instant, gives no event, yet the invocation it
        # shows is the one that a later record without `entrypoint` takes
        for shown in ({**headless, "isMeta": True}, {**headless, "timestamp": "not an instant"}):
            events, _ = claude_code.map_session(
                [adapters.SessionRecord("", 0, 1, shown),
                 adapters.SessionRecord("", 0, 2, queued)],
                "claude-code", "machine-one")
            self.assertEqual([(event["kind"], event["invocation"]) for event in events],
                             [("queued_message", "headless")])

    def test_tool_of_the_session_files(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            recorded = folder / "Claude" / "local-agent-mode-sessions"
            projects = recorded / "one" / ".claude" / "projects"
            projects.mkdir(parents=True)
            main = support.copy_fixture("tool_result", projects, folder / "work")
            past = support.utc(_MOMENT).timestamp() - _SETTLE
            os.utime(main, (past, past))
            sessions = adapter.sessions("claude-desktop", recorded)
            self.assertEqual([session.tool for session in sessions], ["claude-desktop"])
            found = adapter.read_sessions(sessions, context)
        self.assertTrue(found.events)
        for event in found.events:
            self.assertEqual(event["tool"], "claude-desktop")
        self.assertEqual(found.unknown_tools, set())

    def test_read_sessions_maps_each_session(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            first = support.copy_fixture("response_lines", projects, folder / "work")
            second = support.copy_fixture("tool_use", projects, folder / "work")
            past = support.utc(_MOMENT).timestamp() - _SETTLE
            for path in (first, second):
                os.utime(path, (past, past))
            sessions = adapter.sessions("claude-code", projects)
            self.assertEqual(
                [session.session_id for session in sessions], ["response_lines", "tool_use"])
            found = adapter.read_sessions(sessions, context)
        self.assertEqual(found.held_back, set())
        self.assertEqual(found.unknown_tools, set())
        self.assertEqual(
            sorted({event["session_id"] for event in found.events}),
            sorted([_RESPONSE_SESSION, _TOOL_USE_SESSION]))
        mine = [event for event in found.events if event["session_id"] == _RESPONSE_SESSION]
        other = [event for event in found.events if event["session_id"] == _TOOL_USE_SESSION]
        self.assertEqual([event["kind"] for event in mine], ["agent_output"])
        self.assertEqual(sorted(event["kind"] for event in other),
                         ["agent_output", "tool_call"])
        for event in found.events:
            self.assertEqual(event["source"], "claude-code-jsonl")

    def test_read_names_the_file_of_a_message_that_is_not_an_object(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            main = support.copy_fixture("missing_message", projects, folder / "work")
            found = adapter.read_sessions(adapter.sessions("claude-code", projects), context)
        self.assertEqual(_places(found.warnings), [(str(main), 2)])
        self.assertEqual([event["native_id"] for event in found.events], ["msg_missing_01"])

    def test_no_text_in_agent_events(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        past = support.utc(_MOMENT).timestamp() - _SETTLE
        with support.TemporaryFolder() as folder:
            for name, marker in _MARKERS:
                projects = folder / name
                projects.mkdir()
                main = support.copy_fixture(name, projects, folder / "work")
                os.utime(main, (past, past))
                found = adapter.read_sessions(
                    adapter.sessions("claude-code", projects), context)
                for event in found.events:
                    self.assertNotIn(marker, json.dumps(event), (name, marker))

    def test_question_and_approval_requests(self) -> None:
        events, warnings = _mapped("decisions")
        self.assertEqual(warnings, [])
        decisions = _of_kind(events, "decision")
        self.assertEqual(len(decisions), 2)
        first, second = decisions
        self.assertEqual(first["native_id"], "decision:question:toolu_d1")
        self.assertEqual(first["event_uid"], "decision:question:toolu_d1")
        self.assertEqual(first["decision_type"], "question")
        self.assertEqual(first["call_id"], "toolu_d1")
        self.assertEqual(first["actor"], "human")
        self.assertEqual(first["timestamp"], "2026-11-19T10:06:30.000Z")
        self.assertEqual(second["native_id"], "decision:plan_approval:toolu_d2")
        self.assertEqual(second["decision_type"], "plan_approval")
        self.assertEqual(second["call_id"], "toolu_d2")
        self.assertEqual(second["timestamp"], "2026-11-19T10:07:00.000Z")
        requests = _of_kind(events, "decision_request")
        self.assertEqual(
            [request["native_id"] for request in requests],
            ["decision_request:question:toolu_d1", "decision_request:plan_approval:toolu_d2"])
        self.assertEqual(
            [request["timestamp"] for request in requests],
            ["2026-11-19T10:06:00.000Z", "2026-11-19T10:06:00.000Z"])

    def test_permission_of_the_person(self) -> None:
        events, warnings = _mapped("permission_person")
        self.assertEqual(warnings, [])
        requests = _of_kind(events, "decision_request")
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request["native_id"], "decision_request:permission:toolu_p1")
        self.assertEqual(request["decision_type"], "permission")
        self.assertEqual(request["call_id"], "toolu_p1")
        self.assertEqual(request["actor"], "agent")
        self.assertEqual(request["timestamp"], "2026-11-19T10:10:00.000Z")
        self.assertEqual(request["invocation"], "interactive")
        decisions = _of_kind(events, "decision")
        self.assertEqual(len(decisions), 1)
        decision = decisions[0]
        self.assertEqual(decision["native_id"], "decision:permission:toolu_p1")
        self.assertEqual(decision["decision_type"], "permission")
        self.assertEqual(decision["call_id"], "toolu_p1")
        self.assertEqual(decision["actor"], "human")
        self.assertEqual(decision["timestamp"], "2026-11-19T10:11:00.000Z")
        self.assertEqual(len(_of_kind(events, "tool_result")), 1)

    def test_permission_of_a_rule_gives_no_event(self) -> None:
        events, warnings = _mapped("permission_rule")
        self.assertEqual(warnings, [])
        self.assertEqual(_of_kind(events, "decision"), [])
        self.assertEqual(_of_kind(events, "decision_request"), [])
        self.assertEqual(len(_of_kind(events, "tool_result")), 1)

    def test_unknown_permission_source_warns(self) -> None:
        events, warnings = _mapped("permission_other")
        self.assertEqual(
            warnings,
            [{"code": "unknown_permission_source", "values": {"source": "sudoers"}}])
        self.assertEqual(_of_kind(events, "decision"), [])
        self.assertEqual(_of_kind(events, "decision_request"), [])
        self.assertEqual(len(_of_kind(events, "tool_result")), 1)

    def test_permission_with_two_tool_results_warns(self) -> None:
        events, warnings = _mapped("permission_two")
        self.assertEqual(warnings, [{"code": "multi_tool_result_permission", "values": {}}])
        self.assertEqual(_of_kind(events, "decision"), [])
        self.assertEqual(_of_kind(events, "decision_request"), [])
        self.assertEqual(len(_of_kind(events, "tool_result")), 2)

    def test_prompt_of_interactive_session(self) -> None:
        events, warnings = _mapped("prompt")
        self.assertEqual(warnings, [])
        prompts = _of_kind(events, "prompt")
        self.assertEqual(len(prompts), 1)
        prompt = prompts[0]
        self.assertEqual(prompt["actor"], "human")
        self.assertEqual(prompt["native_id"], "3f1c0000-0000-4000-8000-000000000001")
        self.assertEqual(prompt["event_uid"], "3f1c0000-0000-4000-8000-000000000001")
        self.assertEqual(prompt["timestamp"], "2026-03-01T09:15:00.000Z")
        self.assertEqual(prompt["invocation"], "interactive")
        self.assertEqual(prompt["session_id"], "11111111-1111-5111-9111-111111111111")
        self.assertEqual(prompt["tool"], "claude-code")
        self.assertEqual(len(events), 1)

    def test_prompt_of_headless_session_is_scripted_notification(self) -> None:
        events, warnings = _mapped("prompt_headless")
        self.assertEqual(warnings, [])
        self.assertEqual(_of_kind(events, "prompt"), [])
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 1)
        note = notes[0]
        self.assertEqual(note["actor"], "system")
        self.assertEqual(note["input_origin"], "scripted")
        self.assertEqual(note["invocation"], "headless")
        self.assertEqual(note["native_id"], "4e4e0000-0000-4000-8000-00000000004e")
        self.assertEqual(len(events), 1)

    def test_interruption_gives_no_prompt(self) -> None:
        events, warnings = _mapped("interruption")
        self.assertEqual(warnings, [])
        self.assertEqual([event["kind"] for event in events], ["interruption"])
        self.assertEqual(events[0]["actor"], "human")
        self.assertEqual(events[0]["native_id"], "5f5f0000-0000-4000-8000-00000000005f")

    def test_notification_coordinator_peer(self) -> None:
        events, warnings = _mapped("notifications")
        self.assertEqual(warnings, [])
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 3)
        self.assertEqual(
            [note["input_origin"] for note in notes],
            ["task_notification", "coordinator", "peer"])
        for note in notes:
            self.assertEqual(note["actor"], "system")
            self.assertEqual(note["kind"], "notification")
        self.assertEqual(len(events), 3)

    def test_unknown_origin_kind_warns(self) -> None:
        events, warnings = _mapped("origin_unknown")
        self.assertEqual(events, [])
        self.assertEqual(
            warnings, [{"code": "unknown_origin_kind", "values": {"kind": "automated"}}])

    def test_notification_and_warning_of_origin_with_results(self) -> None:
        events, warnings = _mapped("notification_with_results")
        self.assertEqual(len(_of_kind(events, "tool_result")), 2)
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["input_origin"], "coordinator")
        self.assertEqual(notes[0]["actor"], "system")
        self.assertEqual(
            warnings, [{"code": "unknown_origin_kind", "values": {"kind": "automated"}}])

    def test_interrupted_input_precedence(self) -> None:
        records = _fixture_records("interrupted_records")
        events, warnings = claude_code.map_session(records[:2], "claude-code", "machine-one")
        self.assertEqual(warnings, [])
        self.assertEqual([event["kind"] for event in events], ["interruption", "notification"])
        self.assertEqual(events[0]["invocation"], "headless")
        self.assertEqual(events[0]["actor"], "human")
        self.assertEqual(events[1]["input_origin"], "coordinator")
        events, _ = claude_code.map_session(
            _fixture_records("interrupted_records", "b-second")[2:], "claude-code", "machine-one")
        self.assertEqual([event["kind"] for event in events], ["notification"])
        self.assertEqual(events[0]["input_origin"], "parent")

    def test_prompt_without_uuid_takes_the_identifier_of_the_record(self) -> None:
        events, warnings = _mapped("prompt_no_uuid")
        self.assertEqual(warnings, [])
        prompts = _of_kind(events, "prompt")
        self.assertEqual(len(prompts), 1)
        self.assertNotIn("native_id", prompts[0])
        self.assertEqual(prompts[0]["event_uid"], "prompt:2026-11-19T17:30:00.000Z:0")

    def test_queued_message(self) -> None:
        events, warnings = _mapped("queue_two")
        self.assertEqual(warnings, [])
        queued = _of_kind(events, "queued_message")
        self.assertEqual(len(queued), 2)
        first, second = queued
        self.assertEqual(first["event_uid"], "queued_message:2026-11-19T08:30:00.125Z:0")
        self.assertEqual(second["event_uid"], "queued_message:2026-11-19T08:30:00.125Z:1")
        self.assertNotIn("native_id", first)
        self.assertNotIn("native_id", second)
        self.assertEqual(first["actor"], "human")
        self.assertEqual(first["timestamp"], "2026-11-19T08:30:00.125Z")
        self.assertEqual(first["invocation"], "unknown")

    def test_queue_content_starting_with_angle_bracket_gives_no_event(self) -> None:
        events, warnings = _mapped("queue_tag")
        self.assertEqual(warnings, [])
        self.assertEqual([event["timestamp"] for event in events],
                         ["2026-11-19T08:40:05.000Z"])

    def test_blank_enqueue_gives_a_queued_message(self) -> None:
        events, warnings = _mapped("queue_tag")
        self.assertEqual(warnings, [])
        queued = _of_kind(events, "queued_message")
        self.assertEqual(len(queued), 1)
        self.assertEqual(queued[0]["event_uid"], "queued_message:2026-11-19T08:40:05.000Z:0")
        self.assertEqual(queued[0]["actor"], "human")
        self.assertEqual(queued[0]["timestamp"], "2026-11-19T08:40:05.000Z")

    def test_is_meta_gives_no_event(self) -> None:
        events, warnings = _mapped("meta_records")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [])

    def test_is_meta_keeps_the_notification_of_a_machine_origin(self) -> None:
        # the message of another agent carries `isMeta`, and it wakes the agent all the same:
        # its machine origin gives the notification, in the file of the main agent and in
        # the file of a subagent alike, by `origin.kind` or by the `turnOrigin` of a record
        # without `origin`; a meta record of the person still gives nothing
        def meta(kind: str, line: int) -> dict:
            record = support.prompt_record(
                "Invented message of another agent.", f"2026-11-19T09:0{line}:00.000Z",
                f"6a6a0000-0000-4000-8000-00000000006{line}")
            return {**record, "origin": {"kind": kind}, "isMeta": True}

        by_turn = meta("peer", 5)
        del by_turn["origin"], by_turn["uuid"]
        by_turn["turnOrigin"] = "peer"
        rows = [adapters.SessionRecord("", 0, 1, meta("peer", 1)),
                adapters.SessionRecord("", 0, 2, meta("human", 2)),
                adapters.SessionRecord("b1", 1, 1, meta("coordinator", 3)),
                adapters.SessionRecord("b1", 1, 2, meta("task-notification", 4)),
                adapters.SessionRecord("", 0, 3, by_turn)]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(warnings, [])
        self.assertEqual([(event["kind"], event["input_origin"]) for event in events],
                         [("notification", "peer"), ("notification", "peer"),
                          ("notification", "coordinator"),
                          ("notification", "task_notification")])
        self.assertEqual([event["event_uid"] for event in events],
                         ["6a6a0000-0000-4000-8000-000000000061",
                          "notification:2026-11-19T09:05:00.000Z:0",
                          "6a6a0000-0000-4000-8000-000000000063",
                          "6a6a0000-0000-4000-8000-000000000064"])
        self.assertEqual(claude_code.event_identifiers(rows),
                         {(0, 3): "notification:2026-11-19T09:05:00.000Z:0"})

    def test_unknown_structure_of_known_type_is_unknown_record_type(self) -> None:
        events, warnings = _mapped("unknown_structure")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [{"code": "unknown_record_type",
                                     "values": {"type": "user", "version": support.VERSION}}])

    def test_unknown_structure_of_origin_warns_on_a_record_with_a_result(self) -> None:
        # an `origin` that is not an object with a text `kind` is a structure that is not
        # known on every record of the person: a record that holds a result of a tool keeps
        # the event of its result, warns, and gives no input event; the `origin` key wins
        # over a `turnOrigin` beside it
        base = _fixture_records("turn_origin")[1].record
        warning = {"code": "unknown_record_type",
                   "values": {"type": "user", "version": "2.1.0"}}
        for origin in ({"when": "invented"}, "vantersley", {"kind": 7}):
            with self.subTest(origin=origin):
                record = dict(base, origin=origin, message={
                    "role": "user", "content": [{"type": "tool_result",
                                                 "tool_use_id": "toolu_vt3",
                                                 "content": "The vantersley scan ended."}]})
                rows = [adapters.SessionRecord("", 0, 1, record)]
                events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
                self.assertEqual([(event["kind"], event["native_id"]) for event in events],
                                 [("tool_result", "tool_result:toolu_vt3")])
                self.assertEqual(warnings, [warning])
                self.assertEqual(claude_code.event_identifiers(rows), {})

    def test_record_types_without_event(self) -> None:
        events, warnings = _mapped("no_event_types")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [])
        records, unread, warnings = claude_code.read_file(
            _FIXTURES / "no_event_types.jsonl", settled=True)
        self.assertEqual(len(records), 23)
        self.assertFalse(unread)
        self.assertEqual(warnings, [])

    def test_each_ruled_record_type_gives_what_the_ruling_says(self) -> None:
        # the four ruled types enter the list of the types that produce no event
        # (claude-code-adapter.md › Records and events): no event, and no warning from the
        # mapping or from the reading, with or without a format version
        ruled = ("api-request-route", "continued-in", "fork-context-ref", "progress")
        rows = [row for row in _fixture_records("no_event_types")
                if row.record["type"] in ruled]
        self.assertEqual(sorted(row.record["type"] for row in rows), sorted(ruled))
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [])
        with support.TemporaryFolder() as folder:
            path = folder / "ruled.jsonl"
            path.write_bytes(b"".join(
                json.dumps(row.record).encode("utf-8") + b"\n" for row in rows))
            records, unread, warnings = claude_code.read_file(path, settled=True)
        self.assertEqual(len(records), 4)
        self.assertFalse(unread)
        self.assertEqual(warnings, [])

    def test_answer_of_a_question_gives_one_decision(self) -> None:
        # the result of an `AskUserQuestion` or `ExitPlanMode` call that carries a
        # permission of the person gives the decision of the question row alone; a source
        # that the page does not name still warns
        events, warnings = _mapped("question_permission")
        self.assertEqual(
            warnings,
            [{"code": "unknown_permission_source", "values": {"source": "sudoers"}}])
        calls = ["question:toolu_qp1", "plan_approval:toolu_qp2", "question:toolu_qp3",
                 "question:toolu_qp4"]
        requests = _of_kind(events, "decision_request")
        self.assertEqual([request["native_id"] for request in requests],
                         [f"decision_request:{call}" for call in calls])
        self.assertEqual({request["timestamp"] for request in requests},
                         {"2026-11-19T10:20:00.000Z"})
        decisions = _of_kind(events, "decision")
        self.assertEqual([decision["native_id"] for decision in decisions],
                         [f"decision:{call}" for call in calls])
        self.assertEqual([decision["actor"] for decision in decisions], ["human"] * 4)
        self.assertEqual(
            [decision["timestamp"] for decision in decisions],
            ["2026-11-19T10:20:30.000Z", "2026-11-19T10:21:00.000Z",
             "2026-11-19T10:21:30.000Z", "2026-11-19T10:22:00.000Z"])
        self.assertEqual(
            [event for event in events if event.get("decision_type") == "permission"], [])

    def test_turn_origin_without_origin_gives_the_event_of_the_ruling(self) -> None:
        # a `user` record without `origin`, in the file of the main agent, by value of
        # `turnOrigin`: the event and the `input_origin` that the ruling gives
        # (claude-code-adapter.md › Records and events), and a warning that names a value
        # the page does not name, once by value, with no event from that key
        events, warnings = _mapped("turn_origin")
        self.assertEqual(
            [(event["kind"], event.get("input_origin"), event["native_id"][-2:])
             for event in events],
            [("prompt", None, "e1"), ("notification", "peer", "e2"),
             ("notification", "task_notification", "e3"), ("prompt", None, "e4"),
             ("notification", "peer", "e7"), ("prompt", None, "e8")])
        self.assertEqual(
            warnings, [{"code": "unknown_origin_kind", "values": {"kind": "relay"}}])
        # a `turnOrigin` that is not a text is a structure that is not known
        record = dict(_fixture_records("turn_origin")[1].record, turnOrigin={"kind": "peer"})
        events, warnings = claude_code.map_session(
            [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
        self.assertEqual(events, [])
        self.assertEqual(warnings, [{"code": "unknown_record_type",
                                     "values": {"type": "user", "version": "2.1.0"}}])

    def test_turn_origin_of_a_record_with_a_result_gives_its_notification(self) -> None:
        # the `turnOrigin` of a record without `origin` is its origin in every branch, as an
        # `origin.kind` is: a record that holds a result of a tool gives its result and the
        # notification of its machine origin (claude-code-adapter.md › Records and events)
        by_turn = dict(_fixture_records("turn_origin")[1].record, message={
            "role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_vt1",
                                         "content": "The vantersley check passed."}]})
        by_origin = {key: value for key, value in by_turn.items() if key != "turnOrigin"}
        by_origin["origin"] = {"kind": "peer"}

        def mapped(record: dict) -> tuple[list, list]:
            events, warnings = claude_code.map_session(
                [adapters.SessionRecord("", 0, 1, record)], "claude-code", "machine-one")
            return [(event["kind"], event.get("input_origin"), event["event_uid"])
                    for event in events], warnings

        self.assertEqual(mapped(by_turn), mapped(by_origin))
        events, warnings = mapped(by_turn)
        self.assertEqual(warnings, [])
        self.assertEqual([(kind, origin) for kind, origin, _ in events],
                         [("tool_result", None), ("notification", "peer")])
        self.assertEqual(events[1][2], by_turn["uuid"])
        # without `uuid`, the notification takes the identifier of its record at both sites
        anonymous = {key: value for key, value in by_turn.items() if key != "uuid"}
        identifier = "notification:2026-11-19T16:01:00.000Z:0"
        self.assertEqual(mapped(anonymous)[0][1], ("notification", "peer", identifier))
        self.assertEqual(
            claude_code.event_identifiers([adapters.SessionRecord("", 0, 1, anonymous)]),
            {(0, 1): identifier})

    def test_unknown_turn_origin_of_a_record_with_a_result_warns(self) -> None:
        # a `turnOrigin` that the page does not name warns on a record that holds a result
        # of a tool too, once by value with the record that holds none, and gives no
        # notification; the result keeps its event
        relay = _fixture_records("turn_origin")[4].record
        with_result = dict(relay, uuid="e5e50000-0000-4000-8000-0000000000e9", message={
            "role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_vt2",
                                         "content": "The vantersley relay answered."}]})
        warning = {"code": "unknown_origin_kind", "values": {"kind": "relay"}}
        alone = [adapters.SessionRecord("", 0, 1, with_result)]
        events, warnings = claude_code.map_session(alone, "claude-code", "machine-one")
        self.assertEqual([(event["kind"], event["native_id"]) for event in events],
                         [("tool_result", "tool_result:toolu_vt2")])
        self.assertEqual(warnings, [warning])
        self.assertEqual(claude_code.event_identifiers(alone), {})
        rows = alone + [adapters.SessionRecord("", 0, 2, relay)]
        events, warnings = claude_code.map_session(rows, "claude-code", "machine-one")
        self.assertEqual(len(events), 1)
        self.assertEqual(warnings, [warning])

    def test_prompt_without_origin(self) -> None:
        events, warnings = _mapped("prompt_no_origin")
        self.assertEqual(warnings, [])
        self.assertEqual(sorted(event["kind"] for event in events),
                         ["interruption", "notification", "prompt"])
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["input_origin"], "task_notification")
        self.assertEqual(_of_kind(events, "prompt")[0]["invocation"], "interactive")

    def test_interruption_of_list_content_gives_no_prompt(self) -> None:
        # Claude Code 2.1 writes the content of a record of the person as a list of blocks
        # with no `origin`: the text of the record is the text of its text blocks, so the
        # interruption rule reads the list shape as it reads the string shape
        events, warnings = _mapped("interruption_blocks")
        self.assertEqual(warnings, [])
        self.assertEqual([event["kind"] for event in events], ["interruption"])
        self.assertEqual(events[0]["actor"], "human")
        self.assertEqual(events[0]["native_id"], "9a1b0000-0000-4000-8000-0000000000a1")
        self.assertEqual(events[0]["event_uid"], "9a1b0000-0000-4000-8000-0000000000a1")

    def test_tags_of_list_content_without_origin(self) -> None:
        # the tags of the rule of a `user` record that has no `origin` read the list shape
        # too: the notification tag gives a notification, the other tags give no event
        events, warnings = _mapped("prompt_no_origin_blocks")
        self.assertEqual(warnings, [])
        self.assertEqual(sorted(event["kind"] for event in events),
                         ["interruption", "notification", "prompt"])
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["input_origin"], "task_notification")
        self.assertEqual(_of_kind(events, "prompt")[0]["invocation"], "interactive")

    def test_interruption_of_text_and_image_parts(self) -> None:
        # a part of another type than `text` gives no text: the record keeps the text of
        # its text part alone
        events, warnings = _mapped("interruption_image")
        self.assertEqual(warnings, [])
        self.assertEqual([event["kind"] for event in events], ["interruption"])
        self.assertEqual(events[0]["actor"], "human")
        self.assertEqual(events[0]["native_id"], "77d50000-0000-4000-8000-0000000000d5")

    def test_queued_message_of_list_content(self) -> None:
        events, warnings = _mapped("queue_blocks")
        self.assertEqual(warnings, [])
        queued = _of_kind(events, "queued_message")
        self.assertEqual(len(queued), 1)
        self.assertEqual(queued[0]["event_uid"],
                         "queued_message:2026-11-19T09:10:00.250Z:0")
        self.assertEqual(queued[0]["actor"], "human")
        self.assertEqual(queued[0]["timestamp"], "2026-11-19T09:10:00.250Z")

    def test_input_of_a_subagent_is_a_parent_notification(self) -> None:
        events, warnings = claude_code.map_session(
            _fixture_records("parent_input", "b-second"), "claude-code", "machine-one")
        self.assertEqual(warnings, [])
        notes = _of_kind(events, "notification")
        self.assertEqual(len(notes), 4)
        self.assertEqual(
            sorted(note["input_origin"] for note in notes),
            ["parent", "parent", "peer", "task_notification"])
        self.assertEqual(notes[0]["agent_id"], "b-second")
        self.assertEqual(_of_kind(events, "prompt"), [])

    def test_session_title_and_provider_hint_are_not_written(self) -> None:
        for name in ("prompt", "no_event_types"):
            events, _ = _mapped(name)
            for event in events:
                self.assertNotIn("session_title", event)
                self.assertNotIn("provider_hint", event)

    def test_no_text_in_person_events(self) -> None:
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        past = support.utc(_MOMENT).timestamp() - _SETTLE
        with support.TemporaryFolder() as folder:
            for name, marker in _PERSON_MARKERS:
                projects = folder / name
                projects.mkdir()
                main = support.copy_fixture(name, projects, folder / "work")
                os.utime(main, (past, past))
                found = adapter.read_sessions(
                    adapter.sessions("claude-code", projects), context)
                for event in found.events:
                    self.assertNotIn(marker, json.dumps(event), (name, marker))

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


class TestSubagents(unittest.TestCase):
    """The subagents of a session: the agent that each event belongs to, the copy of one
    record that gives its event when the source wrote it in the files of several agents, and
    the link of each subagent to the call that started it."""

    def test_main_agent_id_is_session(self) -> None:
        found = _read_session(
            [support.output_record("Invented response text.", _INSTANT, _UUID, "msg_sub_01")],
            {})
        self.assertEqual([event["kind"] for event in found.events], ["agent_output"])
        self.assertEqual(found.events[0]["agent_id"], "session-1")

    def test_subagent_id_from_file_name(self) -> None:
        record = support.output_record("Invented response text.", _INSTANT, _UUID, "msg_sub_02")
        found = _read_session([], {"a1": [record]})
        self.assertEqual([event["kind"] for event in found.events], ["agent_output"])
        self.assertEqual(found.events[0]["agent_id"], "a1")
        self.assertNotIn("agentId", record)

    def test_link_from_agent_result(self) -> None:
        call = support.tool_use("Agent", "toolu_link1", {"prompt": "Invented task text."},
                                _INSTANT, "3f1c0000-0000-4000-8000-000000000301", "msg_sub_03")
        result = support.tool_result_record(
            "toolu_link1", "2026-11-19T09:16:00.000Z",
            "3f1c0000-0000-4000-8000-000000000302", {"agentId": "a1"})
        answer = support.output_record(
            "Invented response text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000303", "msg_sub_04")
        answer["agentId"] = "a1"
        found = _read_session([call, result], {"a1": [answer]})
        self.assertEqual(
            [(event["kind"], event["agent_id"]) for event in found.events],
            [("agent_output", "session-1"), ("tool_call", "session-1"),
             ("tool_result", "session-1"), ("agent_output", "a1")])
        linked = found.events[3]
        self.assertEqual(linked["parent_agent_id"], "session-1")
        self.assertEqual(linked["subagent_mode"], "foreground")
        for event in found.events[:3]:
            self.assertNotIn("parent_agent_id", event)
            self.assertNotIn("subagent_mode", event)

    def test_a_result_of_two_calls_links_the_subagent_to_the_first_call(self) -> None:
        # the record of the result holds the results of two calls of two agents: the parent of
        # the subagent that its `toolUseResult` names is the agent of the first
        first = support.tool_use("Agent", "toolu_link4", {"prompt": "Invented task text."},
                                 _INSTANT, "3f1c0000-0000-4000-8000-000000000325", "msg_sub_09")
        result = support.tool_result_record(
            "toolu_link4", "2026-11-19T09:16:00.000Z",
            "3f1c0000-0000-4000-8000-000000000326", {"agentId": "b1"})
        result["message"]["content"].append(
            {"type": "tool_result", "tool_use_id": "toolu_link5",
             "content": "Invented result text."})
        second = support.tool_use("Agent", "toolu_link5", {"prompt": "Invented task text."},
                                  _INSTANT, "3f1c0000-0000-4000-8000-000000000327", "msg_sub_10")
        answer = support.output_record(
            "Invented response text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000328", "msg_sub_11")
        answer["agentId"] = "b1"
        found = _read_session([first, result], {"a1": [second], "b1": [answer]})
        linked = [event for event in found.events if event["agent_id"] == "b1"]
        self.assertEqual([event["kind"] for event in linked], ["agent_output"])
        self.assertEqual(linked[0]["parent_agent_id"], "session-1")

    def test_background_mode(self) -> None:
        first = support.tool_use("Agent", "toolu_link2", {"prompt": "Invented task text."},
                                 _INSTANT, "3f1c0000-0000-4000-8000-000000000304", "msg_sub_05")
        first_result = support.tool_result_record(
            "toolu_link2", "2026-11-19T09:16:00.000Z",
            "3f1c0000-0000-4000-8000-000000000305", {"agentId": "b1", "isAsync": True})
        second = support.tool_use(
            "Task", "toolu_link3",
            {"prompt": "Invented task text.", "run_in_background": True},
            _INSTANT, "3f1c0000-0000-4000-8000-000000000306", "msg_sub_06")
        second_result = support.tool_result_record(
            "toolu_link3", "2026-11-19T09:17:00.000Z",
            "3f1c0000-0000-4000-8000-000000000307", {"agentId": "c1"})
        first_answer = support.output_record(
            "Invented response text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000308", "msg_sub_07")
        first_answer["agentId"] = "b1"
        second_answer = support.output_record(
            "More invented response text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000309", "msg_sub_08")
        second_answer["agentId"] = "c1"
        found = _read_session(
            [first, first_result, second, second_result],
            {"b1": [first_answer], "c1": [second_answer]})
        for event in found.events:
            if event["agent_id"] == "session-1":
                self.assertNotIn("subagent_mode", event)
        modes = {event["agent_id"]: event["subagent_mode"]
                 for event in found.events if "subagent_mode" in event}
        self.assertEqual(modes, {"b1": "background", "c1": "background"})

    def test_parent_input_is_notification(self) -> None:
        record = support.prompt_record(
            "Invented input of the subagent.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000310")
        found = _read_session([], {"a1": [record]})
        self.assertEqual([event["kind"] for event in found.events], ["notification"])
        note = found.events[0]
        self.assertEqual(note["input_origin"], "parent")
        self.assertEqual(note["agent_id"], "a1")
        self.assertEqual(note["actor"], "system")
        self.assertEqual(note["native_id"], record["uuid"])

    def test_copy_in_two_files_gives_one_event(self) -> None:
        record = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000311")
        found = _read_session([record], {"a1": [dict(record)]})
        self.assertEqual([event["kind"] for event in found.events], ["prompt"])
        self.assertEqual(found.events[0]["agent_id"], "session-1")
        self.assertEqual(found.warnings, [])

    def test_differing_copies_warn(self) -> None:
        main_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000312")
        main_copy["agentId"] = "a1"
        agent_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000312")
        agent_copy["agentId"] = "a1"
        agent_copy["gitBranch"] = "feature"
        found = _read_session([main_copy], {"a1": [agent_copy]})
        self.assertEqual([event["kind"] for event in found.events], ["notification"])
        self.assertEqual(found.events[0]["agent_id"], "a1")
        self.assertEqual(found.events[0]["branch"], "feature")
        self.assertEqual(found.warnings, [
            {"code": "record_copies_differ", "values": {"fields": ["gitBranch"]}}])

    def test_copies_differ_names_fields_only(self) -> None:
        marker = "quillfern"
        main_copy = support.prompt_record(
            f"Invented text with the {marker} word.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000313")
        agent_copy = support.prompt_record(
            "Invented text without the word.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000313")
        kept, warnings = claude_code.deduplicate([
            adapters.SessionRecord("", 0, 1, main_copy),
            adapters.SessionRecord("a1", 1, 1, agent_copy),
        ])
        self.assertEqual([row.agent for row in kept], [""])
        self.assertEqual(warnings, [
            {"code": "record_copies_differ", "values": {"fields": ["message"]}}])
        self.assertNotIn(marker, json.dumps(warnings))

    def test_a_field_that_one_copy_lacks_makes_the_copies_differ(self) -> None:
        # both copies give an event without a branch, so only the presence of the field tells
        # them apart
        main_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000324")
        main_copy["gitBranch"] = None
        agent_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000324")
        kept, warnings = claude_code.deduplicate([
            adapters.SessionRecord("", 0, 1, main_copy),
            adapters.SessionRecord("a1", 1, 1, agent_copy),
        ])
        self.assertEqual([row.agent for row in kept], [""])
        self.assertEqual(warnings, [
            {"code": "record_copies_differ", "values": {"fields": ["gitBranch"]}}])

    def test_context_copy_of_a_subagent_keeps_the_main_copy(self) -> None:
        # a subagent that inherits the history writes it again in its own file, with its
        # agentId: each copy names the agent of its file, so the copy in the main file stays
        main_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000314")
        agent_copy = dict(main_copy, agentId="a1", isSidechain=True)
        found = _read_session([main_copy], {"a1": [agent_copy]})
        self.assertEqual([event["kind"] for event in found.events], ["prompt"])
        self.assertEqual(found.events[0]["agent_id"], "session-1")
        self.assertEqual(found.warnings, [])

    def test_copy_that_names_its_own_file_stays(self) -> None:
        # the main copy names an agent without a file of its own: the copy that sits in the
        # file of the agent that it names gives the event
        main_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000315")
        main_copy["agentId"] = "b1"
        agent_copy = dict(main_copy, agentId="a1")
        kept, _ = claude_code.deduplicate([
            adapters.SessionRecord("", 0, 1, main_copy),
            adapters.SessionRecord("a1", 1, 1, agent_copy),
        ])
        self.assertEqual([row.agent for row in kept], ["a1"])

    def test_copies_differing_only_where_no_event_reads_do_not_warn(self) -> None:
        main_copy = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000316")
        main_copy["parentUuid"] = "3f1c0000-0000-4000-8000-000000000317"
        agent_copy = dict(main_copy, agentId="a1", isSidechain=True, slug="invented-slug",
                          parentUuid="3f1c0000-0000-4000-8000-000000000318")
        kept, warnings = claude_code.deduplicate([
            adapters.SessionRecord("", 0, 1, main_copy),
            adapters.SessionRecord("a1", 1, 1, agent_copy),
        ])
        self.assertEqual([row.agent for row in kept], [""])
        self.assertEqual(warnings, [])

    def test_event_fields_are_the_fields_the_adapter_reads(self) -> None:
        # every top-level key that a module of the adapter reads from a record, by `.get`, by
        # an index, or by `in`, on a name `record` or an attribute `.record`, is a field
        # that the copies of one record compare, or `uuid`, or `agentId`; and every field
        # that they compare is read
        read: set[str] = set()
        for path in Path(subagents.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                read.update(_record_keys_of(node))
        self.assertIn("message", read)
        self.assertEqual(sorted(read - {"uuid", "agentId"}), sorted(subagents.EVENT_FIELDS))

    def test_copy_of_a_response_line_gives_its_usage(self) -> None:
        # a forked agent that starts with the history of the main agent writes the last
        # line of a response again, complete, in its own file: the copy is a line of the
        # response, so its usage counts, and the copy in the main file gives the event
        main_line, agent_line = _response_copies(
            {"output_tokens": 11}, {"output_tokens": 217}, "toolu_copy1",
            "3f1c0000-0000-4000-8000-000000000319", "msg_copy_01")
        own = support.output_record(
            "Invented summary of the forked agent.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000320", "msg_copy_02")
        own["agentId"] = "acompact-5e1f"
        found = _read_session([main_line], {"acompact-5e1f": [agent_line, own]})
        outputs = [event for event in _of_kind(found.events, "agent_output")
                   if event["agent_id"] == "session-1"]
        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["tokens"], {"output": 217})
        self.assertEqual(
            [event["agent_id"] for event in _of_kind(found.events, "tool_call")], ["session-1"])
        self.assertEqual(found.warnings, [
            {"code": "record_copies_differ", "values": {"fields": ["message"]}}])

    def test_copy_of_a_response_line_gives_a_price_factor(self) -> None:
        main_line, agent_line = _response_copies(
            {"output_tokens": 11}, {"output_tokens": 217, "speed": "standard"},
            "toolu_copy2", "3f1c0000-0000-4000-8000-000000000321", "msg_copy_03")
        found = _read_session([main_line], {"acompact-5e1f": [agent_line]})
        outputs = _of_kind(found.events, "agent_output")
        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["price_factors"], {"speed": "standard"})

    def test_price_factor_of_copies_follows_the_order_of_the_files(self) -> None:
        # the copy that comes last in the order of the files and of the lines gives the value,
        # whichever copy gives the event
        main_line, agent_line = _response_copies(
            {"service_tier": "standard"}, {"service_tier": "priority"},
            "toolu_copy3", "3f1c0000-0000-4000-8000-000000000322", "msg_copy_04")
        found = _read_session([main_line], {"acompact-5e1f": [agent_line]})
        outputs = _of_kind(found.events, "agent_output")
        self.assertEqual([event["agent_id"] for event in outputs], ["session-1"])
        self.assertEqual(outputs[0]["price_factors"], {"service_tier": "priority"})
        # the copy in the main file names the subagent: the copy in the file of the subagent
        # gives the event, and it comes last, so its value stays
        main_line["agentId"] = "a1"
        agent_line = dict(agent_line, agentId="a1")
        main_line["message"]["usage"] = {"service_tier": "priority"}
        agent_line["message"] = dict(agent_line["message"], usage={"service_tier": "standard"})
        found = _read_session([main_line], {"a1": [agent_line]})
        outputs = _of_kind(found.events, "agent_output")
        self.assertEqual([event["agent_id"] for event in outputs], ["a1"])
        self.assertEqual(outputs[0]["price_factors"], {"service_tier": "standard"})

    def test_copy_of_a_response_that_comes_before_its_row_gives_its_usage(self) -> None:
        # the copy in the file of the subagent gives the event, so the copy in the main file
        # comes before its row: the copy waits for the row, and its usage counts, the larger
        # output and the advisor item that the row does not hold
        main_line, agent_line = _response_copies(
            {"output_tokens": 217, "iterations": [_advisor_item(input_tokens=29)]},
            {"output_tokens": 11}, "toolu_copy4", "3f1c0000-0000-4000-8000-000000000323",
            "msg_copy_05")
        main_line["agentId"] = "a1"
        agent_line = dict(agent_line, agentId="a1")
        found = _read_session([main_line], {"a1": [agent_line]})
        outputs = _of_kind(found.events, "agent_output")
        self.assertEqual(outputs[0]["event_uid"], "msg_copy_05")
        self.assertEqual(outputs[0]["agent_id"], "a1")
        self.assertEqual(outputs[0]["tokens"], {"output": 217})
        self.assertEqual([out["event_uid"] for out in outputs[1:]],
                         ["msg_copy_05:advisor:0"])
        advisor = outputs[1]
        self.assertEqual(advisor["agent_id"], "a1")
        self.assertEqual(advisor["model"], "Invented-Advisor-Model")
        self.assertEqual(advisor["tokens"], {"input": 29})
        self.assertEqual(found.warnings, [
            {"code": "record_copies_differ", "values": {"fields": ["message"]}}])


class TestCompleteEvents(unittest.TestCase):
    """The gate of completeness: an event of a session stays out of the store while a later
    record of the source can still change it, and the reading names a session held back when
    the gate holds an event back or the last line of a file stayed unread."""

    def test_last_response_is_held_back(self) -> None:
        # no later record of the same agent: a second line of the same response is no later
        # record, so the response stays held back
        rows = [
            adapters.SessionRecord(
                "", 0, 1, support.output_record(
                    "Invented text.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000401", "msg_gate_01")),
            adapters.SessionRecord(
                "", 0, 2, support.output_record(
                    "More invented text.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000402", "msg_gate_01")),
        ]
        self.assertEqual(_complete(rows, False), ([], True))

    def test_response_complete_after_later_record(self) -> None:
        rows = [
            adapters.SessionRecord(
                "", 0, 1, support.output_record(
                    "Invented text.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000401", "msg_gate_01")),
            adapters.SessionRecord(
                "", 0, 2, support.output_record(
                    "More invented text.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000402", "msg_gate_01")),
            adapters.SessionRecord(
                "", 0, 3, support.prompt_record(
                    "Invented text of the person.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000403")),
        ]
        kept, held = _complete(rows, False)
        self.assertEqual([event["kind"] for event in kept], ["agent_output", "prompt"])
        self.assertEqual(kept[0]["native_id"], "msg_gate_01")
        self.assertFalse(held)

    def test_tool_call_waits_for_its_result(self) -> None:
        call = support.tool_use(
            "Edit", "toolu_gate_02",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
             "new_string": "beta"},
            _INSTANT, "3f1c0000-0000-4000-8000-000000000401", "msg_gate_02")
        prompt = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000402")
        rows = [adapters.SessionRecord("", 0, 1, call), adapters.SessionRecord("", 0, 2, prompt)]
        kept, held = _complete(rows, False)
        self.assertEqual([event["kind"] for event in kept], ["agent_output", "prompt"])
        self.assertTrue(held)
        rows.append(adapters.SessionRecord(
            "", 0, 3, support.tool_result_record(
                "toolu_gate_02", _INSTANT, "3f1c0000-0000-4000-8000-000000000403")))
        kept, held = _complete(rows, False)
        self.assertEqual(
            [event["kind"] for event in kept],
            ["agent_output", "tool_call", "prompt", "tool_result"])
        self.assertFalse(held)

    def test_provider_tool_complete_with_response(self) -> None:
        record = _server_record(
            "srvtool_gate_01", "3f1c0000-0000-4000-8000-000000000404", "msg_gate_03")
        rows = [adapters.SessionRecord("", 0, 1, record)]
        self.assertEqual(_complete(rows, False), ([], True))
        rows.append(adapters.SessionRecord(
            "", 0, 2, support.prompt_record(
                "Invented text of the person.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000405")))
        kept, held = _complete(rows, False)
        self.assertEqual(
            [event["kind"] for event in kept], ["agent_output", "tool_call", "prompt"])
        self.assertEqual(kept[1]["call_id"], "srvtool_gate_01")
        self.assertFalse(held)

    def test_advisor_output_is_complete_with_its_response(self) -> None:
        # the advisor output of the last response waits with it, and enters with it once a
        # later record exists, also when the response gives no native identifier
        for message_id, expected in (
                ("msg_gate_04", ["msg_gate_04", "msg_gate_04:advisor:0"]),
                ("", ["agent_output:2026-03-01T09:15:00.000Z:0",
                      "agent_output:2026-03-01T09:15:00.000Z:0:advisor:0"])):
            record = _advisor_record(_INSTANT, "3f1c0000-0000-4000-8000-000000000406",
                                     message_id, [_advisor_item(input_tokens=4)])
            rows = [adapters.SessionRecord("", 0, 1, record)]
            self.assertEqual(_complete(rows, False), ([], True))
            rows.append(adapters.SessionRecord(
                "", 0, 2, support.prompt_record(
                    "Invented text of the person.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000407")))
            kept, held = _complete(rows, False)
            self.assertEqual(sorted(event["event_uid"] for event in kept
                                    if event["kind"] == "agent_output"), expected)
            self.assertFalse(held)

    def test_subagent_waits_for_its_link(self) -> None:
        # no result of the Agent call yet: all events of the subagent stay held back
        call = support.tool_use(
            "Agent", "toolu_gate_03", {"prompt": "Invented task text."},
            _INSTANT, "3f1c0000-0000-4000-8000-000000000406", "msg_gate_04")
        prompt = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000407")
        answer = support.output_record(
            "Invented answer text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000408", "msg_gate_05")
        answer["agentId"] = "a7"
        rows = [
            adapters.SessionRecord("", 0, 1, call),
            adapters.SessionRecord("", 0, 2, prompt),
            adapters.SessionRecord("a7", 1, 1, answer),
        ]
        kept, held = _complete(rows, False)
        self.assertEqual([event["kind"] for event in kept], ["agent_output", "prompt"])
        self.assertTrue(held)
        rows.append(adapters.SessionRecord(
            "", 0, 3, support.tool_result_record(
                "toolu_gate_03", _INSTANT, "3f1c0000-0000-4000-8000-000000000409",
                {"agentId": "a7"})))
        kept, held = _complete(rows, False)
        self.assertEqual(
            [event["kind"] for event in kept],
            ["agent_output", "tool_call", "prompt", "tool_result", "agent_output"])
        self.assertEqual(kept[4]["agent_id"], "a7")
        self.assertEqual(kept[4]["subagent_mode"], "foreground")
        self.assertFalse(held)

    def test_settled_session_is_complete(self) -> None:
        # the call without a result is stored without counters; the subagent without a link
        # holds no subagent_mode
        call = support.tool_use(
            "Edit", "toolu_gate_04",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
             "new_string": "beta"},
            _INSTANT, "3f1c0000-0000-4000-8000-000000000410", "msg_gate_06")
        prompt = support.prompt_record(
            "Invented text of the person.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000411")
        answer = support.output_record(
            "Invented answer text.", _INSTANT,
            "3f1c0000-0000-4000-8000-000000000412", "msg_gate_07")
        answer["agentId"] = "a6"
        rows = [
            adapters.SessionRecord("", 0, 1, call),
            adapters.SessionRecord("", 0, 2, prompt),
            adapters.SessionRecord("a6", 1, 1, answer),
        ]
        kept, held = _complete(rows, True)
        self.assertFalse(held)
        self.assertEqual(
            sorted(event["kind"] for event in kept),
            ["agent_output", "agent_output", "prompt", "tool_call"])
        for event in kept:
            if event["kind"] == "tool_call":
                for field in ("lines_added", "lines_removed", "file_ext", "size_basis"):
                    self.assertNotIn(field, event)
            else:
                self.assertNotIn("subagent_mode", event)

    def test_same_store_at_any_hour(self) -> None:
        # a read at t1 and a read at t2 > t1 store together the events that one settled read
        # stores, so the same native log gives the same store at any hour of ingestion, once
        # the settle time of each of its sessions passed
        adapter = claude_code.ClaudeCodeAdapter()
        first_now = support.utc(_MOMENT)
        later_now = support.utc("2026-03-01T16:00")
        early_context = adapters.ReadContext("machine-one", first_now, _SETTLE, _no_owner)
        late_context = adapters.ReadContext("machine-one", later_now, _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            records = [
                support.prompt_record(
                    "Invented text of the person.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000413"),
                support.tool_use(
                    "Edit", "toolu_gate_05",
                    {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
                     "new_string": "beta"},
                    _INSTANT, "3f1c0000-0000-4000-8000-000000000414", "msg_gate_08"),
                support.tool_result_record(
                    "toolu_gate_05", _INSTANT, "3f1c0000-0000-4000-8000-000000000415"),
                support.output_record(
                    "Invented final text.", _INSTANT,
                    "3f1c0000-0000-4000-8000-000000000416", "msg_gate_09"),
            ]
            support.write_session(projects, "session-1", records, {}, folder / "work")
            main = support.session_file(projects, "session-1")
            os.utime(main, (first_now.timestamp(), first_now.timestamp()))
            sessions = adapter.sessions("claude-code", projects)
            early = adapter.read_sessions(sessions, early_context)
            late = adapter.read_sessions(sessions, late_context)
        stored_early = {event["event_uid"] for event in early.events}
        stored_late = {event["event_uid"] for event in late.events}
        self.assertEqual(early.held_back, {("claude-code", "session-1")})
        self.assertTrue(stored_early)
        self.assertLess(len(stored_early), len(stored_late))
        self.assertEqual(stored_early | stored_late, stored_late)
        self.assertEqual(late.held_back, set())
        self.assertEqual(
            sorted(event["kind"] for event in late.events),
            ["agent_output", "agent_output", "prompt", "tool_call", "tool_result"])

    def test_unread_last_line_holds_the_session_back(self) -> None:
        # not settled: the last line stayed unread, so the session counts as held back;
        # settled: the line is read and its event is stored
        adapter = claude_code.ClaudeCodeAdapter()
        first_now = support.utc(_MOMENT)
        later_now = support.utc("2026-03-01T16:00")
        early_context = adapters.ReadContext("machine-one", first_now, _SETTLE, _no_owner)
        late_context = adapters.ReadContext("machine-one", later_now, _SETTLE, _no_owner)
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            first = support.prompt_record(
                "Invented text of the person.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000417")
            second = support.prompt_record(
                "More invented text of the person.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000418")
            support.write_session(projects, "session-1", [first], {}, folder / "work")
            main = support.session_file(projects, "session-1")
            with main.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(second))
            os.utime(main, (first_now.timestamp(), first_now.timestamp()))
            sessions = adapter.sessions("claude-code", projects)
            early = adapter.read_sessions(sessions, early_context)
            self.assertEqual([event["native_id"] for event in early.events], [first["uuid"]])
            self.assertEqual(early.held_back, {("claude-code", "session-1")})
            late = adapter.read_sessions(sessions, late_context)
        self.assertEqual(
            [event["native_id"] for event in late.events], [first["uuid"], second["uuid"]])
        self.assertEqual(late.held_back, set())


class TestForks(unittest.TestCase):
    """The forked sessions of a reading: the events that two sessions share move to the
    original of the pair, the events that stay in the fork name the session and the instant
    that its history was copied from, and a fork read alone is found through the index."""

    def test_original_holds_own_records_in_shared_range(self) -> None:
        # the original is the session that holds a record of its own inside the range of the
        # shared records, although the identifier of the fork sorts first; its own copy
        # stands for each shared event, and the copy of the fork leaves
        origin, fork = _forked_pair()
        sessions = {
            ("claude-code", "session-origin"): _mapped_session(origin),
            ("claude-code", "session-fork"): _mapped_session(fork),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        self.assertEqual(warnings, [])
        self.assertEqual(
            [event["event_uid"] for event in sessions[("claude-code", "session-origin")]],
            [_FORK_PROMPT, "msg_origin_own", "msg_fork_last"])
        for event in sessions[("claude-code", "session-origin")]:
            self.assertNotIn("forked_from", event)
        kept = [event["event_uid"] for event in sessions[("claude-code", "session-fork")]]
        self.assertEqual(kept, [_FORK_OWN])

    def test_fork_instant_is_last_shared_record(self) -> None:
        # every event that stays in the fork names the original and the instant of the last
        # shared record
        origin, fork = _forked_pair()
        sessions = {
            ("claude-code", "session-origin"): _mapped_session(origin),
            ("claude-code", "session-fork"): _mapped_session(fork),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        self.assertEqual(warnings, [])
        kept = sessions[("claude-code", "session-fork")]
        self.assertEqual([event["forked_from"] for event in kept],
                         [{"session_id": "session-origin", "instant": _LAST_SHARED}])

    def test_both_or_neither_sort_by_identifier_and_warn(self) -> None:
        # when both sessions hold a record of their own inside the range, or neither holds
        # one, the identifier that sorts first is the original, and the reading warns
        alpha = [
            support.prompt_record(
                "Invented text of the person with the aldenwick word.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000511"),
            support.output_record(
                "Invented response text.", _BETWEEN,
                "3f1c0000-0000-4000-8000-000000000512", "msg_alpha_own"),
            support.output_record(
                "More invented response text.", _LAST_SHARED,
                "3f1c0000-0000-4000-8000-000000000514", "msg_both_last"),
        ]
        bravo = [
            support.prompt_record(
                "Invented text of the person with the aldenwick word.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000511"),
            support.output_record(
                "Invented response text.", _BETWEEN,
                "3f1c0000-0000-4000-8000-000000000513", "msg_bravo_own"),
            support.output_record(
                "More invented response text.", _LAST_SHARED,
                "3f1c0000-0000-4000-8000-000000000514", "msg_both_last"),
            support.prompt_record(
                "More invented text of the person.", _AFTER,
                "3f1c0000-0000-4000-8000-000000000515"),
        ]
        north = [
            support.prompt_record(
                "Invented text of the person.", _BEFORE,
                "3f1c0000-0000-4000-8000-000000000521"),
            support.prompt_record(
                "Invented text of the person with the elmswick word.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000522"),
            support.output_record(
                "Invented response text.", _LAST_SHARED,
                "3f1c0000-0000-4000-8000-000000000523", "msg_neither_last"),
        ]
        south = [
            support.prompt_record(
                "Invented text of the person with the elmswick word.", _INSTANT,
                "3f1c0000-0000-4000-8000-000000000522"),
            support.output_record(
                "Invented response text.", _LAST_SHARED,
                "3f1c0000-0000-4000-8000-000000000523", "msg_neither_last"),
            support.prompt_record(
                "More invented text of the person.", _AFTER,
                "3f1c0000-0000-4000-8000-000000000524"),
        ]
        sessions = {
            ("claude-code", "session-alpha"): _mapped_session(alpha),
            ("claude-code", "session-bravo"): _mapped_session(bravo),
            ("claude-code", "session-north"): _mapped_session(north),
            ("claude-code", "session-south"): _mapped_session(south),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        unknown = {"code": "fork_original_unknown", "values": {}}
        self.assertEqual(warnings, [unknown, unknown])
        self.assertEqual(
            [event["event_uid"] for event in sessions[("claude-code", "session-alpha")]],
            ["3f1c0000-0000-4000-8000-000000000511", "msg_alpha_own", "msg_both_last"])
        for event in sessions[("claude-code", "session-alpha")]:
            self.assertNotIn("forked_from", event)
        kept = sessions[("claude-code", "session-bravo")]
        self.assertEqual([event["event_uid"] for event in kept],
                         ["msg_bravo_own", "3f1c0000-0000-4000-8000-000000000515"])
        # the own record that predates the instant of the fork carries no forked_from
        self.assertEqual([event.get("forked_from") for event in kept],
                         [None, {"session_id": "session-alpha", "instant": _LAST_SHARED}])
        self.assertEqual(
            [event["event_uid"] for event in sessions[("claude-code", "session-north")]],
            ["3f1c0000-0000-4000-8000-000000000521",
             "3f1c0000-0000-4000-8000-000000000522", "msg_neither_last"])
        kept = sessions[("claude-code", "session-south")]
        self.assertEqual([event["event_uid"] for event in kept],
                         ["3f1c0000-0000-4000-8000-000000000524"])
        self.assertEqual([event["forked_from"] for event in kept],
                         [{"session_id": "session-north", "instant": _LAST_SHARED}])

    def test_records_without_a_native_identifier_never_pair(self) -> None:
        # two sessions can hold records that share a millisecond and no native identifier,
        # such as one message in the queue of each: a fork copy is a copy of one record, and
        # copies share their native identifier, so an event that takes the identifier of its
        # record belongs to its own session alone — both messages stay and nothing warns
        moment = "2026-03-01T09:20:00.125Z"
        sessions = {
            ("claude-code", "session-first"): _mapped_session(
                [support.queue_record(
                    "Invented queued text with the fernwhistle word.", moment)]),
            ("claude-code", "session-second"): _mapped_session(
                [support.queue_record("More invented queued text.", moment)]),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        self.assertEqual(warnings, [])
        for key in sessions:
            kept = sessions[key]
            self.assertEqual([event["kind"] for event in kept], ["queued_message"], key)
            self.assertEqual([event["event_uid"] for event in kept],
                             ["queued_message:2026-03-01T09:20:00.125Z:0"], key)
            self.assertNotIn("forked_from", kept[0], key)

    def test_fork_read_alone_uses_the_index(self) -> None:
        # native_id_owner names the original: the events that the store already holds under
        # the original leave the fork, and the events that stay name it
        _, fork = _forked_pair()
        sessions = {("claude-code", "session-fork"): _mapped_session(fork)}

        def owner(session_id: str, native_id: str) -> tuple[str, str] | None:
            """The index of a store that holds the shared events of the original."""
            if native_id in (_FORK_PROMPT, "msg_fork_last"):
                return ("claude-code", "session-origin")
            return None

        warnings = claude_code.assign_forks(sessions, owner)
        self.assertEqual(warnings, [])
        kept = sessions[("claude-code", "session-fork")]
        self.assertEqual([event["event_uid"] for event in kept], [_FORK_OWN])
        self.assertEqual([event["forked_from"] for event in kept],
                         [{"session_id": "session-origin", "instant": _LAST_SHARED}])

    def test_advisor_output_of_a_stored_response_leaves_the_fork(self) -> None:
        # the advisor output comes from the record of its response: when the store holds the
        # response under the original, the record is a copy, and its advisor output leaves
        # the fork with the response
        _, fork = _forked_pair()
        fork[1]["message"]["usage"] = {"iterations": [_advisor_item(input_tokens=4)]}
        sessions = {("claude-code", "session-fork"): _mapped_session(fork)}

        def owner(session_id: str, native_id: str) -> tuple[str, str] | None:
            """The index of a store that holds the shared events of the original, read by
            a version that wrote no advisor output."""
            if native_id in (_FORK_PROMPT, "msg_fork_last"):
                return ("claude-code", "session-origin")
            return None

        warnings = claude_code.assign_forks(sessions, owner)
        self.assertEqual(warnings, [])
        kept = sessions[("claude-code", "session-fork")]
        self.assertEqual([event["event_uid"] for event in kept], [_FORK_OWN])

    def test_read_sessions_gives_the_forks_of_its_sessions(self) -> None:
        # the reading applies the rule of the forks to the sessions that it read: each
        # shared event stays once, with the session of the original, and the events of the
        # fork name it
        adapter = claude_code.ClaudeCodeAdapter()
        context = adapters.ReadContext(
            "machine-one", support.utc(_MOMENT), _SETTLE, _no_owner)
        origin, fork = _forked_pair()
        with support.TemporaryFolder() as folder:
            projects = folder / "projects"
            projects.mkdir()
            support.write_session(projects, "session-origin", origin, {}, folder / "work")
            support.write_session(projects, "session-fork", fork, {}, folder / "work")
            past = support.utc(_MOMENT).timestamp() - _SETTLE
            sessions = adapter.sessions("claude-code", projects)
            for session in sessions:
                os.utime(session.main, (past, past))
            found = adapter.read_sessions(sessions, context)
        self.assertEqual(sorted(event["event_uid"] for event in found.events),
                         sorted([_FORK_PROMPT, "msg_origin_own", "msg_fork_last", _FORK_OWN]))
        for event in found.events:
            if event["event_uid"] == _FORK_OWN:
                self.assertEqual(event["session_id"], "session-fork")
                self.assertEqual(event["forked_from"],
                                 {"session_id": "session-origin", "instant": _LAST_SHARED})
            else:
                self.assertEqual(event["session_id"], "session-origin")
                self.assertNotIn("forked_from", event)
        self.assertEqual(found.warnings, [])

    def test_original_without_own_copy_takes_the_moved_copy(self) -> None:
        # ada loses its copies as the fork of cleo, so when the pair of ada and ben is
        # decided, the original holds no copy of the shared record and the copy of ben
        # moves to ada with the identifier of ada as its session
        shared_prompt = support.prompt_record(
            "Invented text of the person with the ormelight word.",
            "2026-03-01T09:10:00.000Z", "3f1c0000-0000-4000-8000-000000000531")
        shared_late = support.prompt_record(
            "More invented text of the person.",
            "2026-03-01T09:12:00.000Z", "3f1c0000-0000-4000-8000-000000000532")
        cleo = [dict(shared_prompt, sessionId="session-cleo"),
                dict(shared_late, sessionId="session-cleo"),
                dict(support.output_record(
                    "Invented response text.", "2026-03-01T09:11:00.000Z",
                    "3f1c0000-0000-4000-8000-000000000533", "msg_cleo_own"),
                    sessionId="session-cleo")]
        ada = [dict(shared_prompt, sessionId="session-ada"),
               dict(shared_late, sessionId="session-ada")]
        ben = [dict(shared_prompt, sessionId="session-ben")]
        sessions = {
            ("claude-code", "session-cleo"): _mapped_session(cleo),
            ("claude-code", "session-ada"): _mapped_session(ada),
            ("claude-code", "session-ben"): _mapped_session(ben),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        unknown = {"code": "fork_original_unknown", "values": {}}
        self.assertEqual(warnings, [unknown, unknown])
        self.assertEqual([(event["event_uid"], event["session_id"])
                          for event in sessions[("claude-code", "session-ada")]],
                         [("3f1c0000-0000-4000-8000-000000000531", "session-ada")])
        self.assertEqual(sessions[("claude-code", "session-ben")], [])

    def test_forked_from_starts_at_the_fork_instant(self) -> None:
        # a kept event whose timestamp is before the instant of the fork carries no
        # forked_from; the events at or after the instant name the original
        origin, fork = _forked_pair()
        fork.insert(2, support.prompt_record(
            "More invented input of the person.", "2026-03-01T09:14:00.000Z",
            "3f1c0000-0000-4000-8000-000000000534"))
        sessions = {
            ("claude-code", "session-origin"): _mapped_session(origin),
            ("claude-code", "session-fork"): _mapped_session(fork),
        }
        warnings = claude_code.assign_forks(sessions, _no_owner)
        self.assertEqual(warnings, [])
        kept = sessions[("claude-code", "session-fork")]
        self.assertEqual([event["event_uid"] for event in kept],
                         ["3f1c0000-0000-4000-8000-000000000534", _FORK_OWN])
        self.assertEqual([event.get("forked_from") for event in kept],
                         [None, {"session_id": "session-origin", "instant": _LAST_SHARED}])


class TestSizeCounters(unittest.TestCase):
    """The size counters of a call of a tool of the edit category: the lines of a text, the
    extension of a file, the counters that the patch of the change gives, and those that the
    input gives without a patch, in the events of the mapping."""

    def test_count_lines(self) -> None:
        self.assertEqual((size.count_lines("a\nb"), size.count_lines("a\nb\n")), (2, 2))
        self.assertEqual(size.count_lines(""), 0)
        self.assertEqual(size.count_lines("\n"), 1)

    def test_file_extension(self) -> None:
        e = size.file_extension
        self.assertEqual(
            (e("a.PY"), e("a.tar.gz"), e(".bashrc"), e("Makefile")), ("py", "gz", None, None))
        self.assertEqual(e("D:\\Work\\Product\\module_one.py"), "py")
        self.assertIsNone(e("D:\\Work\\Product.v2\\Makefile"))

    def test_patch_counts(self) -> None:
        result = {"structuredPatch": [
            {"lines": ["-alpha", "+beta one", "+beta two", " gamma stays"]},
            {"lines": ["-delta one", "-delta two", "+epsilon"]},
        ]}
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
             "new_string": "invented"},
            result, False)
        self.assertEqual(counters, {"lines_added": 3, "lines_removed": 3, "file_ext": "py",
                                    "size_basis": "patch"})

    def test_patch_without_hunks_falls_back_to_input(self) -> None:
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py",
             "old_string": "alpha one\nalpha two", "new_string": "beta"},
            {"structuredPatch": []}, False)
        self.assertEqual(counters, {"lines_added": 1, "lines_removed": 2, "file_ext": "py",
                                    "size_basis": "input"})

    def test_edit_input(self) -> None:
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py",
             "old_string": "alpha one\nalpha two", "new_string": "beta"},
            {}, False)
        self.assertEqual(counters, {"lines_added": 1, "lines_removed": 2, "file_ext": "py",
                                    "size_basis": "input"})

    def test_insertion_counts_no_removed_line(self) -> None:
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "",
             "new_string": "beta"},
            {}, False)
        self.assertEqual(counters, {"lines_added": 1, "lines_removed": 0, "file_ext": "py",
                                    "size_basis": "input"})

    def test_multiedit_sums_items(self) -> None:
        counters = size.size_counters(
            "MultiEdit",
            {"file_path": "D:\\Work\\Product\\module_one.py",
             "edits": [{"old_string": "alpha one", "new_string": "beta one\nbeta two"},
                       {"old_string": "gamma", "new_string": "delta"}]},
            {}, False)
        self.assertEqual(counters, {"lines_added": 3, "lines_removed": 2, "file_ext": "py",
                                    "size_basis": "input"})

    def test_write_create_has_zero_removed(self) -> None:
        counters = size.size_counters(
            "Write",
            {"file_path": "D:\\Work\\Product\\module_one.py", "content": "one\ntwo\nthree"},
            {"type": "create"}, False)
        self.assertEqual(counters, {"lines_added": 3, "lines_removed": 0, "file_ext": "py",
                                    "size_basis": "input"})

    def test_write_update_without_patch_has_removed_absent(self) -> None:
        counters = size.size_counters(
            "Write",
            {"file_path": "D:\\Work\\Product\\module_one.py", "content": "one\ntwo"},
            {"type": "update"}, False)
        self.assertEqual(counters, {"lines_added": 2, "file_ext": "py", "size_basis": "input"})

    def test_notebookedit(self) -> None:
        counters = size.size_counters(
            "NotebookEdit",
            {"notebook_path": "D:\\Work\\Product\\marlford.ipynb",
             "new_source": "plotted = marlford_read()"},
            {}, False)
        self.assertEqual(counters, {"lines_added": 1, "file_ext": "ipynb",
                                    "size_basis": "input"})

    def test_error_result_has_no_counters(self) -> None:
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
             "new_string": "beta"},
            {"structuredPatch": [{"lines": ["-alpha", "+beta"]}]}, True)
        self.assertEqual(counters, {})

    def test_call_without_result_has_no_counters(self) -> None:
        counters = size.size_counters(
            "Edit",
            {"file_path": "D:\\Work\\Product\\module_one.py", "old_string": "alpha",
             "new_string": "beta"},
            None, False)
        self.assertEqual(counters, {})

    def test_no_counters_outside_the_edit_category(self) -> None:
        counters = size.size_counters("Bash", {"command": "invented text"},
                                      {"structuredPatch": []}, False)
        self.assertEqual(counters, {})

    def test_size_counters_of_each_edit_tool(self) -> None:
        events, warnings = _mapped("size_counters")
        self.assertEqual(warnings, [])
        self.assertEqual(_counters_of(events, "toolu_s1"),
                         {"lines_added": 2, "lines_removed": 1, "file_ext": "py",
                          "size_basis": "patch"})
        self.assertEqual(_counters_of(events, "toolu_s2"),
                         {"lines_added": 1, "lines_removed": 2, "file_ext": "py",
                          "size_basis": "input"})
        self.assertEqual(_counters_of(events, "toolu_s3"),
                         {"lines_added": 3, "lines_removed": 0, "file_ext": "py",
                          "size_basis": "input"})
        self.assertEqual(_counters_of(events, "toolu_s4"),
                         {"lines_added": 2, "file_ext": "py", "size_basis": "input"})
        self.assertEqual(_counters_of(events, "toolu_s5"),
                         {"lines_added": 1, "file_ext": "ipynb", "size_basis": "input"})
        self.assertEqual(_counters_of(events, "toolu_s6"),
                         {"lines_added": 3, "lines_removed": 2, "file_ext": "py",
                          "size_basis": "input"})
        self.assertEqual(_counters_of(events, "toolu_s7"), {})
        self.assertEqual(_counters_of(events, "toolu_s8"), {})
        self.assertEqual(_counters_of(events, "toolu_s9"),
                         {"lines_added": 1, "lines_removed": 2, "file_ext": "py",
                          "size_basis": "input"})

    def test_no_path_in_events(self) -> None:
        events, _ = _mapped("size_counters")
        self.assertTrue(events)
        for event in events:
            self.assertNotIn("marlford", json.dumps(event))


class TestRetention(unittest.TestCase):
    """The retention that the settings files of Claude Code give each agent tool of the
    adapter: the shortest `cleanupPeriodDays` in effect for `claude-code`, and the desktop
    rule for `claude-desktop` (claude-code-adapter.md › Retention)."""

    def test_default_claude_code(self) -> None:
        # no settings file of the temporary folder gives a value: the default of 30 days
        with support.TemporaryFolder() as folder:
            self.assertEqual(
                _retention_of("claude-code", folder),
                adapters.Retention("cleanupPeriodDays", 30))

    def test_setting_of_the_person(self) -> None:
        # the settings file beside the recorded projects folder holds 60: the period is 60
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {"cleanupPeriodDays": 60})
            self.assertEqual(
                _retention_of(
                    "claude-code", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("cleanupPeriodDays", 60))

    def test_cleanup_of_zero_gives_no_value(self) -> None:
        # a cleanupPeriodDays of 0 fails validation in Claude Code, so the settings file gives
        # no value and the default stays
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {"cleanupPeriodDays": 0})
            self.assertEqual(
                _retention_of(
                    "claude-code", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("cleanupPeriodDays", 30))

    def test_desktop_has_no_age_limit_by_default(self) -> None:
        # no settings file sets a desktop value: no age limit
        with support.TemporaryFolder() as folder:
            self.assertEqual(
                _retention_of("claude-desktop", folder),
                adapters.Retention("desktopSessionCleanupPeriodDays", None))

    def test_desktop_longer_of_two(self) -> None:
        # the settings file beside the recorded projects folder holds a desktop limit of 90:
        # the longer of 90 and the cleanup of 30 in the same call wins
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {"desktopSessionCleanupPeriodDays": 90})
            self.assertEqual(
                _retention_of(
                    "claude-desktop", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("desktopSessionCleanupPeriodDays", 90))

    def test_desktop_cleanup_longer(self) -> None:
        # a desktop limit of 7 with the cleanup at its default of 30 still keeps 30 days, the
        # example of the documentation
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {"desktopSessionCleanupPeriodDays": 7})
            self.assertEqual(
                _retention_of(
                    "claude-desktop", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("desktopSessionCleanupPeriodDays", 30))

    def test_managed_cleanup_applies_alone(self) -> None:
        # the managed file in the temporary folder holds a cleanup of 14: it applies alone to
        # claude-desktop although the person settings hold a desktop limit of 90 and a cleanup
        # of 60, and it is the value of claude-code as well
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {
                "cleanupPeriodDays": 60, "desktopSessionCleanupPeriodDays": 90})
            _write_settings(folder / "managed-settings.json", {"cleanupPeriodDays": 14})
            self.assertEqual(
                _retention_of(
                    "claude-desktop", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("cleanupPeriodDays", 14))
            self.assertEqual(
                _retention_of(
                    "claude-code", folder, {"claude-code": [str(config / "projects")]}),
                adapters.Retention("cleanupPeriodDays", 14))

    def test_managed_cleanup_without_desktop_setting(self) -> None:
        # the managed file holds a cleanup of 14 and no settings file holds a desktop value:
        # the managed cleanup applies alone
        with support.TemporaryFolder() as folder:
            _write_settings(folder / "managed-settings.json", {"cleanupPeriodDays": 14})
            self.assertEqual(
                _retention_of("claude-desktop", folder),
                adapters.Retention("cleanupPeriodDays", 14))

    def test_managed_settings_path(self) -> None:
        # the managed settings file of each system, as a pure path of that system; a pure path
        # reads no file
        found = claude_code.managed_settings_path("Windows")
        self.assertEqual(
            found, PureWindowsPath(r"C:\Program Files\ClaudeCode\managed-settings.json"))
        self.assertIsInstance(found, PureWindowsPath)
        self.assertNotIsInstance(found, Path)
        found = claude_code.managed_settings_path("Darwin")
        self.assertEqual(
            found, PurePosixPath("/Library/Application Support/ClaudeCode/managed-settings.json"))
        self.assertIsInstance(found, PurePosixPath)
        self.assertNotIsInstance(found, Path)
        found = claude_code.managed_settings_path("Linux")
        self.assertEqual(found, PurePosixPath("/etc/claude-code/managed-settings.json"))
        self.assertIsInstance(found, PurePosixPath)
        self.assertNotIsInstance(found, Path)

    def test_shorter_local_project_value_wins(self) -> None:
        # the person settings hold 30 and the local project settings of a folder of the
        # sessions hold 7: the shortest of the values in effect wins
        with support.TemporaryFolder() as folder:
            config = folder / "config"
            (config / "projects").mkdir(parents=True)
            _write_settings(config / "settings.json", {"cleanupPeriodDays": 30})
            work = folder / "work"
            _write_settings(work / ".claude" / "settings.local.json", {"cleanupPeriodDays": 7})
            self.assertEqual(
                _retention_of(
                    "claude-code", folder,
                    {"claude-code": [str(config / "projects")]}, [str(work)]),
                adapters.Retention("cleanupPeriodDays", 7))

    def test_precedence_inside_one_folder(self) -> None:
        # in the same folder the local settings hold 60 and the shared settings hold 7: the
        # local value is the one in effect for the folder, so the period is 60
        with support.TemporaryFolder() as folder:
            work = folder / "work"
            _write_settings(work / ".claude" / "settings.local.json", {"cleanupPeriodDays": 60})
            _write_settings(work / ".claude" / "settings.json", {"cleanupPeriodDays": 7})
            self.assertEqual(
                _retention_of("claude-code", folder, {}, [str(work)]),
                adapters.Retention("cleanupPeriodDays", 60))

    def test_missing_project_folder_is_skipped(self) -> None:
        # a folder of the sessions that no longer exists is skipped: no folder and no settings
        # file is created in it, and the default stays
        with support.TemporaryFolder() as folder:
            gone = folder / "gone"
            self.assertEqual(
                _retention_of("claude-code", folder, {}, [str(gone)]),
                adapters.Retention("cleanupPeriodDays", 30))
            self.assertFalse(gone.exists())

    def test_person_settings_follow_recorded_folder(self) -> None:
        # the machine records X/projects and CLAUDE_CONFIG_DIR names Y at run time: the
        # settings file of X gives the value, the one of Y never does
        with support.TemporaryFolder() as folder:
            recorded = folder / "recorded"
            (recorded / "projects").mkdir(parents=True)
            _write_settings(recorded / "settings.json", {"cleanupPeriodDays": 60})
            other = folder / "other"
            (other / "projects").mkdir(parents=True)
            _write_settings(other / "settings.json", {"cleanupPeriodDays": 7})
            self.assertEqual(
                _retention_of(
                    "claude-code", folder,
                    {"claude-code": [str(recorded / "projects")]},
                    environ={"CLAUDE_CONFIG_DIR": str(other)}),
                adapters.Retention("cleanupPeriodDays", 60))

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

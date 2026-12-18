"""Tests of the ingestion module: the record of the sources of one store, the sessions that an
ingestion reads, the warning for the events that the retention of an agent tool can have
deleted, the sessions with events held back that a report names, and the ingestion of the
native logs of all adapters into the store (architecture.md › Data flow, ingestion.md ›
Frequency)."""

import io
import json
import os
import unittest
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timedelta, timezone
from pathlib import Path
from platform import system as running_system
from typing import Any, NamedTuple
from unittest import mock

import support
from ai_effort_ledger import configuration, events, ingestion, platform, store
from ai_effort_ledger.adapters import (
    ClaudeCodeAdapter,
    ReadContext,
    ReadResult,
    Retention,
    SessionFiles,
)
from ai_effort_ledger.cli.output import Outcome, emit

READ_AT = "2026-11-20T12:00:00.000Z"
"""The instant that the tests record as the last ingestion of a folder of native logs."""
READ_BY = "0.1.1"
"""The version of the ledger that the tests record as the reader of each file, and that
selects the sessions to read."""


def write_log(path: Path, text: str) -> Path:
    """Write invented text to a file of native logs, creating the folders above it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def session_files(logs: Path, session_id: str, subagents: tuple[str, ...]) -> SessionFiles:
    """The files of one session of Claude Code in a folder of native logs: the file of the
    main agent and the file of each named subagent, inside the launch folder of the tests."""
    launch = logs / support.LAUNCH_FOLDER
    return SessionFiles(
        "claude-code",
        session_id,
        logs,
        launch / f"{session_id}.jsonl",
        {name: launch / session_id / "subagents" / f"agent-{name}.jsonl" for name in subagents},
    )


def one_subagent_session(base: Path) -> SessionFiles:
    """One session with a file of the main agent and a file of one subagent, written with
    invented text."""
    session = session_files(base / "logs", "session-one", ("alpha",))
    write_log(session.main, "records of the main agent, invented\n")
    write_log(session.subagents["alpha"], "records of the subagent, invented\n")
    return session


def session_paths(session: SessionFiles) -> list[Path]:
    """The files of the session: the file of the main agent when it exists, and the files of
    its subagents."""
    return [path for path in [session.main, *session.subagents.values()] if path is not None]


def state_with_files(session: SessionFiles) -> ingestion.SourcesState:
    """A state whose record holds every file of the session as the file is on the disk now,
    read by the version `READ_BY`, and the folder of the session as read at `READ_AT`."""
    state = ingestion.SourcesState()
    state.folders[str(session.folder)] = READ_AT
    for path in session_paths(session):
        state.files[str(path)] = ingestion.file_stamp(path)
        state.file_versions[str(path)] = READ_BY
    return state


class SessionsToRead(unittest.TestCase):
    """The sessions that one ingestion reads, and those it leaves at rest."""

    def test_changed_file_selects_its_whole_session(self) -> None:
        """A change of the size, or only of the time of change, of one subagent file selects
        the session, whose files are all read again; a file that the record holds and that is
        gone from the disk is a change too."""
        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [])
            # A longer subagent file is a change of size: the whole session is read again.
            write_log(session.subagents["alpha"],
                      "records of the subagent, invented\nmore invented records\n")
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [session])

        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            # The same size with a later time of change is a change too.
            stamp = state.files[str(session.subagents["alpha"])]
            os.utime(session.subagents["alpha"], ns=(stamp[1] + 1_000_000,) * 2)
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [session])

        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            # A file of the session that is gone is a change: the session is read again.
            session.subagents["alpha"].unlink()
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [session])

    def test_held_back_session_is_read_again(self) -> None:
        """A session whose events the machine holds back is read again even when none of its
        files changed since the last ingestion."""
        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            state.held_back[session.tool] = [session.session_id]
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [session])

    def test_purged_session_is_read_again(self) -> None:
        """A session that a purge with a corrected version names is read again when the
        machine has not applied the purge, even when none of its files changed."""
        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            purged = [(session.tool, session.session_id)]
            self.assertEqual(
                ingestion.sessions_to_read(state, [session], purged, READ_BY), [session])

    def test_unchanged_session_is_not_read(self) -> None:
        """A session whose files are all as the record holds them is left at rest, while a
        session that the record never saw is read."""
        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            other = session_files(base / "logs", "session-two", ())
            write_log(other.main, "records of the main agent, invented\n")
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [])
            self.assertEqual(
                ingestion.sessions_to_read(state, [session, other], [], READ_BY), [other])

    def test_file_read_by_an_older_version_is_read_again(self) -> None:
        """A file that an older version of the ledger read selects its session even when its
        size and its time of change are as the record holds them; a file recorded without a
        version, as version 0.1.0 records it, counts as read by an older version. A file
        that this version or a newer one read leaves the session at rest
        (architecture.md › Data flow, step 4)."""
        for recorded, selected in (
                (None, True), ("0.1.0", True), ("0.1.1.dev0", True), ("not a version", True),
                ("0.1.1", False), ("0.1.10", False), ("0.2.0.dev3", False)):
            with support.TemporaryFolder() as base:
                session = one_subagent_session(base)
                state = state_with_files(session)
                alpha = str(session.subagents["alpha"])
                if recorded is None:
                    del state.file_versions[alpha]
                else:
                    state.file_versions[alpha] = recorded
                self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY),
                                 [session] if selected else [], recorded)

    def test_a_writer_that_is_no_version_stops_the_selection(self) -> None:
        """A writer that is no version stops the selection with the `ValueError` of
        `version_key`, as an event that holds such a writer version is a broken line: it
        never counts every file as read by an older version, which would read them all at
        every ingestion. A recorded text that is no version counts as older alone: its file
        is read, and once the ingestion records the writer version, it is at rest."""
        with support.TemporaryFolder() as base:
            session = one_subagent_session(base)
            state = state_with_files(session)
            alpha = str(session.subagents["alpha"])
            state.file_versions[alpha] = "not a version"
            self.assertEqual(
                ingestion.sessions_to_read(state, [session], [], READ_BY), [session])
            state.file_versions[alpha] = READ_BY
            self.assertEqual(ingestion.sessions_to_read(state, [session], [], READ_BY), [])
            with self.assertRaises(ValueError):
                ingestion.sessions_to_read(state, [session], [], "not a version")

    def test_one_selected_copy_selects_every_copy_of_its_session(self) -> None:
        """Two folders of native logs hold copies of one session: when one copy is selected —
        a changed file, a file that the record never saw, a session held back or named by a
        purge — every copy of the session is selected, in the order of `found`
        (ingestion.md › Adapters)."""
        with support.TemporaryFolder() as base:
            first = session_files(base / "logs-a", "session-one", ())
            second = session_files(base / "logs-b", "session-one", ())
            other = session_files(base / "logs-b", "session-two", ())
            for session in (first, second, other):
                write_log(session.main, "records of the main agent, invented\n")
            found = [first, second, other]
            state = state_with_files(first)
            for path in (second.main, other.main):
                state.files[str(path)] = ingestion.file_stamp(path)
                state.file_versions[str(path)] = READ_BY
            self.assertEqual(ingestion.sessions_to_read(state, found, [], READ_BY), [])
            del state.files[str(second.main)]
            self.assertEqual(ingestion.sessions_to_read(state, found, [], READ_BY),
                             [first, second])
            state.files[str(second.main)] = ingestion.file_stamp(second.main)
            write_log(first.main, "records of the main agent, invented\nmore records\n")
            self.assertEqual(ingestion.sessions_to_read(state, found, [], READ_BY),
                             [first, second])
            state.files[str(first.main)] = ingestion.file_stamp(first.main)
            self.assertEqual(ingestion.sessions_to_read(
                state, found, [("claude-code", "session-one")], READ_BY), [first, second])
            state.held_back["claude-code"] = ["session-one"]
            self.assertEqual(ingestion.sessions_to_read(state, found, [], READ_BY),
                             [first, second])


class LostEvents(unittest.TestCase):
    """The warning for the native logs that the retention of an agent tool can have deleted."""

    def test_lost_events_after_long_gap(self) -> None:
        """A previous ingestion of the folder 40 days before now, with a retention of 30 days,
        gives a warning that names the folder, the earlier instant, and now."""
        with support.TemporaryFolder() as base:
            folder = str(base / "logs")
            state = ingestion.SourcesState()
            state.folders[folder] = "2026-10-01T12:00:00.000Z"
            retention = Retention("cleanupPeriodDays", 30)
            warning = ingestion.lost_events(
                state, folder, retention, support.utc("2026-11-10T12:00"))
            self.assertEqual(warning, {"code": "lost_events", "values": {
                "folder": folder,
                "from": "2026-10-01T12:00:00.000Z",
                "to": "2026-11-10T12:00:00.000Z",
            }})

    def test_lost_events_at_the_retention_edge(self) -> None:
        """A gap of exactly the retention period gives no warning; one day more gives one."""
        with support.TemporaryFolder() as base:
            folder = str(base / "logs")
            state = ingestion.SourcesState()
            state.folders[folder] = "2026-10-01T12:00:00.000Z"
            retention = Retention("cleanupPeriodDays", 30)
            self.assertIsNone(
                ingestion.lost_events(
                    state, folder, retention, support.utc("2026-10-31T12:00")))
            warning = ingestion.lost_events(
                state, folder, retention, support.utc("2026-11-01T12:00"))
            self.assertEqual(warning["values"]["from"], "2026-10-01T12:00:00.000Z")
            self.assertEqual(warning["values"]["to"], "2026-11-01T12:00:00.000Z")

    def test_no_lost_events_without_age_limit(self) -> None:
        """An agent tool with no age limit on its native logs deletes none: however long the
        gap since the previous ingestion, the ingestion gives no warning."""
        with support.TemporaryFolder() as base:
            folder = str(base / "logs")
            state = ingestion.SourcesState()
            state.folders[folder] = "2025-10-01T12:00:00.000Z"
            retention = Retention("desktopSessionCleanupPeriodDays", None)
            self.assertIsNone(
                ingestion.lost_events(
                    state, folder, retention, support.utc("2026-11-10T12:00")))

    def test_no_lost_events_at_first_ingestion(self) -> None:
        """The first ingestion of a folder has no earlier instant of the folder to measure a
        gap from: it gives no warning."""
        with support.TemporaryFolder() as base:
            folder = str(base / "logs")
            state = ingestion.SourcesState()
            self.assertIsNone(
                ingestion.lost_events(
                    state, folder, Retention("cleanupPeriodDays", 30),
                    support.utc("2026-11-10T12:00")))


class SourcesStateFile(unittest.TestCase):
    """The record of the sources in its file."""

    def test_saved_state_reads_back_the_same(self) -> None:
        """A saved state reads back with the same folders, files, held-back sessions, and
        applied purges, and the file names no null value."""
        with support.TemporaryFolder() as base:
            path = base / "machine" / "stores" / "1a2b3c4d5e6f7a8b" / "sources.json"
            state = ingestion.SourcesState(
                {"D:\\Work\\Logs": READ_AT},
                {"D:\\Work\\Logs\\one.jsonl": (1234, 1790000000000000000)},
                {"claude-code": ["session-one", "session-two"]},
                ["purge-one", "purge-two"],
                {"D:\\Work\\Logs\\one.jsonl": "0.1.1"})
            state.save(path)
            read = ingestion.SourcesState.load(path)
            self.assertEqual(read.file_versions, {"D:\\Work\\Logs\\one.jsonl": "0.1.1"})
            self.assertEqual(read.folders, {"D:\\Work\\Logs": READ_AT})
            self.assertEqual(read.files,
                             {"D:\\Work\\Logs\\one.jsonl": (1234, 1790000000000000000)})
            self.assertEqual(read.held_back, {"claude-code": ["session-one", "session-two"]})
            self.assertEqual(read.applied_purges, ["purge-one", "purge-two"])
            self.assertNotIn("null", path.read_text(encoding="utf-8"))

    def test_record_without_versions_reads_with_none(self) -> None:
        """A record that version 0.1.0 wrote names no version of any file: it reads with its
        files and no version, and a version of another shape stays out."""
        with support.TemporaryFolder() as base:
            path = base / "sources.json"
            path.write_text(json.dumps({
                "applied_purges": [], "folders": {"D:\\Work\\Logs": READ_AT},
                "files": {"D:\\Work\\Logs\\one.jsonl": [12, 34]}, "held_back": {}}),
                encoding="utf-8")
            read = ingestion.SourcesState.load(path)
            self.assertEqual(read.files, {"D:\\Work\\Logs\\one.jsonl": (12, 34)})
            self.assertEqual(read.file_versions, {})
            path.write_text(json.dumps({
                "file_versions": {"D:\\Work\\Logs\\one.jsonl": 11,
                                  "D:\\Work\\Logs\\two.jsonl": "0.1.1"}}),
                encoding="utf-8")
            read = ingestion.SourcesState.load(path)
            self.assertEqual(read.file_versions, {"D:\\Work\\Logs\\two.jsonl": "0.1.1"})

    def test_missing_file_reads_empty(self) -> None:
        """A state read from a path that holds no file yet is empty: the first ingestion of a
        store starts with nothing recorded."""
        with support.TemporaryFolder() as base:
            state = ingestion.SourcesState.load(
                base / "machine" / "stores" / "1a2b3c4d5e6f7a8b" / "sources.json")
            self.assertEqual(state.folders, {})
            self.assertEqual(state.files, {})
            self.assertEqual(state.held_back, {})
            self.assertEqual(state.applied_purges, [])

    def test_file_of_another_shape_reads_empty(self) -> None:
        """A file that holds no JSON document reads as an empty state, so that a write that
        stopped cannot stop the ingestions of the machine."""
        with support.TemporaryFolder() as base:
            path = base / "sources.json"
            path.write_text("not a json document\n", encoding="utf-8")
            state = ingestion.SourcesState.load(path)
            self.assertEqual(
                (state.folders, state.files, state.held_back, state.applied_purges),
                ({}, {}, {}, []))

    def test_save_replaces_the_file_in_one_step(self) -> None:
        """A save leaves no file beside the record in the folder, and a save over a record
        that exists replaces it whole: the record reads back with the new content."""
        with support.TemporaryFolder() as base:
            folder = base / "machine" / "stores" / "1a2b3c4d5e6f7a8b"
            path = folder / "sources.json"
            state = ingestion.SourcesState({"D:\\Work\\Logs": READ_AT})
            state.save(path)
            self.assertEqual(sorted(item.name for item in folder.iterdir()), ["sources.json"])
            state.files["D:\\Work\\Logs\\one.jsonl"] = (12, 34)
            state.save(path)
            read = ingestion.SourcesState.load(path)
            self.assertEqual(read.folders, {"D:\\Work\\Logs": READ_AT})
            self.assertEqual(read.files, {"D:\\Work\\Logs\\one.jsonl": (12, 34)})
            self.assertEqual(sorted(item.name for item in folder.iterdir()), ["sources.json"])

    def test_save_that_cannot_replace_keeps_the_record(self) -> None:
        """A replace that the operating system refuses past the limit stops the save and
        leaves the record as it was and no file beside it: the file of the record never holds
        half of a document."""
        with support.TemporaryFolder() as base:
            path = base / "sources.json"
            state = ingestion.SourcesState({"D:\\Work\\Logs": READ_AT})
            state.save(path)
            changed = ingestion.SourcesState({"D:\\Other\\Logs": READ_AT})
            with mock.patch("ai_effort_ledger.ingestion.state.os.replace",
                            side_effect=PermissionError()) as refused:
                with self.assertRaises(platform.LockUnavailable) as stopped:
                    changed.save(path, limit_seconds=0.0)
            self.assertTrue(refused.called)
            self.assertEqual(stopped.exception.code, "lock_unavailable")
            self.assertEqual(stopped.exception.values, {"path": str(path)})
            self.assertEqual(stopped.exception.exit_code, 1)
            self.assertEqual(sorted(item.name for item in base.iterdir()), ["sources.json"])
            self.assertEqual(ingestion.SourcesState.load(path).folders,
                             {"D:\\Work\\Logs": READ_AT})

    def test_save_retries_a_refused_replace(self) -> None:
        """A replace that the operating system refuses once is tried again after half a
        second and then succeeds: the record reads back with the new content and no file
        beside it stays."""
        with support.TemporaryFolder() as base:
            path = base / "sources.json"
            changed = ingestion.SourcesState({"D:\\Other\\Logs": READ_AT})
            attempts: list[Path] = []
            real_replace = os.replace
            def refuse_once(new_path: Path, target: Path) -> None:
                attempts.append(new_path)
                if len(attempts) == 1:
                    raise PermissionError()
                real_replace(new_path, target)
            with mock.patch("ai_effort_ledger.ingestion.state.os.replace",
                            side_effect=refuse_once):
                changed.save(path, limit_seconds=30.0)
            self.assertEqual(len(attempts), 2)
            self.assertEqual(sorted(item.name for item in base.iterdir()), ["sources.json"])
            self.assertEqual(ingestion.SourcesState.load(path).folders,
                             {"D:\\Other\\Logs": READ_AT})


class HeldBackSessions(unittest.TestCase):
    """The sessions with events held back that a report names."""

    def test_held_back_sessions_of_one_store(self) -> None:
        """The held-back sessions of the record of the store, each as its agent tool and its
        session identifier, read from the file below the identifier of the store folder."""
        with support.TemporaryFolder() as base:
            machine_folder = base / "machine"
            store_folder = base / "store"
            state = ingestion.SourcesState()
            state.held_back = {"claude-code": ["session-one", "session-two"],
                               "claude-desktop": ["session-three"]}
            state.save(ingestion.sources_path(machine_folder, store_folder, "Linux"))
            identifier = platform.store_identifier(store_folder, "Linux")
            self.assertTrue(
                (machine_folder / "stores" / identifier / "sources.json").is_file())
            self.assertEqual(
                ingestion.held_back_sessions(machine_folder, store_folder, "Linux"),
                {("claude-code", "session-one"), ("claude-code", "session-two"),
                 ("claude-desktop", "session-three")})

    def test_no_held_back_session_without_record(self) -> None:
        """A machine that holds no record of the sources of a store gives no held-back
        session, so that a report on it warns of nothing."""
        with support.TemporaryFolder() as base:
            self.assertEqual(
                ingestion.held_back_sessions(base / "machine", base / "store", "Linux"),
                set())


NOW = support.utc("2026-11-20T12:00")
"""The instant of every ingestion of the tests."""
LATER = support.utc("2026-11-21T08:00")
"""The instant at which the tests append the events that a command writes."""
SETTLE = 14400
"""The settle time of the person configuration of the tests, in seconds."""
MACHINE = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"
"""The machine identifier of the machine configuration of the tests."""
OTHER_MACHINE = "7f6e5d4c-3b2a-4c1d-8e9f-0a1b2c3d4e5f"
"""The machine identifier of another machine whose segment the tests write by hand."""
_PROMPT_AT = "2026-11-19T09:15:00.000Z"
"""The instant that the prompt records of the tests hold."""
_TOOL_AT = "2026-11-19T10:00:00.000Z"
_TOOL_LATER = "2026-11-19T10:05:00.000Z"
_UUID_ONE = "3f1c0000-0000-4000-8000-0000000000a1"
_UUID_TWO = "3f1c0000-0000-4000-8000-0000000000a2"
DEVELOPMENT = {"AI_EFFORT_LEDGER_DEVELOPMENT": "1"}
"""The environment of the ingestions of the tests, which lets the development version of the
package write to the store (architecture.md › Runtime)."""


class World(NamedTuple):
    """The folders of one ingestion of the tests: the home of the person, the machine-local
    data folder, the store folder, and the folder of native logs of Claude Code."""

    home: Path
    machine_folder: Path
    store_folder: Path
    logs: Path


def build_world(base: Path, store_name: str = "store") -> World:
    """The world of a test: a home with its `.claude/projects` folder, the machine-local data
    folder beside it, and the store folder named, all inside the temporary folder."""
    home = base / "home"
    (home / ".claude" / "projects").mkdir(parents=True)
    return World(home, base / "machine", base / store_name, home / ".claude" / "projects")


def person_with(
    rules: Sequence[configuration.CategoryRule] = (),
) -> configuration.PersonConfiguration:
    """The person configuration of the tests: no dated facts and no names, the settle time of
    the tests, and the category rules given."""
    return configuration.PersonConfiguration(
        time_zones=[], day_starts=[], projects=[], work_items=[], identity_rules=[],
        category_rules=list(rules), preferred_remotes=["origin"], settle_time=SETTLE, report={})


def machine_for(folders: Sequence[Path]) -> configuration.MachineConfiguration:
    """The machine configuration of the tests: the machine identifier of the tests and the
    folders of native logs of Claude Code given."""
    return configuration.MachineConfiguration(
        machine=MACHINE, installation=None, salt=None, store=None,
        native_logs={"claude-code": [str(folder) for folder in folders]})


def ingest(
    world: World,
    *,
    person: configuration.PersonConfiguration | None = None,
    machine: configuration.MachineConfiguration | None = None,
    now: datetime = NOW,
    environ: Mapping[str, str] | None = None,
    version: str | None = None,
) -> "ingestion.IngestionResult":
    """Run one ingestion of the world: an adapter of Claude Code whose managed settings file
    is in the home of the world, the folders of native logs that the machine configuration
    names, and an environment that lets the development version write when none is given."""
    return ingestion.run_ingestion(
        machine if machine is not None else machine_for([world.logs]),
        world.machine_folder,
        world.store_folder,
        person if person is not None else person_with(),
        [support.adapters_for_tests(world.home)],
        now,
        world.home,
        running_system(),
        environ if environ is not None else DEVELOPMENT,
        version)


def settle(paths: Sequence[Path]) -> None:
    """Give the files a time of change two settle times before the instant of the tests, so
    that a reading takes them as settled."""
    moment = NOW.timestamp() - 2 * SETTLE
    for path in paths:
        os.utime(path, (moment, moment))


def touch(paths: Sequence[Path]) -> None:
    """Give the files the instant of the tests as their time of change, so that a reading
    takes them as not settled yet."""
    for path in paths:
        os.utime(path, (NOW.timestamp(), NOW.timestamp()))


def prompt_of(uuid_value: str) -> dict:
    """A prompt record of the person of the tests."""
    return support.prompt_record("Invented prompt text.", _PROMPT_AT, uuid_value)


def write_prompt_session(logs: Path, cwd: Path, session_id: str = "session-one") -> Path:
    """Write a settled session that holds one prompt of the person into the folder of native
    logs, and give the path of its file."""
    support.write_session(logs, session_id, [prompt_of(_UUID_ONE)], {}, cwd)
    path = support.session_file(logs, session_id)
    settle([path])
    return path


def write_second_prompt(
    path: Path, logs: Path, cwd: Path, session_id: str = "session-one"
) -> None:
    """Write the session again with a second prompt of the person, and settle it."""
    support.write_session(logs, session_id, [prompt_of(_UUID_ONE), prompt_of(_UUID_TWO)], {}, cwd)
    settle([path])


def stored_events(store_folder: Path) -> list[events.Event]:
    """Every event that the segments of the store hold, in the order of their segments."""
    found = []
    for name in store.segment_names(store_folder):
        found.extend(events_of_segment(store_folder, name))
    return found


def events_of_segment(store_folder: Path, name: str) -> list[events.Event]:
    """The events that one segment holds, in the order of its lines."""
    found = []
    for line in store.read_lines(store_folder, name):
        decoded = events.decode_line(line.data)
        if decoded.event is not None:
            found.append(decoded.event)
    return found


def own_segment(store_folder: Path, machine: str) -> list[events.Event]:
    """The events of the segment of the machine for the month of the instant of the tests."""
    return events_of_segment(store_folder, f"segments/{machine}/2026-11.jsonl")


def purge_event(
    event_uid: str,
    keys: Sequence[events.EventKey],
    corrected: str | None = None,
    sessions: list[dict[str, str]] | None = None,
) -> events.Event:
    """A complete invented purge event that names the keys, its corrected version and its
    sessions when they are given."""
    event: events.Event = {
        "schema_version": events.SCHEMA_VERSION,
        "source": "ledger",
        "event_uid": event_uid,
        "timestamp": "2026-11-19T12:00:00.000Z",
        "ingested_at": "2026-11-19T12:00:00.000Z",
        "writer_version": "0.1.0",
        "actor": "human",
        "kind": "purge",
        "machine": MACHINE,
        "purge_reason": "correction",
        "purged_keys": [key.to_json() for key in keys],
    }
    if corrected is not None:
        event["corrected_version"] = corrected
    if sessions is not None:
        event["purged_sessions"] = sessions
    return event


def write_remote_repository(folder: Path) -> None:
    """Write a repository into the folder: a `.git` folder whose config names a remote of the
    repository (ADR 0004: no test runs git)."""
    git_folder = folder / ".git"
    git_folder.mkdir(parents=True)
    (git_folder / "config").write_text(
        '[remote "origin"]\n    url = https://Example.org/Example/Product.git\n',
        encoding="utf-8")


def write_root_repository(folder: Path) -> str:
    """Write a repository without a remote into the folder: one commit of invented content as
    its root, with `HEAD` and its reference pointing at it, and give the name of the commit."""
    git_folder = folder / ".git"
    git_folder.mkdir(parents=True)
    content = support.commit_object(support.TREE, [], "Invented root commit.")
    name = support.write_loose_object(git_folder, "commit", content)
    support.write_loose_ref(git_folder, "refs/heads/main", name)
    support.write_head(git_folder, "refs/heads/main")
    return name


def tool_warnings(result: "ingestion.IngestionResult") -> list[str]:
    """The tool names of the warnings about tool names that no table lists."""
    return [warning["values"]["tool"] for warning in result.warnings
            if warning["code"] == "unknown_tool_name"]


class AppendsAfterReading:
    """An adapter that reads as the adapter it wraps, and whose first reading then gives the
    agent tool the time to write to a file of the session: `append` runs once, after the
    reading returned and before the ingestion ends."""

    def __init__(self, inner: ClaudeCodeAdapter, append: Callable[[], None]) -> None:
        self._inner = inner
        self._append: Callable[[], None] | None = append

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def read_sessions(
        self, sessions: Sequence[SessionFiles], context: ReadContext
    ) -> ReadResult:
        """The reading of the wrapped adapter, then the one write of the agent tool."""
        result = self._inner.read_sessions(sessions, context)
        if self._append is not None:
            self._append()
            self._append = None
        return result


class RunIngestion(unittest.TestCase):
    """The ingestion of the native logs into the store, in the order of the eleven steps of
    the data flow (architecture.md › Data flow)."""

    def test_second_ingestion_adds_nothing(self) -> None:
        """A second ingestion whose only session did not change appends no event: the store
        keeps the events of the first one (product.md › Phase 1, acceptance criterion 1)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            first = ingest(world)
            second = ingest(world)
            stored = stored_events(world.store_folder)
        self.assertEqual(sum(result.new_events for result in first.sources), 1)
        self.assertEqual(sum(result.new_events for result in second.sources), 0)
        self.assertEqual(len(stored), 1)
        self.assertEqual(stored[0]["native_id"], _UUID_ONE)

    def test_events_get_repository_identity(self) -> None:
        """An event whose folder holds a repository with a remote stores the normalized remote
        as its `repo_hint` and `observed` as its `repo_basis`; a repository without a remote
        gives the identity of its root commit, which `repositories.json` keeps."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            product = world.home / "work" / "product"
            product.mkdir(parents=True)
            write_remote_repository(product)
            support.write_session(world.logs, "session-one", [prompt_of(_UUID_ONE)], {}, product)
            settle([support.session_file(world.logs, "session-one")])
            library = world.home / "work" / "library"
            library.mkdir()
            root_name = write_root_repository(library)
            support.write_session(world.logs, "session-two", [prompt_of(_UUID_TWO)], {}, library)
            settle([support.session_file(world.logs, "session-two")])
            ingest(world)
            stored = stored_events(world.store_folder)
            kept = json.loads(
                (world.machine_folder / "repositories.json").read_text(encoding="utf-8"))
        identities = {event["session_id"]: (event["repo_hint"], event["repo_basis"])
                      for event in stored}
        self.assertEqual(identities["session-one"], ("example.org/example/product", "observed"))
        self.assertEqual(identities["session-two"], ("root-commit:" + root_name, "observed"))
        self.assertEqual(list(kept.values()), [root_name])

    def test_cwd_with_non_ascii_letters(self) -> None:
        """A session whose folder has spaces and non-ASCII letters stores the folder text as
        it is, written as UTF-8 and never as an escape (Review Focus 2)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            folder = world.home / "work" / "Città Example"
            folder.mkdir(parents=True)
            write_prompt_session(world.logs, folder)
            result = ingest(world)
            stored = stored_events(world.store_folder)
            segment = world.store_folder / f"segments/{MACHINE}/2026-11.jsonl"
            line = segment.read_bytes()
        self.assertEqual(result.sources[0].new_events, 1)
        self.assertEqual(stored[0]["cwd"], str(folder))
        self.assertIn("Città Example".encode("utf-8"), line)
        self.assertNotIn(b"\\u", line)

    def test_store_folder_with_non_ascii_letters(self) -> None:
        """An ingestion into a store folder whose name has spaces and non-ASCII letters
        appends to the segment below it and records the sources beside it (Review Focus 2)."""
        with support.TemporaryFolder() as base:
            world = build_world(base, "Città Example Store")
            write_prompt_session(world.logs, world.home / "work")
            result = ingest(world)
            segment = world.store_folder / f"segments/{MACHINE}/2026-11.jsonl"
            stored = own_segment(world.store_folder, MACHINE)
            state = ingestion.SourcesState.load(
                ingestion.sources_path(world.machine_folder, world.store_folder,
                                       running_system()))
            self.assertTrue(segment.is_file())
            self.assertEqual([event["native_id"] for event in stored], [_UUID_ONE])
            self.assertEqual(state.folders, {str(world.logs): events.format_instant(NOW)})
        self.assertEqual(result.sources[0].new_events, 1)

    def test_missing_native_log_folder(self) -> None:
        """A folder of native logs that the machine configuration lists and that does not exist
        completes the ingestion with no new event for it, no stop, and its own instant recorded
        (Review Focus 4)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            gone = world.home / "gone"
            result = ingest(world, machine=machine_for([world.logs, gone]))
            state = ingestion.SourcesState.load(
                ingestion.sources_path(world.machine_folder, world.store_folder,
                                       running_system()))
        self.assertEqual([source.folder for source in result.sources],
                         [str(world.logs), str(gone)])
        self.assertEqual(result.sources[1],
                         ingestion.SourceResult("claude-code-jsonl", str(gone), 0, 0))
        self.assertEqual(sum(source.new_events for source in result.sources), 1)
        self.assertEqual(state.folders,
                         {str(world.logs): events.format_instant(NOW),
                          str(gone): events.format_instant(NOW)})

    def test_purged_key_is_not_appended(self) -> None:
        """A purge without a corrected version keeps its key out for good: an ingestion that
        reads the session again appends the new event and no copy of the purged key, whose
        copy leaves the segment of the machine (product.md › Phase 1, acceptance criterion 6;
        architecture.md › Data flow, step 10)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            path = write_prompt_session(world.logs, world.home / "work")
            first = ingest(world)
            key = events.EventKey("claude-code-jsonl", native_id=_UUID_ONE)
            store.append_events(world.store_folder, MACHINE,
                                [purge_event("purge-one", [key])], LATER)
            write_second_prompt(path, world.logs, world.home / "work")
            second = ingest(world)
            stored = stored_events(world.store_folder)
        self.assertEqual(first.sources[0].new_events, 1)
        self.assertEqual(second.sources[0].new_events, 1)
        self.assertEqual([event["kind"] for event in stored], ["purge", "prompt"])
        self.assertEqual(stored[1]["native_id"], _UUID_TWO)

    def test_corrected_version_brings_corrected_events(self) -> None:
        """A purge with a corrected version, followed by an ingestion with that version, gives
        the corrected events: the session is read again, the copy of the corrected version
        enters, the older copy leaves the segment, and the purge counts as applied
        (product.md › Phase 1, acceptance criterion 6)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            first = ingest(world, version="0.1.0")
            key = events.EventKey("claude-code-jsonl", native_id=_UUID_ONE)
            store.append_events(
                world.store_folder, MACHINE,
                [purge_event("purge-one", [key], corrected="0.2.0",
                             sessions=[{"tool": "claude-code", "session_id": "session-one"}])],
                LATER)
            second = ingest(world, version="0.2.0")
            third = ingest(world, version="0.2.0")
            copies = [event for event in stored_events(world.store_folder)
                      if event["kind"] != "purge"]
            state = ingestion.SourcesState.load(
                ingestion.sources_path(world.machine_folder, world.store_folder,
                                       running_system()))
        self.assertEqual(first.sources[0].new_events, 1)
        self.assertEqual(second.sources[0].new_events, 1)
        self.assertEqual(third.sources[0].new_events, 0)
        self.assertEqual(len(copies), 1)
        self.assertEqual(copies[0]["writer_version"], "0.2.0")
        self.assertEqual(state.applied_purges, ["purge-one"])

    def test_blocked_copies_leave_own_segments(self) -> None:
        """Step 10 removes the copies that a purge blocks from the segments of the machine,
        and leaves the copy in the segment of another machine untouched."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            ingest(world, version="0.1.0")
            key = events.EventKey("claude-code-jsonl", native_id=_UUID_ONE)
            store.append_events(world.store_folder, MACHINE,
                                [purge_event("purge-one", [key])], LATER)
            copy = dict(own_segment(world.store_folder, MACHINE)[0])
            copy["machine"] = OTHER_MACHINE
            store.append_events(world.store_folder, OTHER_MACHINE, [copy], LATER)
            second = ingest(world)
            mine = own_segment(world.store_folder, MACHINE)
            others = own_segment(world.store_folder, OTHER_MACHINE)
        self.assertEqual(second.sources[0].new_events, 0)
        self.assertEqual([event["kind"] for event in mine], ["purge"])
        self.assertEqual([event["native_id"] for event in others], [_UUID_ONE])

    def test_unknown_tool_warns_once_unless_category_rule(self) -> None:
        """One warning for each tool name that no table of its adapter lists, once however
        many records of the reading name it, and none when a category rule matches the name
        (ingestion.md › Adapters)."""
        records = [
            support.tool_use("mcp__invented__lookup", "toolu_1", {"file_path": "invented"},
                             _TOOL_AT, _UUID_ONE, "msg_tool_01"),
            support.tool_use("mcp__invented__lookup", "toolu_2", {"file_path": "invented"},
                             _TOOL_LATER, _UUID_TWO, "msg_tool_02"),
        ]
        with support.TemporaryFolder() as base:
            world = build_world(base)
            support.write_session(world.logs, "session-one", records, {}, world.home / "work")
            settle([support.session_file(world.logs, "session-one")])
            warned = ingest(world)
        self.assertEqual(tool_warnings(warned), ["mcp__invented__lookup"])
        self.assertEqual(warned.sources[0].new_events, 4)
        with support.TemporaryFolder() as base:
            world = build_world(base)
            support.write_session(world.logs, "session-one", records, {}, world.home / "work")
            settle([support.session_file(world.logs, "session-one")])
            ruled = ingest(world, person=person_with(
                [configuration.CategoryRule("mcp__*", "other", 1)]))
        self.assertEqual(tool_warnings(ruled), [])
        self.assertEqual(ruled.sources[0].new_events, 4)

    def test_key_already_stored_is_not_appended(self) -> None:
        """The store holds one copy of each key: a session read again gives no second copy of
        a key that the store holds, and a session read for the first time gives no copy when
        the store holds the key in the segment of another machine."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            path = write_prompt_session(world.logs, world.home / "work")
            ingest(world)
            write_second_prompt(path, world.logs, world.home / "work")
            second = ingest(world)
            mine = own_segment(world.store_folder, MACHINE)
        self.assertEqual([event.get("native_id") for event in mine], [_UUID_ONE, _UUID_TWO])
        self.assertEqual(second.sources[0].new_events, 1)
        with support.TemporaryFolder() as base:
            world = build_world(base)
            path = write_prompt_session(world.logs, world.home / "work")
            ingest(world)
            stored = own_segment(world.store_folder, MACHINE)[0]
            (world.store_folder / f"segments/{MACHINE}/2026-11.jsonl").unlink()
            copy = dict(stored)
            copy["machine"] = OTHER_MACHINE
            store.append_events(world.store_folder, OTHER_MACHINE, [copy], LATER)
            write_second_prompt(path, world.logs, world.home / "work")
            again = ingest(world)
            held = [event for event in stored_events(world.store_folder)
                    if event.get("native_id") == _UUID_ONE]
            mine = own_segment(world.store_folder, MACHINE)
        self.assertEqual(again.sources[0].new_events, 1)
        self.assertEqual(len(held), 1)
        self.assertEqual(held[0]["machine"], OTHER_MACHINE)
        self.assertEqual([event.get("native_id") for event in mine], [_UUID_TWO])

    def test_development_version_needs_variable(self) -> None:
        """A version with a development mark writes to the store only when the environment
        gives `AI_EFFORT_LEDGER_DEVELOPMENT` as `1`: the ingestion stops with
        `development_version` before it takes the lock, and runs with the variable set."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            with self.assertRaises(ingestion.DevelopmentVersion) as stopped:
                ingest(world, version="0.1.0.dev0", environ={})
            self.assertEqual(stopped.exception.code, "development_version")
            self.assertEqual(stopped.exception.values, {})
            self.assertEqual(stopped.exception.exit_code, 1)
            self.assertFalse((world.machine_folder / "stores").exists())
            allowed = ingest(world, version="0.1.0.dev0",
                             environ={"AI_EFFORT_LEDGER_DEVELOPMENT": "1"})
        self.assertEqual(sum(result.new_events for result in allowed.sources), 1)

    def test_default_version_is_the_version_of_the_package(self) -> None:
        """With no version given, the ingestion takes the version of the package (ADR 0015):
        a development mark on it stops the ingestion without the variable, and a release
        version writes without the variable and is the writer version of the new events. The
        test gives the version of the package itself, because the installed package carries a
        development mark only between two releases (architecture.md › Release)."""
        package_version = "ai_effort_ledger.ingestion.run.writer_version"
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_prompt_session(world.logs, world.home / "work")
            with mock.patch(package_version, return_value="0.1.1.dev0"):
                with self.assertRaises(ingestion.DevelopmentVersion):
                    ingest(world, environ={})
            self.assertFalse((world.machine_folder / "stores").exists())
            with mock.patch(package_version, return_value="0.1.1"):
                written = ingest(world, environ={})
            mine = own_segment(world.store_folder, MACHINE)
        self.assertEqual(sum(result.new_events for result in written.sources), 1)
        self.assertEqual([event["writer_version"] for event in mine], ["0.1.1"])

    def test_a_newer_version_reads_again_what_an_older_one_read(self) -> None:
        """A store that version 0.1.0 ingested, with a record of the sources that names no
        version, gains exactly the advisor outputs at the next ingestion of version 0.1.1,
        although no file changed: the lines already stored stay byte for byte, and only new
        keys enter (architecture.md › Data flow, step 4; product.md, acceptance criterion 2).
        The ingestion after it reads nothing again. The test stands in for the adapter of
        0.1.0 by turning off the advisor outputs of the mapping."""
        package_version = "ai_effort_ledger.ingestion.run.writer_version"
        no_advisors = "ai_effort_ledger.adapters.claude_code.mapping._merge_advisors"
        response = support.output_record("Invented advised text.", _TOOL_AT, _UUID_TWO,
                                         "msg_advised_01")
        response["message"]["usage"] = {
            "input_tokens": 5, "output_tokens": 3,
            "output_tokens_details": {"thinking_tokens": 1},
            "iterations": [
                {"type": "message", "input_tokens": 5, "output_tokens": 3},
                {"type": "advisor_message", "model": "Invented-Advisor-Model",
                 "input_tokens": 40, "output_tokens": 6},
            ]}
        with support.TemporaryFolder() as base:
            world = build_world(base)
            support.write_session(world.logs, "session-one",
                                  [prompt_of(_UUID_ONE), response], {}, world.home / "work")
            settle([support.session_file(world.logs, "session-one")])
            with mock.patch(package_version, return_value="0.1.0"), \
                    mock.patch(no_advisors, return_value=None):
                first = ingest(world, environ={})
            record = ingestion.sources_path(
                world.machine_folder, world.store_folder, running_system())
            document = json.loads(record.read_text(encoding="utf-8"))
            self.assertEqual(list(document["file_versions"].values()), ["0.1.0"])
            del document["file_versions"]
            record.write_text(json.dumps(document), encoding="utf-8")
            segment = world.store_folder / f"segments/{MACHINE}/2026-11.jsonl"
            before = segment.read_bytes()
            with mock.patch(package_version, return_value="0.1.1"):
                second = ingest(world, environ={})
            after = segment.read_bytes()
            with mock.patch(package_version, return_value="0.1.1"):
                third = ingest(world, environ={})
            final = segment.read_bytes()
            versions = json.loads(record.read_text(encoding="utf-8"))["file_versions"]
        self.assertEqual(sum(result.new_events for result in first.sources), 2)
        self.assertTrue(after.startswith(before))
        added = [events.decode_line(line).event for line in after[len(before):].splitlines()]
        self.assertEqual([(event["kind"], event["native_id"], event["model"],
                           event["tokens"], event["writer_version"]) for event in added],
                         [("agent_output", "msg_advised_01:advisor:0",
                           "Invented-Advisor-Model", {"input": 40, "output": 6}, "0.1.1")])
        self.assertEqual(sum(result.new_events for result in second.sources), 1)
        self.assertEqual(sum(result.new_events for result in third.sources), 0)
        self.assertEqual(final, after)
        self.assertEqual(list(versions.values()), ["0.1.1"])

    def test_counts_by_folder(self) -> None:
        """One result per folder of native logs, in the order of the machine configuration,
        with its new events and its sessions held back: a settled session counts its events,
        a held-back session counts itself and no event."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            more = world.home / ".claude" / "more-projects"
            more.mkdir(parents=True)
            write_prompt_session(world.logs, world.home / "work")
            support.write_session(more, "session-two",
                                  [support.tool_use("Edit", "toolu_1",
                                                    {"file_path": "invented.py"}, _TOOL_AT,
                                                    _UUID_TWO, "msg_tool_01")],
                                  {}, world.home / "work")
            touch([support.session_file(more, "session-two")])
            result = ingest(world, machine=machine_for([world.logs, more]))
        self.assertEqual(len(result.sources), 2)
        self.assertEqual(result.sources[0],
                         ingestion.SourceResult("claude-code-jsonl", str(world.logs), 1, 0))
        self.assertEqual(result.sources[1],
                         ingestion.SourceResult("claude-code-jsonl", str(more), 0, 1))

    def test_held_back_session_counts_for_retention(self) -> None:
        """The retention reads the project settings of the folder of a session it holds back
        too: the local setting of 7 days of its folder wins over the person setting of 30, so
        a gap of 10 days warns of lost events (ruled 2026-11-20)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            (world.logs.parent / "settings.json").write_text(
                '{"cleanupPeriodDays": 30}\n', encoding="utf-8")
            product = world.home / "work" / "product"
            (product / ".claude").mkdir(parents=True)
            (product / ".claude" / "settings.local.json").write_text(
                '{"cleanupPeriodDays": 7}\n', encoding="utf-8")
            support.write_session(world.logs, "session-one",
                                  [support.tool_use("Edit", "toolu_1",
                                                    {"file_path": "invented.py"}, _TOOL_AT,
                                                    _UUID_ONE, "msg_tool_01")],
                                  {}, product)
            touch([support.session_file(world.logs, "session-one")])
            previous = ingestion.SourcesState()
            previous.folders[str(world.logs)] = "2026-11-10T12:00:00.000Z"
            previous.save(ingestion.sources_path(world.machine_folder, world.store_folder,
                                                 running_system()))
            result = ingest(world)
        self.assertEqual(result.sources[0],
                         ingestion.SourceResult("claude-code-jsonl", str(world.logs), 0, 1))
        lost = [warning for warning in result.warnings if warning["code"] == "lost_events"]
        self.assertEqual(lost, [{"code": "lost_events", "values": {
            "folder": str(world.logs),
            "from": "2026-11-10T12:00:00.000Z",
            "to": events.format_instant(NOW)}}])

    def test_a_folder_two_tools_record_is_read_once(self) -> None:
        """A machine configuration that records one folder of native logs for two agent
        tools of one adapter reads the folder once, for the first tool of the adapter, and
        gives one result for the folder, with a warning that names the folder and both
        tools: a wrong recording of the machine configuration must be loud, never a doubled
        reading of the same sessions (ingestion.md › Adapters)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            folder = world.home / "recorded-twice"
            (folder / ".claude" / "projects").mkdir(parents=True)
            support.write_session(folder, "session-one", [prompt_of(_UUID_ONE)], {},
                                  world.home / "work")
            support.write_session(folder / ".claude" / "projects", "session-one",
                                  [prompt_of(_UUID_ONE)], {}, world.home / "work")
            settle([support.session_file(folder, "session-one"),
                    support.session_file(folder / ".claude" / "projects", "session-one")])
            machine = configuration.MachineConfiguration(
                machine=MACHINE, installation=None, salt=None, store=None,
                native_logs={"claude-code": [str(folder)],
                             "claude-desktop": [str(folder)]})
            result = ingest(world, machine=machine)
            stored = stored_events(world.store_folder)
        self.assertEqual(len(result.sources), 1)
        self.assertEqual(result.sources[0],
                         ingestion.SourceResult("claude-code-jsonl", str(folder), 1, 0))
        self.assertEqual(len(stored), 1)
        self.assertEqual(stored[0]["tool"], "claude-code")
        self.assertEqual(result.warnings, [{"code": "ambiguous_folder", "values": {
            "folder": str(folder), "tools": ["claude-code", "claude-desktop"]}}])

    def test_held_back_events_enter_at_the_first_ingestion_after_the_settle_time(self) -> None:
        """A session whose file is not settled holds its last response back; the first
        ingestion after the settle time reads the session again, although its file did not
        change, and stores the response (ingestion.md › Frequency)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            support.write_session(world.logs, "session-one", [
                prompt_of(_UUID_ONE),
                support.output_record("Invented answer.", _TOOL_AT, _UUID_TWO, "msg_last_01")],
                {}, base / "work")
            path = support.session_file(world.logs, "session-one")
            settle([path])
            changed = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
            first = ingest(world, now=changed + timedelta(seconds=SETTLE - 1))
            count = len(support.stored_events(world.store_folder))
            second = ingest(world, now=changed + timedelta(seconds=3 * SETTLE))
            stored = support.stored_events(world.store_folder)
        self.assertEqual(first.sources[0].sessions_held_back, 1)
        self.assertEqual(second.sources[0].sessions_held_back, 0)
        self.assertGreater(len(stored), count)

    def test_a_later_copy_of_a_response_line_does_not_change_the_stored_response(self) -> None:
        """A response of the main agent is complete once a later record of the agent exists; a
        copy of its last line that the file of a forked agent writes later, with a larger
        usage, gives that usage only to an ingestion that finds the copy before the response is
        stored: the stored response keeps its usage (ingestion.md › Adapters)."""
        call = support.tool_use("Read", "toolu_late_copy", {"file_path": "invented.txt"},
                                _TOOL_AT, _UUID_TWO, "msg_late_copy")
        call["message"]["usage"] = {"output_tokens": 11}
        result = support.tool_result_record(
            "toolu_late_copy", "2026-11-19T10:00:01.000Z", "3f1c0000-0000-4000-8000-0000000000a3")
        copy = dict(call, agentId="acompact-5e1f", isSidechain=True)
        copy["message"] = dict(call["message"], stop_reason="tool_use",
                               usage={"output_tokens": 217})
        summary = support.output_record("Invented summary of the forked agent.", _TOOL_LATER,
                                        "3f1c0000-0000-4000-8000-0000000000a4", "msg_late_own")
        summary["agentId"] = "acompact-5e1f"
        forked = {"acompact-5e1f": [copy, summary]}

        def main_usages(world: World) -> list[Any]:
            return [event.get("tokens") for event in stored_events(world.store_folder)
                    if event["kind"] == "agent_output" and event["agent_id"] != "acompact-5e1f"]

        usages = []
        with support.TemporaryFolder() as base:
            for copy_at_first in (False, True):
                world = build_world(base / str(copy_at_first))
                work = world.home / "work"
                support.write_session(world.logs, "session-one", [prompt_of(_UUID_ONE), call,
                                      result], forked if copy_at_first else {}, work)
                main = support.session_file(world.logs, "session-one")
                touch([main])
                ingest(world)
                first = main_usages(world)
                support.write_session(world.logs, "session-one", [], forked, work)
                settle([main, *main.parent.glob("session-one/subagents/*.jsonl")])
                later = ingest(world)
                read_again = sum(source.new_events for source in later.sources) > 0
                usages.append((first, main_usages(world), read_again))
        self.assertEqual(usages, [
            ([{"output": 11}], [{"output": 11}], True),
            ([{"output": 217}], [{"output": 217}], True),
        ])

    def test_a_record_appended_during_the_reading_enters_at_the_next_ingestion(self) -> None:
        """A record that the agent tool appends to a file after the adapter read it, before
        the ingestion ends, changes the size that the ingestion recorded before the reading,
        so the next ingestion reads the file again and stores the event of the record
        (ingestion.md › Frequency; architecture.md › Data flow, step 4)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            work = world.home / "work"
            path = write_prompt_session(world.logs, work)
            adapter = AppendsAfterReading(
                support.adapters_for_tests(world.home),
                lambda: write_second_prompt(path, world.logs, work))
            stored = []
            for _ in range(2):
                ingestion.run_ingestion(
                    machine_for([world.logs]), world.machine_folder, world.store_folder,
                    person_with(), [adapter], NOW, world.home, running_system(), DEVELOPMENT)
                stored.append({event["native_id"] for event in stored_events(world.store_folder)})
        self.assertEqual(stored[0], {_UUID_ONE})
        self.assertEqual(stored[1], {_UUID_ONE, _UUID_TWO})

    def test_a_session_without_a_main_file_is_recorded(self) -> None:
        """A session whose agent tool wrote only the file of a subagent is read, and the
        record of the sources holds that file with its size and its time of change; the main
        file that does not exist is not recorded (ingestion.md › Frequency)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            support.write_session(world.logs, "session-two", [], {"b2": [prompt_of(_UUID_ONE)]},
                                  world.home / "work")
            subagent = (world.logs / support.LAUNCH_FOLDER / "session-two" / "subagents"
                        / "agent-b2.jsonl")
            settle([subagent])
            stamp = ingestion.file_stamp(subagent)
            ingest(world)
            state = ingestion.SourcesState.load(ingestion.sources_path(
                world.machine_folder, world.store_folder, running_system()))
        self.assertEqual(state.files, {str(subagent): stamp})


_COPY_RECORDS = {
    1: ("prompt", "09:15"), 2: ("output", "09:16"), 3: ("prompt", "09:45"),
    4: ("prompt", "10:15"), 5: ("output", "10:16"), 6: ("prompt", "10:45"),
    11: ("prompt", "09:25"), 12: ("output", "09:26"), 13: ("prompt", "09:55"),
    14: ("prompt", "10:35"), 15: ("output", "10:36"),
}
"""The records of the cases of one session identifier in two folders, by their number: each
an invented prompt or output with its own native identifier and its own instant."""


def copy_record(number: int) -> dict:
    """The record of the given number of `_COPY_RECORDS`."""
    kind, clock = _COPY_RECORDS[number]
    instant = f"2026-11-19T{clock}:00.000Z"
    uuid_value = f"3f1c0000-0000-4000-8000-0000000012{number:02d}"
    if kind == "prompt":
        return support.prompt_record(f"Invented prompt {number}.", instant, uuid_value)
    return support.output_record(f"Invented output {number}.", instant, uuid_value,
                                 f"msg_copy_{number}")


def write_copy(folder: Path, numbers: Sequence[int], launch: str = support.LAUNCH_FOLDER,
               cwd: Path | None = None) -> Path:
    """Write one copy of the session `session-one` with the records of the numbers into a
    launch folder of a folder of native logs, settle its file, and give the launch folder.
    The records take the `cwd` given, or a working folder beside the folder of native logs;
    two copies of one session take the same, because a copy holds the same records."""
    support.write_session(folder, "session-one", [copy_record(n) for n in numbers], {},
                          folder.parent / "work" if cwd is None else cwd,
                          launch_folder=launch)
    settle([folder / launch / "session-one.jsonl"])
    return folder / launch


def counts_of(result: "ingestion.IngestionResult") -> list[tuple[str, int, int]]:
    """The folder, the new events, and the sessions held back of each row of the sources."""
    return [(row.folder, row.new_events, row.sessions_held_back) for row in result.sources]


def exit_code_of(result: "ingestion.IngestionResult") -> int:
    """The exit code that `ingest` gives for the warnings of the ingestion."""
    return emit(Outcome({}, result.warnings, [], False), "ingest", False, "en",
                io.StringIO(), io.StringIO())


def pair_warning(code: str, first: Path, second: Path) -> dict:
    """The warning of one pair of copies of the session `session-one`."""
    return {"code": code, "values": {"session_id": "session-one", "first": str(first),
                                     "second": str(second)}}


def rows_and_keys(world: World) -> tuple[int, int]:
    """The number of rows of the store, each copy of a key on its own, and of event keys."""
    stored = support.stored_events(world.store_folder)
    return len(stored), len({events.event_key(event) for event, _ in stored})


def write_records(folder: Path, launch: str, records: Sequence[dict],
                  active: bool = False,
                  subagents: Mapping[str, Sequence[dict]] | None = None) -> Path:
    """Write one copy of the session `session-one` with the records given, and the file of
    each subagent given, into a launch folder of a folder of native logs, settled unless
    `active`, and give the launch folder."""
    support.write_session(folder, "session-one", records, subagents or {},
                          folder.parent / "work", launch_folder=launch)
    files = [folder / launch / "session-one" / "subagents" / f"agent-{name}.jsonl"
             for name in subagents or {}]
    (touch if active else settle)([folder / launch / "session-one.jsonl", *files])
    return folder / launch


def response_lines(message_id: str, outputs: Sequence[int]) -> list[dict]:
    """The lines of one response under one native identifier, one by content block a minute
    apart from 09:16, each with its own `uuid` and its output tokens; the text is invented."""
    lines = []
    for number, tokens in enumerate(outputs):
        instant = f"2026-11-19T09:{16 + number:02d}:00.000Z"
        record = support.output_record(f"Invented block {number}.", instant,
                                       f"3f1c0000-0000-4000-8000-0000000013{number:02d}",
                                       message_id)
        record["message"]["usage"] = {"input_tokens": 3, "output_tokens": tokens}
        lines.append(record)
    return lines


def stored_outputs(world: World) -> list[int]:
    """The output tokens of each `agent_output` of the store, in the order of the segments."""
    return [event["tokens"]["output"] for event, _ in support.stored_events(world.store_folder)
            if event["kind"] == "agent_output"]


class OneSessionInTwoFolders(unittest.TestCase):
    """One session identifier that two folders of one agent tool hold: every copy is read,
    one event by event key enters the store, each new event counts for the folder that
    holds its copy, and the event keys of each pair of copies decide the warning
    (ingestion.md › Adapters; command-line.md › Exit codes)."""

    def test_one_copy_changes_nothing(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_copy(world.logs, (1, 2, 3, 4, 5), "launch-a")
            result = ingest(world)
            self.assertEqual(counts_of(result), [(str(world.logs), 5, 0)])
            self.assertEqual(result.warnings, [])
            self.assertEqual(exit_code_of(result), 0)
            self.assertEqual(rows_and_keys(world), (5, 5))

    def test_two_launch_folders_with_the_same_events(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            first = write_copy(world.logs, (1, 2, 3), "launch-a")
            second = write_copy(world.logs, (1, 2, 3), "launch-b")
            result = ingest(world)
            self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("ambiguous_session_folder", first, second)])
            self.assertEqual(exit_code_of(result), 0)
            self.assertEqual(rows_and_keys(world), (3, 3))
            again = ingest(world)
            self.assertEqual(counts_of(again), [(str(world.logs), 0, 0)])
            self.assertEqual(again.warnings, [])
            self.assertEqual(exit_code_of(again), 0)
            self.assertEqual(rows_and_keys(world), (3, 3))
            write_copy(world.logs, (1, 2, 3, 4, 5), "launch-a")
            write_copy(world.logs, (1, 2, 3, 4, 5), "launch-b")
            both = ingest(world)
            self.assertEqual(counts_of(both), [(str(world.logs), 2, 0)])
            self.assertEqual(both.warnings,
                             [pair_warning("ambiguous_session_folder", first, second)])
            self.assertEqual(exit_code_of(both), 0)
            self.assertEqual(rows_and_keys(world), (5, 5))

    def test_the_copy_that_gains_events_holds_the_other(self) -> None:
        for gains in ("launch-b", "launch-a"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_copy(world.logs, (1, 2, 3), "launch-a")
                write_copy(world.logs, (1, 2, 3), "launch-b")
                ingest(world)
                write_copy(world.logs, (1, 2, 3, 4, 5), gains)
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 2, 0)], gains)
                self.assertEqual(result.warnings, [], gains)
                self.assertEqual(exit_code_of(result), 0, gains)
                self.assertEqual(rows_and_keys(world), (5, 5), gains)

    def test_two_launch_folders_that_differ(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            first = write_copy(world.logs, (1, 2, 3), "launch-a")
            second = write_copy(world.logs, (11, 12, 13), "launch-b")
            result = ingest(world)
            self.assertEqual(counts_of(result), [(str(world.logs), 6, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("session_copies_differ", first, second)])
            self.assertEqual(exit_code_of(result), 3)
            self.assertEqual(rows_and_keys(world), (6, 6))
            again = ingest(world)
            self.assertEqual(counts_of(again), [(str(world.logs), 0, 0)])
            self.assertEqual(again.warnings, [])
            self.assertEqual(exit_code_of(again), 0)

    def test_copies_that_gain_events_of_their_own(self) -> None:
        """Both copies give the same three events, then each gains two of its own: the
        second ingestion stores the four new events of both, and the warning names the
        copies by the order of the launch folder names, never by the gains."""
        for gains_a, gains_b in (((4, 5), (14, 15)), ((14, 15), (4, 5))):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_copy(world.logs, (1, 2, 3), "launch-a")
                write_copy(world.logs, (1, 2, 3), "launch-b")
                ingest(world)
                first = write_copy(world.logs, (1, 2, 3, *gains_a), "launch-a")
                second = write_copy(world.logs, (1, 2, 3, *gains_b), "launch-b")
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 4, 0)], gains_a)
                self.assertEqual(result.warnings,
                                 [pair_warning("session_copies_differ", first, second)])
                self.assertEqual(exit_code_of(result), 3, gains_a)
                self.assertEqual(rows_and_keys(world), (7, 7), gains_a)

    def test_two_recorded_folders_count_for_the_folder_of_each_copy(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            first, second = base / "projects-a", base / "projects-b"
            write_copy(first, (1, 2, 3))
            write_copy(second, (1, 2, 3))
            machine = machine_for([first, second])
            result = ingest(world, machine=machine)
            self.assertEqual(counts_of(result), [(str(first), 3, 0), (str(second), 0, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("ambiguous_session_folder", first, second)])
            self.assertEqual(exit_code_of(result), 0)
        for gains, expected in ((1, [0, 2]), (0, [2, 0])):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                folders = [base / "projects-a", base / "projects-b"]
                for folder in folders:
                    write_copy(folder, (1, 2, 3))
                machine = machine_for(folders)
                ingest(world, machine=machine)
                write_copy(folders[gains], (1, 2, 3, 4, 5))
                result = ingest(world, machine=machine)
                self.assertEqual(counts_of(result),
                                 [(str(folders[0]), expected[0], 0),
                                  (str(folders[1]), expected[1], 0)], gains)
                self.assertEqual(result.warnings, [], gains)
                self.assertEqual(exit_code_of(result), 0, gains)
                self.assertEqual(rows_and_keys(world), (5, 5), gains)

    def test_two_recorded_folders_that_differ(self) -> None:
        with support.TemporaryFolder() as base:
            world = build_world(base)
            first, second = base / "projects-a", base / "projects-b"
            write_copy(first, (1,))
            write_copy(second, (1,))
            machine = machine_for([first, second])
            ingest(world, machine=machine)
            write_copy(second, (11,))
            result = ingest(world, machine=machine)
            self.assertEqual(counts_of(result), [(str(first), 0, 0), (str(second), 1, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("session_copies_differ", first, second)])
            self.assertEqual(exit_code_of(result), 3)
            self.assertEqual(rows_and_keys(world), (2, 2))

    def test_a_copy_stopped_in_a_response_gives_the_whole_response(self) -> None:
        """A copy stopped after the first line of a response and a later copy with the whole
        response and a later prompt: in two launch folders, whichever name comes first, and
        in two recorded folders, whichever the machine configuration lists first, the stored
        response is the event of the copy with more lines of it, the pair warns nothing, and
        the figures are complete (ingestion.md › Adapters)."""
        stopped = [copy_record(1), *response_lines("msg_copy_streamed", (5,))]
        later = [copy_record(1), *response_lines("msg_copy_streamed", (5, 50)), copy_record(3)]
        for stopped_at in ("launch-a", "launch-b"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, stopped_at, stopped)
                write_records(world.logs, "launch-b" if stopped_at == "launch-a" else "launch-a",
                              later)
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)], stopped_at)
                self.assertEqual(result.warnings, [], stopped_at)
                self.assertEqual(exit_code_of(result), 0, stopped_at)
                self.assertEqual(stored_outputs(world), [50], stopped_at)
        for stopped_in, expected in ((0, [1, 2]), (1, [3, 0])):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                folders = [base / "projects-a", base / "projects-b"]
                write_records(folders[stopped_in], support.LAUNCH_FOLDER, stopped)
                write_records(folders[1 - stopped_in], support.LAUNCH_FOLDER, later)
                result = ingest(world, machine=machine_for(folders))
                self.assertEqual(counts_of(result), [(str(folder), new, 0) for folder, new in
                                                     zip(folders, expected)], stopped_in)
                self.assertEqual(result.warnings, [], stopped_in)
                self.assertEqual(exit_code_of(result), 0, stopped_in)
                self.assertEqual(stored_outputs(world), [50], stopped_in)

    def test_a_copy_stopped_between_a_call_and_its_result_is_behind_the_other(self) -> None:
        """A copy that holds a use of a tool of the edit category without its result, and a
        copy with the result, in either order of the launch folder names: the stored call is
        the event of the copy with the result, with its size counters, and the pair warns
        nothing."""
        call = support.tool_use(
            "Edit", "toolu_invented_edit",
            {"file_path": "D:\\Work\\Product\\invented.py", "old_string": "alpha",
             "new_string": "beta"},
            "2026-11-19T10:00:00.000Z", _UUID_ONE, "msg_copy_edit")
        result_record = support.tool_result_record(
            "toolu_invented_edit", _TOOL_LATER, _UUID_TWO,
            {"structuredPatch": [{"lines": ["-alpha", "+beta"]}]})
        for stopped_at in ("launch-a", "launch-b"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, stopped_at, [call])
                write_records(world.logs, "launch-b" if stopped_at == "launch-a" else "launch-a",
                              [call, result_record])
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)], stopped_at)
                self.assertEqual(result.warnings, [], stopped_at)
                self.assertEqual(exit_code_of(result), 0, stopped_at)
                calls = [event for event, _ in support.stored_events(world.store_folder)
                         if event["kind"] == "tool_call"]
                self.assertEqual([call_event.get("lines_added") for call_event in calls], [1],
                                 stopped_at)

    def test_a_copy_stopped_while_a_subagent_runs_is_behind_the_other(self) -> None:
        """A copy stopped while a foreground subagent runs holds the call that starts it and
        the file of the subagent, and a later copy holds the result that links the subagent
        too: in either order of the launch folder names the pair warns nothing, the figures
        are complete, and every stored event of the subagent carries the fields that the
        link gives (ingestion.md › Adapters)."""
        call = support.tool_use("Agent", "toolu_invented_agent", {"prompt": "Invented task."},
                                _TOOL_AT, _UUID_ONE, "msg_copy_agent")
        linking = support.tool_result_record("toolu_invented_agent", _TOOL_LATER, _UUID_TWO,
                                             {"agentId": "a1"})
        answer = support.output_record("Invented answer of the subagent.",
                                       "2026-11-19T10:01:00.000Z",
                                       "3f1c0000-0000-4000-8000-0000000000a3",
                                       "msg_copy_subagent")
        answer["agentId"] = "a1"
        stopped = [copy_record(1), call]
        later = [copy_record(1), call, linking, copy_record(6)]
        for stopped_at in ("launch-a", "launch-b"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, stopped_at, stopped, subagents={"a1": [answer]})
                write_records(world.logs, "launch-b" if stopped_at == "launch-a" else "launch-a",
                              later, subagents={"a1": [answer]})
                result = ingest(world)
                self.assertEqual(result.warnings, [], stopped_at)
                self.assertEqual(exit_code_of(result), 0, stopped_at)
                subagent = [(event.get("parent_agent_id"), event.get("subagent_mode"))
                            for event, _ in support.stored_events(world.store_folder)
                            if event["agent_id"] == "a1"]
                self.assertEqual(subagent, [("session-one", "foreground")], stopped_at)

    def test_the_copy_of_a_response_line_counts_for_the_response(self) -> None:
        """In one copy of the session the file of a forked agent holds a copy of the last line
        of a response, with the final usage; the other copy holds the main file alone. The copy
        of the line is a line of the response, so the first copy reads more records of it, 2
        against 1: in either order of the launch folder names the stored response holds the
        final usage, the other copy is behind, the pair warns nothing, and the figures are
        complete; the one warning is that of the two copies of the line (ingestion.md ›
        Adapters; event-schema.md › Keys and invariants)."""
        call = support.tool_use("Read", "toolu_copy_counted", {"file_path": "invented.txt"},
                                _TOOL_AT, _UUID_ONE, "msg_copy_counted")
        call["message"]["stop_reason"] = None
        call["message"]["usage"] = {"output_tokens": 11}
        copy = dict(call, agentId="acompact-5e1f", isSidechain=True)
        copy["message"] = dict(call["message"], stop_reason="tool_use",
                               usage={"output_tokens": 217})
        for forked_at in ("launch-a", "launch-b"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, forked_at, [copy_record(1), call],
                              subagents={"acompact-5e1f": [copy]})
                write_records(world.logs, "launch-b" if forked_at == "launch-a" else "launch-a",
                              [copy_record(1), call])
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)], forked_at)
                self.assertEqual(result.warnings, [
                    {"code": "record_copies_differ", "values": {"fields": ["message"]}}],
                    forked_at)
                self.assertEqual(exit_code_of(result), 0, forked_at)
                self.assertEqual(stored_outputs(world), [217], forked_at)

    def test_the_copy_of_a_line_of_a_response_without_an_id_counts_for_it(self) -> None:
        """The same two copies of the session with no `id` in the `message` of the response and
        of its copy: the response takes the identifier of its record, and the copy of its line
        counts for it all the same, so either order of the launch folder names gives the figures
        of the test before (ingestion.md › Adapters; event-schema.md › Keys and invariants)."""
        call = support.tool_use("Read", "toolu_copy_counted", {"file_path": "invented.txt"},
                                _TOOL_AT, _UUID_ONE, "msg_copy_counted")
        del call["message"]["id"]
        call["message"]["stop_reason"] = None
        call["message"]["usage"] = {"output_tokens": 11}
        copy = dict(call, agentId="acompact-5e1f", isSidechain=True)
        copy["message"] = dict(call["message"], stop_reason="tool_use",
                               usage={"output_tokens": 217})
        for forked_at in ("launch-a", "launch-b"):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, forked_at, [copy_record(1), call],
                              subagents={"acompact-5e1f": [copy]})
                write_records(world.logs, "launch-b" if forked_at == "launch-a" else "launch-a",
                              [copy_record(1), call])
                result = ingest(world)
                self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)], forked_at)
                self.assertEqual(result.warnings, [
                    {"code": "record_copies_differ", "values": {"fields": ["message"]}}],
                    forked_at)
                self.assertEqual(exit_code_of(result), 0, forked_at)
                self.assertEqual(stored_outputs(world), [217], forked_at)

    def test_two_different_events_with_the_same_records_differ(self) -> None:
        """Two copies with the same event keys whose response has one line in each and two
        different outputs: the ledger cannot tell which copy is behind, so the pair warns
        `session_copies_differ` and the figures are not complete (exit code 3)."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            first = write_records(world.logs, "launch-a",
                                  [copy_record(1), *response_lines("msg_copy_one", (5,)),
                                   copy_record(3)])
            second = write_records(world.logs, "launch-b",
                                   [copy_record(1), *response_lines("msg_copy_one", (50,)),
                                    copy_record(3)])
            result = ingest(world)
            self.assertEqual(counts_of(result), [(str(world.logs), 3, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("session_copies_differ", first, second)])
            self.assertEqual(exit_code_of(result), 3)

    def test_two_projects_folders_of_claude_desktop_count_for_the_recorded_folder(
        self
    ) -> None:
        """Two `.claude/projects/` folders below one recorded folder of Claude Desktop hold
        the session in two copies of the same records: one warning names the two folders,
        the new events count for the recorded folder, and the copy that gains events holds
        the other."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            recorded = base / "recorded"
            one = recorded / "one" / ".claude" / "projects"
            two = recorded / "two" / ".claude" / "projects"
            write_copy(one, (1, 2, 3), cwd=base / "work")
            write_copy(two, (1, 2, 3), cwd=base / "work")
            machine = configuration.MachineConfiguration(
                machine=MACHINE, installation=None, salt=None, store=None,
                native_logs={"claude-desktop": [str(recorded)]})
            result = ingest(world, machine=machine)
            self.assertEqual(counts_of(result), [(str(recorded), 3, 0)])
            self.assertEqual(result.warnings,
                             [pair_warning("ambiguous_session_folder", one, two)])
            self.assertEqual(exit_code_of(result), 0)
            write_copy(two, (1, 2, 3, 4, 5), cwd=base / "work")
            gained = ingest(world, machine=machine)
            self.assertEqual(counts_of(gained), [(str(recorded), 2, 0)])
            self.assertEqual(gained.warnings, [])
            self.assertEqual(exit_code_of(gained), 0)
            self.assertEqual(rows_and_keys(world), (5, 5))

    def test_the_active_copy_holds_back_the_events_of_the_session(self) -> None:
        """The head of a session settled in one launch folder and the active copy, still
        written, in another: both are read at every ingestion, the session is not settled
        while the active copy changes, its last line without a line break waits, and its
        last response is held back; the first ingestion after the settle time stores the
        rest, although no file changed."""
        with support.TemporaryFolder() as base:
            world = build_world(base)
            write_copy(world.logs, (1, 2, 3), "launch-a")
            active = world.logs / "launch-b" / "session-one.jsonl"
            write_copy(world.logs, (1, 2, 3, 4, 5, 6), "launch-b")
            active.write_bytes(active.read_bytes().rstrip(b"\n"))
            touch([active])
            first = ingest(world)
            self.assertEqual(counts_of(first), [(str(world.logs), 4, 1)])
            self.assertEqual(first.warnings, [])
            self.assertEqual(exit_code_of(first), 0)
            stored = {event["native_id"] for event, _ in
                      support.stored_events(world.store_folder)}
            self.assertNotIn("msg_copy_5", stored)
            second = ingest(world, now=NOW + timedelta(seconds=SETTLE))
            self.assertEqual(counts_of(second), [(str(world.logs), 2, 0)])
            self.assertEqual(second.warnings, [])
            self.assertEqual(exit_code_of(second), 0)
            self.assertEqual(rows_and_keys(world), (6, 6))

    def test_the_response_of_the_copy_with_more_lines_is_complete_by_that_copy(self) -> None:
        """The first copy is still written in the middle of a response, and a later copy
        holds the whole response and a later prompt: the response is the event of the later
        copy, which holds more lines of it, and it is complete by the file of that copy, so
        it enters at the first ingestion, whole (claude-code-adapter.md › Native logs). A
        session with the first copy alone stores the same whole response once its file holds
        a later record."""
        prompt, later = copy_record(1), copy_record(3)
        whole = [prompt, *response_lines("msg_copy_streamed", (5, 50)), later]
        stored: dict[str, object] = {}
        for second_copy in (True, False):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                write_records(world.logs, "launch-a", [prompt, *response_lines(
                    "msg_copy_streamed", (5,))], active=True)
                if second_copy:
                    write_records(world.logs, "launch-b", whole)
                first = ingest(world)
                self.assertEqual(counts_of(first),
                                 [(str(world.logs), 3 if second_copy else 1,
                                   0 if second_copy else 1)])
                self.assertEqual(first.warnings, [])
                self.assertEqual(stored_outputs(world), [50] if second_copy else [])
                write_records(world.logs, "launch-a", whole)
                ingest(world, now=NOW + timedelta(seconds=2 * SETTLE))
                self.assertEqual(stored_outputs(world), [50])
                stored[str(second_copy)] = stored_outputs(world)
        self.assertEqual(stored["True"], stored["False"])

    def test_a_made_identifier_is_complete_by_the_file_of_its_own_copy(self) -> None:
        """Responses without a native identifier at one instant: each is complete when the
        file of the copy that gives it holds a later record, whatever the other copies hold
        under the same made names."""
        def write(logs: Path, launch: str, records: list[dict]) -> None:
            support.write_session(logs, "session-one", records, {}, logs.parent / "work",
                                  launch_folder=launch)
            touch([logs / launch / "session-one.jsonl"])

        outputs = [support.output_record("Invented output.", "2026-11-19T10:00:00.000Z",
                                         f"3f1c0000-0000-4000-8000-0000000014{number:02d}", "")
                   for number in (1, 2)]
        for output, tokens in zip(outputs, (7, 99)):
            output["message"]["usage"] = {"input_tokens": 1, "output_tokens": tokens}
        prompt, later = copy_record(1), copy_record(14)
        for copies, figures in (
                ([("launch-a", [prompt, outputs[0]]),
                  ("launch-b", [prompt, *outputs])], [(1, 1), (2, 0)]),
                ([("launch-a", [prompt, outputs[0]]), ("launch-b", [prompt, outputs[0]]),
                  ("launch-c", [prompt, *outputs, later])], [(3, 1), (1, 0)])):
            with support.TemporaryFolder() as base:
                world = build_world(base)
                for launch, records in copies:
                    write(world.logs, launch, records)
                first = ingest(world)
                second = ingest(world, now=NOW + timedelta(seconds=SETTLE))
                self.assertEqual(counts_of(first), [(str(world.logs), *figures[0])], copies)
                self.assertEqual(counts_of(second), [(str(world.logs), *figures[1])], copies)

    def test_a_reading_without_copies_counts_for_the_first_copy(self) -> None:
        """An adapter whose result names no copy gives every event to the first copy of its
        session: the events enter, and the new events count for the folder of that copy."""
        class WithoutCopies:
            def __init__(self, inner: ClaudeCodeAdapter) -> None:
                self._inner = inner

            def __getattr__(self, name: str) -> Any:
                return getattr(self._inner, name)

            def read_sessions(self, sessions: Sequence[SessionFiles],
                              context: ReadContext) -> ReadResult:
                return self._inner.read_sessions(sessions, context)._replace(copies=())

        with support.TemporaryFolder() as base:
            world = build_world(base)
            first, second = base / "projects-a", base / "projects-b"
            write_copy(first, (1, 2, 3))
            write_copy(second, (1, 2, 3, 4, 5))
            result = ingestion.run_ingestion(
                machine_for([first, second]), world.machine_folder, world.store_folder,
                person_with(), [WithoutCopies(support.adapters_for_tests(world.home))], NOW,
                world.home, running_system(), DEVELOPMENT, None)
            self.assertEqual(counts_of(result), [(str(first), 5, 0), (str(second), 0, 0)])
            self.assertEqual(rows_and_keys(world), (5, 5))

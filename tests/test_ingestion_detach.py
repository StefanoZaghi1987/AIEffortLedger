"""Tests of the copy of `ingest --detach` as a real process on a world: the copy waits for
the lock that a scheduled ingestion holds, stores the events of a plain `ingest` and none of
its own, and holds the last events of a session back until the settle time (ingestion.md ›
Store, › Frequency; product.md › Phase 2).

The copy of the tests is the interpreter of the tests, which runs `ingest --store <store>`
with the variable of the copy in its environment and reads the home and the machine-local
data folder of the world; the copy of the command itself runs the installed command,
detached, which no test starts."""

import json
import os
import subprocess
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import support
from ai_effort_ledger import events, ingestion
from ai_effort_ledger.cli import inside_folder
from ai_effort_ledger.cli.store_actions import DETACHED_VARIABLE, LAST_DETACHED_FILE
from ai_effort_ledger.ingestion.run import INDEX_FILE, LOCK_FILE
from ai_effort_ledger.platform import StoreLock

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
"""The flag of Windows that gives the started process a console with no window: a console
process whose parent holds no console gets one of its own, with a window, unless the start
carries the flag; 0 on the systems that have no such flag."""

_ONE_INGESTION = frozenset({"event_uid", "ingested_at", "machine"})
"""The fields of an event that the comparison of two ingestions leaves out: the event
identifier and the machine, which name the machine that stored the event, and the instant
of the ingestion, which two ingestions cannot share."""


def _events_of(store: Path) -> list[dict]:
    """The events that the segments of the store hold, in the order of the store, without the
    fields that one ingestion cannot share with another."""
    return [{key: value for key, value in event.items() if key not in _ONE_INGESTION}
            for event, _ in support.stored_events(store)]


def _kinds(store: Path) -> list[str]:
    """The kinds of the events that the segments of the store hold, in the order of the
    store."""
    return [event["kind"] for event, _ in support.stored_events(store)]


def _write_prompt_session(logs: Path, cwd: Path) -> Path:
    """Write one session that holds one prompt of the person, invented text, into the folder of
    native logs, and give the path of its file."""
    record = support.prompt_record("Invented text of the person.", "2026-11-20T09:15:00.000Z",
                                   "3f1c0000-0000-4000-8000-0000000000b1")
    support.write_session(logs, "session-one", [record], {}, cwd)
    return support.session_file(logs, "session-one")


def _start_copy(world: support.World) -> subprocess.Popen:
    """Start the copy of `ingest --detach` as a real process of the world: the environment
    of the test merged with that of the world, the home of the world, and the variable of
    the copy. Its standard input is the null device, so that it reads no terminal, and its
    console, where it gets one, has no window."""
    environ = {**os.environ, **support.world_environ(world.home), "HOME": str(world.home),
               "USERPROFILE": str(world.home), DETACHED_VARIABLE: "1"}
    script = ("import sys; from ai_effort_ledger.cli import main; "
              "sys.exit(main(['ingest', '--store', sys.argv[1]]))")
    return subprocess.Popen([sys.executable, "-I", "-c", script, str(world.store)],
                            env=environ, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, creationflags=_NO_WINDOW)


def _end_copy(copy: subprocess.Popen) -> None:
    """End a copy that a test left running, so that no process of a test outlives it."""
    if copy.poll() is None:
        copy.kill()
    copy.wait()


class DetachedCopyTests(unittest.TestCase):
    """The copy of `ingest --detach` on a world, as the interpreter of the tests starts it
    (`_start_copy`): what it does under the lock, what it stores, and what it holds back."""

    def test_the_copy_waits_for_the_lock_of_a_scheduled_ingestion(self) -> None:
        """A scheduled ingestion holds the lock of the machine and the store: the copy waits
        and writes no document. The lock free, the copy ingests, ends with the exit code 0,
        and its document and its local index are in the folder of the store in the
        machine-local data folder (ingestion.md › Store, › Frequency)."""
        with support.TemporaryFolder() as home:
            world = support.world(home, support.FIXTURE_MACHINE, installation=None)
            path = _write_prompt_session(world.logs[0], home / "work")
            support.settle([path])
            target = inside_folder(world.context, world.store)  # a fresh world has no such folder
            target.mkdir(parents=True, exist_ok=True)
            copy = _start_copy(world)
            try:
                with StoreLock(target / LOCK_FILE):  # the lock of a scheduled ingestion
                    time.sleep(2)
                    self.assertIsNone(copy.poll())  # the copy waits: the lock is taken
                    self.assertFalse((target / LAST_DETACHED_FILE).exists())
                self.assertEqual(copy.wait(timeout=120), 0)  # the lock is free: the copy ends
            finally:
                _end_copy(copy)
            kept = target / LAST_DETACHED_FILE
            self.assertIn("sources", json.loads(kept.read_text(encoding="utf-8")))
            self.assertTrue((target / INDEX_FILE).exists())
            # the one prompt, once: the hook writes no event of its own
            self.assertEqual(len(support.stored_events(world.store)), 1)

    def test_the_copy_stores_the_events_of_a_plain_ingest_and_none_of_its_own(self) -> None:
        """The hook writes no event of its own: it only starts an ingestion of the native
        logs (ingestion.md › Frequency). The store after the copy holds exactly the events
        that a plain `ingest` of the same native logs stores on a second machine, written by
        the same version of the ledger; the two sessions name the same working folder."""
        with support.TemporaryFolder() as base:
            copied = support.world(base / "copied", support.FIXTURE_MACHINE, installation=None)
            plain = support.world(base / "plain", "machine-two", installation=None,
                                  version=events.writer_version())
            for world in (copied, plain):
                support.settle([_write_prompt_session(world.logs[0], copied.home / "work")])
            copy = _start_copy(copied)
            try:
                self.assertEqual(copy.wait(timeout=120), 0)
            finally:
                _end_copy(copy)
            code, _, error = support.run_main(plain.context, "ingest")
            self.assertEqual((code, error), (0, ""))
            self.assertEqual(len(_events_of(copied.store)), 1)
            self.assertEqual(_events_of(copied.store), _events_of(plain.store))

    def test_the_copy_holds_the_last_events_back_until_the_settle_time(self) -> None:
        """A copy that runs before the settle time of a session stores its complete events
        and holds its last response back; an ingestion that runs after the settle time reads
        the session again, although its file did not change, and stores the response
        (ingestion.md › Frequency). That ingestion stands for the scheduled one, which stays
        for the events that the settle time completes when no session ends after them."""
        # the instant of the ingestion after the settle time: two settle times from now
        later = datetime.now(timezone.utc) + timedelta(seconds=2 * support.SETTLE_TIME)
        with support.TemporaryFolder() as home:
            world = support.world(home, support.FIXTURE_MACHINE, installation=None, now=later)
            support.write_session(world.logs[0], "session-one", [
                support.prompt_record("Invented text of the person.", "2026-11-20T09:15:00.000Z",
                                      "3f1c0000-0000-4000-8000-0000000000b1"),
                support.output_record("Invented answer of the model.", "2026-11-20T09:15:05.000Z",
                                      "3f1c0000-0000-4000-8000-0000000000b2", "msg_last_01")],
                {}, home / "work")  # written a moment ago: no file of the session is settled
            copy = _start_copy(world)
            try:
                self.assertEqual(copy.wait(timeout=120), 0)
            finally:
                _end_copy(copy)
            kept = inside_folder(world.context, world.store) / LAST_DETACHED_FILE
            document = json.loads(kept.read_text(encoding="utf-8"))
            self.assertEqual(document["sources"][0]["sessions_held_back"], 1)
            self.assertEqual(_kinds(world.store), ["prompt"])
            code, _, error = support.run_main(world.context, "ingest")  # after the settle time
            self.assertEqual((code, error), (0, ""))
            self.assertEqual(_kinds(world.store), ["prompt", "agent_output"])
            self.assertEqual(ingestion.held_back_sessions(world.machine_folder, world.store,
                                                          world.context.system), set())

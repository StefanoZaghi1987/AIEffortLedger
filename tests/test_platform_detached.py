"""Tests of the detached start of a command: the copy runs without its caller, a start
that the system refuses is `DetachFailed`, and a refused breakaway starts again without
the flag."""

import os
import sys
import time
import unittest
from collections.abc import Sequence
from typing import Any
from unittest import mock

import support
from ai_effort_ledger import platform
from ai_effort_ledger.platform import detached


def _refusing_popen(starts: list[int], refuse_every_start: bool) -> type:
    """A fake `Popen` that records the flags of each start and refuses the start that asks
    for a breakaway, or every start (D6)."""

    class _Popen:
        pid = 4321

        def __init__(self, words: Sequence[str], **options: Any) -> None:
            starts.append(options["creationflags"])
            if refuse_every_start or options["creationflags"] & detached.CREATE_BREAKAWAY:
                raise PermissionError("access denied")

    return _Popen


class DetachedStartTests(unittest.TestCase):

    def test_a_detached_copy_runs_without_its_caller(self) -> None:
        with support.TemporaryFolder() as folder:
            marker = folder / "started.txt"
            # the copy writes its process and its session, then renames the file in one
            # atomic step: the test reads no half file and asks nothing of a process that ended
            script = ("import os, pathlib, sys, time; time.sleep(1); "
                      "sid = os.getsid(0) if hasattr(os, 'getsid') else 0; "
                      "pathlib.Path(sys.argv[1] + '.tmp').write_text("
                      "'%d %d' % (os.getpid(), sid)); "
                      "os.replace(sys.argv[1] + '.tmp', sys.argv[1])")
            # the caller waits for nothing: the standard library prints a `ResourceWarning`
            # when it collects the object of a process that still runs; it is no failure
            pid = platform.start_detached([sys._base_executable, "-I", "-c", script, str(marker)],
                                          folder, dict(os.environ))
            self.assertGreater(pid, 0)
            deadline = time.monotonic() + 30
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(0.1)
            started, session = (int(part) for part in
                                marker.read_text(encoding="utf-8").split())
            if os.name == "posix":       # a new process session: the copy leads its own
                self.assertEqual(started, pid)
                self.assertEqual(session, pid)
            else:
                # the interpreter itself, started above through `sys._base_executable`: the
                # `python.exe` of a virtual environment is a launcher whose child gets a
                # console window at each run of the suite; the interpreter itself gets none
                self.assertGreater(started, 0)

    def test_a_start_the_system_refuses_fails_with_the_error(self) -> None:
        with support.TemporaryFolder() as folder:
            with self.assertRaises(platform.DetachFailed) as failed:
                platform.start_detached(["no-such-program-0000", "ingest"], folder,
                                        dict(os.environ))
            self.assertEqual((failed.exception.code, failed.exception.exit_code),
                             ("detach_failed", 1))
            self.assertEqual(failed.exception.values["program"], "no-such-program-0000")
            self.assertTrue(failed.exception.values["error"])

    def test_a_refused_breakaway_starts_again_without_the_flag(self) -> None:
        """The system given as Windows: the job object refuses the breakaway, and one more
        start runs without that flag (D6)."""
        starts: list[int] = []
        with support.TemporaryFolder() as folder, \
                mock.patch("platform.system", return_value="Windows"), \
                mock.patch.object(detached.subprocess, "Popen", _refusing_popen(starts, False)):
            pid = platform.start_detached(["ledger", "ingest"], folder, dict(os.environ))
        self.assertEqual(pid, 4321)
        self.assertEqual(starts, [detached.DETACHED_PROCESS | detached.CREATE_NEW_PROCESS_GROUP
                                  | detached.CREATE_BREAKAWAY,
                                  detached.DETACHED_PROCESS | detached.CREATE_NEW_PROCESS_GROUP])

    def test_a_second_refusal_is_detach_failed(self) -> None:
        """The start without the breakaway refused too: `DetachFailed`, after two starts."""
        starts: list[int] = []
        with support.TemporaryFolder() as folder, \
                mock.patch("platform.system", return_value="Windows"), \
                mock.patch.object(detached.subprocess, "Popen", _refusing_popen(starts, True)):
            with self.assertRaises(platform.DetachFailed) as failed:
                platform.start_detached(["ledger", "ingest"], folder, dict(os.environ))
        self.assertEqual(len(starts), 2)
        self.assertEqual((failed.exception.code, failed.exception.values["program"]),
                         ("detach_failed", "ledger"))

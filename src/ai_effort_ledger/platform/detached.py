"""The detached start of a command: a copy of the ledger that runs on after the process that
started it has ended, sharing no stream with it (architecture.md › Runtime).

On macOS and Linux the copy leads a new process session. On Windows the process that is started
has no console and a process group of its own, and the start asks the operating system to take
the copy out of the job object that holds the caller, so that the end of the agent tool that
owns the job does not end the copy; a job object that refuses the breakaway gets one more start
without that request. The flag acts on that process alone: a launcher that starts the
interpreter as a child gives it a console, with a window, so the caller gives a program that
creates none down its chain (the GUI launcher, `scheduler.gui_launcher`).
"""

import platform
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

# The flags of `CreateProcess` that detach a process on Windows, held by their values because
# `subprocess` names them only on Windows (Microsoft Learn, Process Creation Flags).
DETACHED_PROCESS = 0x00000008
"""The process has no console."""
CREATE_NEW_PROCESS_GROUP = 0x00000200
"""The process leads a process group of its own, so that a console event of the caller, such as
a break, does not reach it."""
CREATE_BREAKAWAY = 0x01000000
"""The Windows flag `CREATE_BREAKAWAY_FROM_JOB`: the process is not tied to the job object that
holds the caller."""


class DetachFailed(Exception):
    """The stop error of a detached start that the operating system refuses.

    A stop error carries a code, values, and an exit code; the output language holds the text.
    """

    def __init__(self, program: str, error: str) -> None:
        self.code = "detach_failed"
        self.values = {"program": program, "error": error}
        self.exit_code = 1
        super().__init__(f"{program}: {error}")


def start_detached(words: Sequence[str], cwd: Path, environ: Mapping[str, str]) -> int:
    """Start the program of `words` fully detached and give the identifier of its process.

    The program runs with `cwd` as its working folder, `environ` as its whole environment, and
    its three standard streams on `DEVNULL`; the caller waits for nothing of it. A start that
    the operating system refuses raises `DetachFailed` with the first word of `words` and the
    text of the error.
    """
    try:
        if platform.system() == "Windows":
            return _start_on_windows(words, cwd, environ)
        return _start(words, cwd, environ, start_new_session=True).pid
    except OSError as error:
        raise DetachFailed(words[0], str(error)) from error


def _start(
    words: Sequence[str], cwd: Path, environ: Mapping[str, str], **options: Any,
) -> subprocess.Popen:
    """Start the program with its three standard streams on `DEVNULL` and the keywords of one
    system: `start_new_session` on macOS and Linux, `creationflags` on Windows."""
    return subprocess.Popen(words, cwd=cwd, env=environ, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **options)


def _start_on_windows(words: Sequence[str], cwd: Path, environ: Mapping[str, str]) -> int:
    """Give the identifier of the process started detached, in a new process group, and out of
    the job object of the caller; when the job object refuses the breakaway (`PermissionError`),
    one more start runs without that flag."""
    detached = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    try:
        return _start(words, cwd, environ,
                      creationflags=detached | CREATE_BREAKAWAY).pid
    except PermissionError:
        return _start(words, cwd, environ, creationflags=detached).pid

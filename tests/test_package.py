"""Tests of the package skeleton: version, console script, GUI script, and run-time
dependencies."""

import importlib.metadata
import tomllib
import unittest
from pathlib import Path


class TestPackage(unittest.TestCase):
    """The installed package metadata agrees with pyproject.toml."""

    def test_version_matches_pyproject(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with open(root / "pyproject.toml", "rb") as stream:
            declared = tomllib.load(stream)["project"]["version"]
        self.assertEqual(importlib.metadata.version("ai-effort-ledger"), declared)

    def test_console_script_runs_main(self) -> None:
        entries = {
            e.name: e.value for e in importlib.metadata.entry_points(group="console_scripts")}
        self.assertEqual(entries.get("ai-effort-ledger"), "ai_effort_ledger.cli:main")

    def test_gui_script_runs_main(self) -> None:
        gui = {e.name: e.value for e in importlib.metadata.entry_points(group="gui_scripts")}
        self.assertEqual(gui.get("ai-effort-ledgerw"), "ai_effort_ledger.cli:main")

    def test_only_tzdata_at_run_time(self) -> None:
        self.assertEqual(importlib.metadata.requires("ai-effort-ledger"), ["tzdata"])

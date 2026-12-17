"""Tests of the files of the plugin of the ledger: manifest, hook, and marketplace entry."""

import json
import re
import tomllib
import unittest
from pathlib import Path

from ai_effort_ledger import events


class TestPluginFiles(unittest.TestCase):
    """The plugin of the ledger and its marketplace entry, as the pages give them
    (ingestion.md › Frequency; architecture.md › Project structure)."""

    def test_the_hook_runs_ingest_detach_in_exec_form(self) -> None:
        root = Path(__file__).resolve().parents[1]
        plugin = root / "plugin"
        manifest_path = plugin / ".claude-plugin" / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        hooks = json.loads((plugin / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(list(hooks), ["SessionEnd"])
        self.assertEqual(hooks["SessionEnd"][0]["hooks"], [{
            "type": "command", "command": "${user_config.ledger_command}",
            "args": ["ingest", "--detach"], "async": True}])
        self.assertEqual(manifest["userConfig"]["ledger_command"]["default"], "ai-effort-ledger")
        self.assertEqual(manifest["version"], _package_version(root))

    def test_the_marketplace_pins_the_plugin_to_a_commit(self) -> None:
        root = Path(__file__).resolve().parents[1]
        path = root / ".claude-plugin" / "marketplace.json"
        market = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([entry["name"] for entry in market["plugins"]], ["ai-effort-ledger"])
        entry = market["plugins"][0]
        self.assertEqual(sorted(entry), ["name", "source"])
        source = entry["source"]
        self.assertEqual((source["source"], source["path"]), ("git-subdir", "plugin"))
        self.assertEqual(sorted(source), ["path", "ref", "sha", "source", "url"])
        self.assertEqual((market["name"], sorted(market)),
                         ("ai-effort-ledger", ["name", "owner", "plugins"]))
        self.assertEqual(sorted(market["owner"]), ["name"])
        self.assertTrue(source["url"].startswith("https://github.com/"),
                        "a person without a key on the host installs")
        self.assertRegex(source["sha"], r"^[0-9a-f]{40}$")
        # `ref` is the branch of the execution, or the tag of a release whose version is not
        # above the package: no literal name (architecture.md › Release, steps 3-6)
        tag = re.fullmatch(r"v([0-9]+(?:\.[0-9]+)*)", source["ref"])
        if tag is None:
            self.assertRegex(source["ref"], r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")     # a branch
        else:   # `0.1.2.dev0` comes before `v0.1.2`; `0.1.3.dev0` after it
            self.assertLessEqual(events.version_key(tag.group(1)),
                                 events.version_key(_package_version(root)))


def _package_version(root: Path) -> str:
    """The version of `pyproject.toml`, as `tests/test_package.py` reads it."""
    with open(root / "pyproject.toml", "rb") as stream:
        return tomllib.load(stream)["project"]["version"]

"""Tests of prototype/validate.py on invented records: no text of a real native log enters them.

Run: python -I -m unittest discover -s prototype/tests
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as m  # noqa: E402
import test_scenarios as ts  # noqa: E402
import validate as v  # noqa: E402

TS = "2026-12-01T10:00:00.000Z"


def user(text, origin="human", **extra):
    record = {"type": "user", "uuid": "u", "timestamp": TS, "message": {"role": "user", "content": text}}
    if origin is not None:
        record["origin"] = {"kind": origin}
    record.update(extra)
    return record


class AdapterInput(unittest.TestCase):
    def test_the_rule_of_the_adapter_for_a_user_record_of_the_main_file(self):
        self.assertEqual(v.adapter_input(user("do it"), "interactive"), "prompt")
        self.assertEqual(v.adapter_input(user("do it"), "unknown"), "prompt")
        self.assertEqual(v.adapter_input(user("do it"), "headless"), "scripted")
        self.assertEqual(v.adapter_input(user("<command-message>x</command-message>"), "interactive"), "prompt")
        self.assertEqual(v.adapter_input(user("[Request interrupted by user for tool use]"), "interactive"),
                         "interruption")
        self.assertEqual(v.adapter_input(user("<task-notification>x", origin="task-notification"), "interactive"),
                         "notification")
        self.assertEqual(v.adapter_input(user("x", origin="another_kind"), "interactive"), "none")
        self.assertEqual(v.adapter_input(user("<task-notification>x", origin=None), "interactive"), "notification")
        self.assertEqual(v.adapter_input(user("<system-reminder>x", origin=None), "interactive"), "none")
        self.assertEqual(v.adapter_input(user("<command-name>x", origin=None), "headless"), "scripted")
        self.assertEqual(v.adapter_input(user("[Request interrupted by user]", origin=None), "interactive"),
                         "interruption")
        self.assertEqual(v.adapter_input(user("", origin=None), "interactive"), "prompt")
        self.assertEqual(v.adapter_input(user("do it", isMeta=True), "interactive"), "none")
        self.assertEqual(v.adapter_input({"type": "user", "timestamp": TS, "message": {"content": [
            {"type": "tool_result", "tool_use_id": "t1"}]}}, "interactive"), "none")

    def test_the_invocation_of_an_entry_point(self):
        self.assertEqual(v.invocation_of("cli"), "interactive")
        self.assertEqual(v.invocation_of("local-agent"), "interactive")
        self.assertEqual(v.invocation_of("sdk-ts"), "headless")
        self.assertEqual(v.invocation_of("other"), "unknown")
        self.assertEqual(v.invocation_of(None), "unknown")


class PromptAgreement(unittest.TestCase):
    def test_the_heuristic_against_the_rule_by_counts(self):
        sc = ts.Scenario()
        sidechain = {"type": "user", "isSidechain": True, "timestamp": ts.at(10, 9, 3),
                     "origin": {"kind": "human"}, "message": {"content": "x"}}
        meta = {"type": "user", "isMeta": True, "timestamp": ts.at(10, 9, 5), "message": {"content": "x"}}
        sc.session("proj", "s1", [
            ts.prompt(ts.at(10, 9, 0), text="<command-message>x</command-message>"),
            ts.prompt(ts.at(10, 9, 1), origin=None, text="[Request interrupted by user]"),
            ts.prompt(ts.at(10, 9, 2), origin=None, text=""),
            sidechain,
            ts.prompt(ts.at(10, 9, 4), origin="peer", text="<task-notification>x"),
            meta,
            ts.result(ts.at(10, 9, 6), "t1"),
        ])
        headless = [ts.prompt(ts.at(10, 9, 7), origin=None, text="run")]
        headless[0]["entrypoint"] = "sdk-cli"
        sc.session("proj", "s2", headless)
        cells = v.prompt_agreement(sc.files())
        self.assertEqual(cells, {
            (True, "prompt", True, "tag: command-message", False): 1,
            (False, "interruption", True, "interruption prefix", False): 1,
            (False, "prompt", False, "no text", False): 1,
            (True, "prompt", False, "plain", True): 1,
            (True, "notification", False, "known tag", False): 1,
            (False, "scripted", True, "plain", False): 1,
        })
        summary = v.agreement_summary(cells)
        self.assertEqual(summary[True], dict(records=3, prompt=2, scripted=0, notification=1, interruption=0, none=0,
                                             heuristic=1, both=1, heuristic_only=0, adapter_only=1))
        self.assertEqual(summary[False], dict(records=3, prompt=1, scripted=1, notification=0, interruption=1, none=0,
                                              heuristic=2, both=0, heuristic_only=2, adapter_only=1))
        sc.tmp.cleanup()


class QuantitiesByDay(unittest.TestCase):
    def test_the_quantities_by_local_day(self):
        sc = ts.Scenario()
        sc.session("proj", "s1", [
            ts.prompt(ts.at(10, 9, 0)), ts.assistant(ts.at(10, 9, 1)), ts.enqueue(ts.at(10, 9, 5)),
            ts.assistant(ts.at(10, 9, 20), "Bash", "t1"), ts.result(ts.at(10, 10, 0), "t1", "user_temporary"),
            ts.assistant(ts.at(10, 10, 5)),
            ts.prompt(ts.at(11, 8, 0)), ts.assistant(ts.at(11, 8, 1)),
        ], subagents={"a1": [ts.sidechain(ts.at(10, 9, 5)), ts.assistant(ts.at(10, 9, 15))]})
        files = sc.files()
        days = v.quantities_by_day(files, m.metrics(files, ts.GAP))
        self.assertEqual(sorted(days), ["2026-11-10", "2026-11-11"])
        # day 10: signal gap 09:00-09:05 (300 s) and the minute before the isolated decision; the turn of the main
        # agent less its blocked time (1500 s) beside the turn of the subagent (600 s), inside the first
        self.assertEqual(days["2026-11-10"], dict(human_time=360.0, agent_time=2100.0, agent_time_union=1500.0,
                                                  prompts=1, decisions=1, queued_messages=1, signals=3))
        self.assertEqual(days["2026-11-11"], dict(human_time=60.0, agent_time=60.0, agent_time_union=60.0,
                                                  prompts=1, decisions=0, queued_messages=0, signals=1))
        sc.tmp.cleanup()


class HumanTimeAtGaps(unittest.TestCase):
    def test_by_gap_and_by_local_day(self):
        sc = ts.Scenario()
        sc.session("proj", "s1", [ts.prompt(ts.at(10, 14, 0)), ts.prompt(ts.at(10, 14, 12)),
                                  ts.prompt(ts.at(10, 23, 50)), ts.prompt(ts.at(11, 0, 2))])
        at = v.human_time_at_gaps(sc.files())
        # four signals twelve minutes apart: isolated at 5 and 10 minutes (four of one minute), two gaps at 15 and 30
        self.assertEqual({g: sum(d.values()) for g, d in at.items()}, {5: 240.0, 10: 240.0, 15: 1440.0, 30: 1440.0})
        self.assertEqual(at[15]["2026-11-10"], 720.0 + 600.0)
        self.assertEqual(at[15]["2026-11-11"], 120.0)
        self.assertEqual(at[5]["2026-11-11"], 60.0)
        sc.tmp.cleanup()


if __name__ == "__main__":
    unittest.main()

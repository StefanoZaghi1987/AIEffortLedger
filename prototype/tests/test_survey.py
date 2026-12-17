"""Tests of prototype/survey.py on invented records: no text of a real native log enters them.

Run: python -I -m unittest discover -s prototype/tests
"""
import contextlib
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import survey as s  # noqa: E402

TS = "2026-12-01T10:00:00.000Z"


class Snapshot:
    """Invented files under a temporary folder, in the layout of a snapshot: cc/<launch>/<session>.jsonl."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.index = 0
        self.results = []

    def write(self, rel, records):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
        return path

    def survey(self, rel, records):
        path = self.write(rel, records)
        result = s.survey_file(path, self.root / "cc", "cc", index=self.index)
        self.index += 1
        self.results.append(result)
        return result

    def cleanup(self):
        self.tmp.cleanup()


def user(uuid, text="do it", ts=TS, **extra):
    record = {"type": "user", "uuid": uuid, "timestamp": ts, "message": {"role": "user", "content": text}}
    record.update(extra)
    return record


def assistant(mid="m1", ts=TS, tool=None, **extra):
    content = [{"type": "text", "text": "."}]
    if tool:
        content = [{"type": "tool_use", "id": tool, "name": "Bash", "input": {}}]
    record = {"type": "assistant", "timestamp": ts, "message": {"id": mid, "model": "test-model", "content": content}}
    record.update(extra)
    return record


def result(tool_id, uuid="r1", ts=TS, **extra):
    record = {"type": "user", "uuid": uuid, "timestamp": ts,
              "message": {"content": [{"type": "tool_result", "tool_use_id": tool_id}]}}
    record.update(extra)
    return record


class RecordTypesByVersion(unittest.TestCase):
    def test_the_type_is_the_top_level_key_after_the_parse(self):
        # A record of the newer versions writes `message` before `type`: the first "type" of the line is a nested one.
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                {"message": {"type": "request", "role": "user", "content": "x"}, "type": "user", "uuid": "u1",
                 "timestamp": TS, "version": "2.1.300"},
                {"type": "assistant", "version": "2.1.300", "timestamp": TS,
                 "message": {"type": "response", "id": "m1", "model": "test-model", "content": []}},
                {"type": "user", "uuid": "u2", "timestamp": TS, "version": "2.1.301"},
            ])
            kinds = {(version, kind): n for (version, kind), n in r["version_type"].items()}
            self.assertEqual(kinds, {("2.1.300", "user"): 1, ("2.1.300", "assistant"): 1, ("2.1.301", "user"): 1})
            self.assertEqual(s.types_by_version([r]),
                             {"2.1.300": {"user": 1, "assistant": 1}, "2.1.301": {"user": 1}})
        finally:
            snap.cleanup()

    def test_a_record_without_a_version_counts_as_such(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [{"type": "system", "uuid": "x1"}])
            self.assertEqual(r["version_type"], {("(no version)", "system"): 1})
        finally:
            snap.cleanup()


class PromptMarks(unittest.TestCase):
    def test_the_pair_of_values_beside_the_origin_with_the_class_of_the_text(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                user("u1", promptSource="typed", turnOrigin="human", origin={"kind": "human"}),
                user("u2", "<command-message>review</command-message>"),
                user("u3", "<system-reminder>x</system-reminder>"),
                user("u4", "[Request interrupted by user for tool use]"),
                user("u5", promptSource="a b", turnOrigin="peer"),
                user("u6", isMeta=True),
                user("r1", "", message={"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1"}]}),
                user("u8", "   "),
                assistant(),
            ])
            self.assertEqual(r["marks"], {
                ("human", "typed", "human", "plain"): 1,
                ("(absent)", "(absent)", "(absent)", "tag: command-message"): 1,
                ("(absent)", "(absent)", "(absent)", "known tag"): 1,
                ("(absent)", "(absent)", "(absent)", "interruption prefix"): 1,
                ("(absent)", "<value>", "peer", "plain"): 1,
                ("(absent)", "(absent)", "(absent)", "no text"): 1,
            })
            self.assertEqual(r["origin_kinds"], {"human": 1})
        finally:
            snap.cleanup()


class UnnamedTypes(unittest.TestCase):
    def test_the_fields_of_a_type_the_specification_does_not_name(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                {"type": "api-request-route", "route": "x", "count": 3, "items": [], "nested": {"a": True}},
                {"type": "continued-in", "session": "x", "count": "y"},
                user("u1"),
                {"type": "system", "uuid": "x1"},
            ])
            unnamed = s.unnamed_types([r])
            self.assertEqual(sorted(unnamed), ["api-request-route", "continued-in"])
            self.assertEqual(unnamed["api-request-route"], {
                ("count", "number"): 1, ("items", "array"): 1, ("nested", "object"): 1,
                ("nested.a", "boolean"): 1, ("route", "string"): 1, ("type", "string"): 1})
            self.assertEqual(unnamed["continued-in"], {("session", "string"): 1, ("count", "string"): 1,
                                                        ("type", "string"): 1})
        finally:
            snap.cleanup()


class Attachments(unittest.TestCase):
    def test_by_type_and_by_the_key_names_of_each_type(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                {"type": "attachment", "attachment": {"type": "queued_command", "command": "x", "prompt": "y"}},
                {"type": "attachment", "attachment": {"type": "queued_command", "command": "z"}},
                {"type": "attachment", "attachment": {"type": "remote_session_change", "sessionId": "s", "n": 1}},
                {"type": "attachment"},
                {"type": "attachment", "attachment": {"type": "a b", "command": "x"}},
            ])
            self.assertEqual(r["attachment_types"], {"queued_command": 2, "remote_session_change": 1,
                                                     "(no object)": 1, "<value>": 1})
            self.assertEqual(r["attachment_paths"], {
                ("queued_command", "command", "string"): 2, ("queued_command", "prompt", "string"): 1,
                ("queued_command", "type", "string"): 2,
                ("remote_session_change", "n", "number"): 1, ("remote_session_change", "sessionId", "string"): 1,
                ("remote_session_change", "type", "string"): 1,
                ("<value>", "command", "string"): 1, ("<value>", "type", "string"): 1})
        finally:
            snap.cleanup()


class AdapterFields(unittest.TestCase):
    def test_the_share_of_the_records_that_give_events(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                user("u1", sessionId="s1", version="2.1.300", cwd="C:/x", gitBranch="b", entrypoint="cli"),
                assistant(mid="m1", tool="t1", sessionId="s1", uuid="a1"),
                result("t1", sessionId="s1"),
                {"type": "system", "uuid": "x1", "sessionId": "s1"},  # a type that gives no event
                user("m1", isMeta=True, sessionId="s1"),
            ])
            self.assertEqual(r["ids"], {("s1", "u1"): (0, 0), ("s1", "m1"): (0, 1), ("s1", "tool_call:t1"): (0, 1),
                                        ("s1", "r1"): (0, 2), ("s1", "tool_result:t1"): (0, 2)})
            self.assertEqual(r["record_masks"], {(0, 0): 0b011111, (0, 1): 0b000001, (0, 2): 0b000001})
            events = [
                {"kind": "prompt", "session_id": "s1", "native_id": "u1", "event_uid": "u1"},
                {"kind": "agent_output", "session_id": "s1", "native_id": "m1", "event_uid": "m1"},
                {"kind": "tool_call", "session_id": "s1", "native_id": "tool_call:t1", "event_uid": "tool_call:t1"},
                {"kind": "tool_result", "session_id": "s1", "native_id": "tool_result:t1",
                 "event_uid": "tool_result:t1"},
                {"kind": "queued_message", "session_id": "s1", "event_uid": "queued_message:2026-12-01T10:00:00Z:0"},
                {"kind": "prompt", "session_id": "s2", "native_id": "u9", "event_uid": "u9"},
                {"kind": "prompt", "session_id": "s2", "native_id": "u1", "event_uid": "u1"},
            ]
            joined = s.join_events([r], events)
            self.assertEqual(joined["records"], 3)
            self.assertEqual({k: v for k, v in joined["counts"].items() if not k.startswith("without_native_id:")},
                             {"read": 7, "with_native_id": 6, "joined": 4, "not_joined": 2, "without_native_id": 1})
            self.assertEqual(joined["shares"], {"sessionId": 1.0, "version": 1 / 3, "cwd": 1 / 3, "gitBranch": 1 / 3,
                                                "entrypoint": 1 / 3, "agentId": 0.0})
        finally:
            snap.cleanup()

    def test_the_decisions_of_a_question_and_of_a_permission_name_their_record(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                assistant(mid="m1", tool="q1", sessionId="s1"),
                {"type": "user", "uuid": "r1", "sessionId": "s1", "timestamp": TS, "permissionDecision":
                 {"decision": "accept", "source": "user_temporary"},
                 "message": {"content": [{"type": "tool_result", "tool_use_id": "q1"}]}},
            ])
            # the tool_use of the assistant record is a Bash call here: no decision of a question
            self.assertEqual(sorted(r["ids"]), [("s1", "decision:permission:q1"), ("s1", "decision_request:permission:q1"),
                                                 ("s1", "m1"), ("s1", "r1"), ("s1", "tool_call:q1"),
                                                 ("s1", "tool_result:q1")])
            self.assertEqual(r["ids"][("s1", "decision:permission:q1")], (0, 1))
        finally:
            snap.cleanup()

    def test_a_subagent_record_is_named_by_its_agent_id(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1/subagents/agent-a1.jsonl", [user("u1", agentId="a1", sessionId="s1")])
            self.assertEqual(r["record_masks"], {(0, 0): 0b100001})
            self.assertEqual(r["session"], "s1")
        finally:
            snap.cleanup()


class Forks(unittest.TestCase):
    def test_the_pairs_of_sessions_and_the_original_of_each_pair(self):
        snap = Snapshot()
        minute = lambda m: f"2026-12-01T10:{m:02d}:00.000Z"  # noqa: E731
        try:
            snap.survey("cc/proj/s1.jsonl", [
                user("u1", ts=minute(0)), assistant(mid="m1", ts=minute(1)),
                user("u3", ts="2026-12-01T10:00:30.000Z"),  # own, inside the range of the shared records
                user("u4", ts=minute(30)),  # own, after the range
                {"type": "system", "uuid": "x1", "timestamp": minute(2)},
            ])
            snap.survey("cc/proj/s2.jsonl", [user("u1", ts=minute(0)), assistant(mid="m1", ts=minute(1)),
                                             user("b1", ts=minute(59))])
            snap.survey("cc/proj/s1/subagents/agent-a1.jsonl", [user("u5", ts=minute(3))])
            snap.survey("cc/proj/s3/subagents/agent-a2.jsonl", [user("u5", ts=minute(3))])
            snap.survey("cc/proj/s4.jsonl", [user("z1", ts=minute(4))])
            pairs = s.fork_pairs(snap.results)
            self.assertEqual(pairs["sessions"], 4)
            self.assertEqual(pairs["rows"], [(1, 2, 2, 1, 0), (1, 3, 1, 0, 0)])
            self.assertEqual(pairs["shared_identifiers"], 3)
            self.assertEqual(pairs["original_found"], 1)  # one pair with one session only inside the range
            self.assertEqual(pairs["ambiguous"], 1)  # one pair with neither session inside the range
        finally:
            snap.cleanup()


class TextClass(unittest.TestCase):
    def test_the_classes_of_the_text(self):
        self.assertEqual(s.class_of_text("please do it"), "plain")
        self.assertEqual(s.class_of_text("  <task-notification>x"), "known tag")
        self.assertEqual(s.class_of_text("<command-name>foo"), "tag: command-name")
        self.assertEqual(s.class_of_text("[Request interrupted by user]"), "interruption prefix")
        self.assertEqual(s.class_of_text("  "), "no text")


class ValueNames(unittest.TestCase):
    def test_a_name_with_hyphens_is_written_and_another_text_is_not(self):
        self.assertEqual(s.value_name("task-notification"), "task-notification")
        self.assertEqual(s.value_name("local-agent"), "local-agent")
        self.assertEqual(s.value_name("suggestion_accepted"), "suggestion_accepted")
        self.assertEqual(s.value_name("a b"), "<value>")
        self.assertEqual(s.value_name("C:/x/y"), "<value>")
        self.assertEqual(s.value_name("2026-12-17"), "<value>")
        self.assertEqual(s.value_name(3), "number")

    def test_the_origin_kinds_and_the_entry_points_by_their_names(self):
        snap = Snapshot()
        try:
            r = snap.survey("cc/proj/s1.jsonl", [
                user("u1", origin={"kind": "task-notification"}, entrypoint="local-agent"),
                user("u2", origin={"kind": "peer"}, entrypoint="cli"),
            ])
            self.assertEqual(r["origin_kinds"], {"task-notification": 1, "peer": 1})
            self.assertEqual(r["entrypoints"], {"local-agent": 1, "cli": 1})
        finally:
            snap.cleanup()


class Run(unittest.TestCase):
    def test_the_run_writes_its_document_when_the_snapshot_holds_a_pair_of_forks(self):
        # A pair of forks is a row of the table of Forks: the run must still find its output folder after it.
        snap = Snapshot()
        try:
            snap.survey("cc/proj/s1.jsonl", [user("u1"), assistant(mid="m1")])
            snap.survey("cc/proj/s2.jsonl", [user("u1"), assistant(mid="m1")])
            out = snap.root / "out"
            keep = sys.argv
            sys.argv = ["survey.py", "--snapshot", str(snap.root), "--out", str(out)]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    s.main()
            finally:
                sys.argv = keep
            text = (out / f"survey-{dt.date.today().isoformat()}.md").read_text(encoding="utf-8")
            self.assertIn("| 1 | 2 | 2 | 0 | 0 |", text)
        finally:
            snap.cleanup()


if __name__ == "__main__":
    unittest.main()

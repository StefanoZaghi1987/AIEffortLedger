"""Tests of the event values, the line encoding, the keys, and the events a command writes."""

import json
import unittest
import uuid
from typing import Any

from ai_effort_ledger import events

import support

NEWER = events.SCHEMA_VERSION + 1
"""A schema version newer than the one this ledger writes."""

MACHINE = "0d5b3f52-9d8a-4c1e-b6e7-2a4f8e1d3c90"
"""The machine of `sample_event`."""


def sample_event(**overrides: Any) -> events.Event:
    """A complete event of schema version 1, of kind `prompt`, with the given fields replaced."""
    event: events.Event = {
        "schema_version": 1,
        "source": "claude-code-jsonl",
        "event_uid": "prompt:2026-11-19T08:30:00.125Z:0",
        "timestamp": "2026-11-19T08:30:00.125Z",
        "ingested_at": "2026-11-19T08:30:01.000Z",
        "writer_version": "0.1.0.dev0",
        "actor": "human",
        "kind": "prompt",
        "machine": MACHINE,
    }
    event.update(overrides)
    return event


class TestEvents(unittest.TestCase):
    """The values, the encoding, the keys, and the events that a command writes act as the schema
    says."""

    def test_currency_and_decimal_texts_have_the_verdict_of_the_shared_tables(self) -> None:
        for text, accepted in support.CURRENCY_TEXTS:
            with self.subTest(currency=text):
                self.assertEqual(events.CURRENCY_TEXT.fullmatch(text) is not None, accepted)
        for text, accepted in support.DECIMAL_TEXTS:
            with self.subTest(decimal=text):
                self.assertEqual(events.DECIMAL_TEXT.fullmatch(text) is not None, accepted)

    def test_instant_reads_back_equal(self) -> None:
        self.assertEqual(events.format_instant(support.utc("2026-11-19T08:30:00.125")),
                         "2026-11-19T08:30:00.125Z")
        self.assertEqual(events.parse_instant("2026-11-19T09:30:00.125+01:00"),
                         support.utc("2026-11-19T08:30:00.125"))

    def test_version_order(self) -> None:
        k = events.version_key
        self.assertLess(k("1.9.0"), k("1.10.0"))
        self.assertLess(k("1.3.0.dev0"), k("1.3.0"))
        self.assertLess(k("1.3.0.dev0"), k("1.3.0.dev1"))
        with self.assertRaises(ValueError):
            k("v1.3")

    def test_encode_is_one_sorted_line(self) -> None:
        event = {
            "note": "deux lignes\net un à", "kind": "prompt", "actor": "human", "machine": "m-1"}
        data = events.encode_event(event)
        parsed = json.loads(data)
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(data.count(b"\n"), 1)
        self.assertTrue(data.rstrip(b"\n").endswith(b"}"))
        self.assertEqual(list(parsed), sorted(parsed))
        self.assertNotIn(b": ", data)
        self.assertNotIn(b", ", data)
        self.assertNotIn(b"\\u", data)
        self.assertIn(b"\\n", data)
        self.assertIn("et un à".encode("utf-8"), data)

    def test_encode_refuses_null(self) -> None:
        with self.assertRaises(ValueError):
            events.encode_event({"model": None})

    def test_decode_event(self) -> None:
        event = sample_event()
        decoded = events.decode_line(events.encode_event(event))
        self.assertEqual(decoded.state, "event")
        self.assertFalse(decoded.newer)
        self.assertEqual(decoded.event, event)

    def test_decode_not_json_is_broken(self) -> None:
        decoded = events.decode_line(b"{this is not json}")
        self.assertEqual(decoded.state, "broken")
        self.assertIsNone(decoded.event)
        self.assertFalse(decoded.newer)

    def test_decode_missing_required_field_is_broken(self) -> None:
        event = sample_event()
        del event["machine"]
        decoded = events.decode_line(events.encode_event(event))
        self.assertEqual(decoded.state, "broken")
        self.assertIsNone(decoded.event)
        self.assertFalse(decoded.newer)

    def test_decode_unknown_kind_of_schema_1_is_broken(self) -> None:
        decoded = events.decode_line(events.encode_event(sample_event(kind="daydream")))
        self.assertEqual(decoded.state, "broken")
        self.assertIsNone(decoded.event)
        self.assertFalse(decoded.newer)

    def test_newer_unknown_kind_is_left_out(self) -> None:
        decoded = events.decode_line(
            events.encode_event(sample_event(schema_version=NEWER, kind="future")))
        self.assertEqual(decoded.state, "left_out")
        self.assertTrue(decoded.newer)
        self.assertIsNone(decoded.event)

    def test_newer_unknown_fixed_value_is_left_out(self) -> None:
        decoded = events.decode_line(
            events.encode_event(sample_event(schema_version=NEWER, tool_category="paint")))
        self.assertEqual(decoded.state, "left_out")
        self.assertTrue(decoded.newer)
        self.assertIsNone(decoded.event)

    def test_newer_unknown_field_is_dropped(self) -> None:
        decoded = events.decode_line(events.encode_event(sample_event(schema_version=NEWER, x=5)))
        self.assertEqual(decoded.state, "event")
        self.assertTrue(decoded.newer)
        self.assertNotIn("x", decoded.event)
        self.assertEqual(decoded.event, sample_event(schema_version=NEWER))

    def test_open_sets_pass_through(self) -> None:
        event = sample_event(
            kind="agent_output",
            actor="agent",
            tokens={"input": 10, "reasoning_output": 5},
            requests={"web_search": 2},
            price_factors={"speed": "fast", "service_tier": "standard"},
        )
        decoded = events.decode_line(events.encode_event(event))
        self.assertEqual(decoded.state, "event")
        self.assertFalse(decoded.newer)
        self.assertEqual(decoded.event["tokens"], {"input": 10, "reasoning_output": 5})
        self.assertEqual(decoded.event["requests"], {"web_search": 2})
        self.assertEqual(
            decoded.event["price_factors"], {"speed": "fast", "service_tier": "standard"})

    def test_schema_version_3_is_known_and_versions_1_and_2_are_read(self) -> None:
        """The ledger knows schema version 3, which adds declared usage to the figures, and
        reads an event of version 1 and one of version 2 as events of its own schema
        (`event-schema.md` › Fields, › Encoding)."""
        self.assertEqual(events.SCHEMA_VERSION, 3)
        self.assertIn("token_parts", events.FIELDS)
        for version in (1, 2):
            old = events.decode_line(
                events.encode_event(sample_event(schema_version=version)))
            self.assertEqual((old.state, old.newer), ("event", False), version)
            self.assertEqual(old.event, sample_event(schema_version=version))

    def test_lowest_version_follows_the_fields(self) -> None:
        """An event takes the lowest schema version that holds its kind and its fields and
        whose ledgers count it: 3 for declared usage, 2 for token parts, 1 otherwise
        (`event-schema.md` › Encoding)."""
        self.assertEqual(events.lowest_version("prompt", ()), 1)
        self.assertEqual(events.lowest_version("agent_output", ("tokens", "token_parts")), 2)
        self.assertEqual(events.lowest_version("declared_usage", ("duration",)), 3)
        self.assertEqual(events.lowest_version("annotation", ("labels",)), 1)

    def test_declared_usage_takes_the_lowest_version_3(self) -> None:
        usage = events.ledger_event("declared_usage", "human", MACHINE,
                                    support.utc("2026-12-01T09:00"),
                                    {"tool": "claude-code", "duration": 1800})
        self.assertEqual(usage["schema_version"], 3)

    def test_version_3_reads_a_declared_usage(self) -> None:
        decoded = events.decode_line(events.encode_event(sample_event(
            schema_version=3, source="ledger", kind="declared_usage", actor="human",
            project="project-a", work_item="work-item-a", duration=3600, model="model-a",
            tokens={"input": 10}, cost="12.50", currency="EUR")))
        self.assertEqual(decoded.state, "event")
        self.assertFalse(decoded.newer)
        self.assertEqual((decoded.event["duration"], decoded.event["cost"]), (3600, "12.50"))
        self.assertEqual(decoded.event["tokens"], {"input": 10})

    def test_an_unknown_kind_of_version_3_is_broken(self) -> None:
        self._broken_of(schema_version=3, kind="future_kind")

    def test_reader_ignores_a_field_held_without_its_companion(self) -> None:
        """In declared usage, `tokens` without `model`, `cost` without `currency`, `currency`
        without `cost`, and `start` without `end` or `end` without `start` are in neither the
        event nor its known fields (`event-schema.md` › Keys and invariants)."""
        usage = {"schema_version": 3, "source": "ledger", "kind": "declared_usage",
                 "actor": "human", "tool": "claude-code", "project": "project-a"}

        def read(**fields: Any) -> events.Event:
            return events.decode_line(
                events.encode_event(sample_event(**{**usage, **fields}))).event

        self.assertNotIn("tokens", read(duration=60, tokens={"input": 10}))
        self.assertIn("model", read(duration=60, model="model-a"))
        self.assertNotIn("cost", read(duration=60, cost="1.50"))
        self.assertNotIn("currency", read(duration=60, currency="EUR"))
        self.assertNotIn("start", read(start="2026-12-01T08:00:00.000Z"))
        self.assertNotIn("end", read(end="2026-12-01T09:00:00.000Z"))
        both = read(start="2026-12-01T08:00:00.000Z", end="2026-12-01T09:00:00.000Z")
        self.assertEqual((both["start"], both["end"]),
                         ("2026-12-01T08:00:00.000Z", "2026-12-01T09:00:00.000Z"))
        decoded = events.decode_line(events.encode_event(sample_event(
            **{**usage, "duration": 60, "tokens": {"input": 10}})))
        self.assertIs(decoded.known, decoded.event)

    def test_a_left_out_declared_usage_drops_its_unpaired_fields_from_known(self) -> None:
        """A declared usage of a newer schema version with a value this schema does not know
        is left out, and its known fields follow the rule of the companion fields too."""
        decoded = events.decode_line(events.encode_event(sample_event(
            schema_version=NEWER, source="ledger", kind="declared_usage",
            actor="future_actor", duration=60, cost="1.50", model="model-a")))
        self.assertEqual((decoded.state, decoded.event), ("left_out", None))
        self.assertNotIn("cost", decoded.known)
        self.assertEqual((decoded.known["duration"], decoded.known["model"]), (60, "model-a"))
        shapeless = events.decode_line(events.encode_event(sample_event(
            schema_version=NEWER, kind=["declared_usage"], cost="1.50")))
        self.assertEqual((shapeless.state, shapeless.known["cost"]), ("left_out", "1.50"))

    def test_companion_rule_leaves_the_phase_1_kinds_alone(self) -> None:
        """The rule of the companion fields holds for declared usage only: an annotation of
        version 1 with `start` alone, and an agent output with `tokens` and no `model`,
        keep those fields (`event-schema.md` › Keys and invariants)."""
        annotation = sample_event(source="ledger", kind="annotation",
                                  start="2026-12-01T08:00:00.000Z")
        decoded = events.decode_line(events.encode_event(annotation))
        self.assertEqual((decoded.state, decoded.event), ("event", annotation))
        output = sample_event(kind="agent_output", actor="agent", tokens={"output": 12})
        self.assertEqual(events.decode_line(events.encode_event(output)).event, output)
        self.assertEqual(events.drop_unpaired_fields(annotation), annotation)

    def test_token_parts_pass_through_and_are_checked(self) -> None:
        """`token_parts` holds an object of parts for each token category, each part a whole
        number above zero; the part names are an open set, and another shape is a broken
        line (`event-schema.md` › Encoding)."""
        parts = {"output": {"thinking": 3, "invented_part": 1}}
        event = sample_event(schema_version=2, kind="agent_output", actor="agent",
                             tokens={"output": 12}, token_parts=parts)
        decoded = events.decode_line(events.encode_event(event))
        self.assertEqual(decoded.state, "event")
        self.assertEqual(decoded.event["token_parts"], parts)
        for shape in ({"output": 3}, {"output": {"thinking": 0}},
                      {"output": {"thinking": "3"}}, {"output": {"thinking": True}}, [3]):
            broken = events.decode_line(events.encode_event(
                sample_event(schema_version=2, kind="agent_output", actor="agent",
                             token_parts=shape)))
            self.assertEqual(broken.state, "broken", shape)

    def test_decode_whole_number_writer_version_is_broken(self) -> None:
        """A line that holds the `writer_version` the table of the encoding names in
        another shape is not an event of any schema version, whatever its schema version,
        because a new schema version never changes the encoding of a field: the line is
        broken, out of every figure, and the warning names its segment and its line
        (`event-schema.md` › Encoding; `ingestion.md` › Store)."""
        decoded = events.decode_line(events.encode_event(sample_event(writer_version=1)))
        self.assertEqual(decoded.state, "broken")
        self.assertIsNone(decoded.event)

    def _broken_of(self, **overrides: Any) -> None:
        """The line of the sample event with the field replaced is broken, without an
        event."""
        decoded = events.decode_line(events.encode_event(sample_event(**overrides)))
        self.assertEqual(decoded.state, "broken", overrides)
        self.assertIsNone(decoded.event)

    def test_decode_validates_every_field_the_encoding_table_owns(self) -> None:
        """Each typed column of the table of the encoding is read as the table gives it:
        a version text is whole numbers separated by dots as text, an instant is an RFC
        3339 text in UTC with `Z` and milliseconds, a day is a local date, a count is a
        whole number, a key is an object that names its identity, and the other fields
        take the shapes the table gives them (`event-schema.md` › Encoding)."""
        self._broken_of(corrected_version="1.0.o")
        self._broken_of(timestamp="2026-11-19T08:30:00Z")
        self._broken_of(timestamp="2026-11-19 08:30:00.000Z")
        self._broken_of(ingested_at=1)
        self._broken_of(ingested_at="2026-11-19T09:30:00.000+01:00")
        self._broken_of(ingested_at="2026-13-19T08:30:00.000Z")
        self._broken_of(start="2026-11-19T08:30:00.000Z ")
        self._broken_of(end="not an instant")
        self._broken_of(day="2026-2-3")
        self._broken_of(duration="900")
        self._broken_of(kind="agent_output", actor="agent", tokens={"input": "10"})
        self._broken_of(kind="agent_output", actor="agent", requests={"web_search": 0})
        self._broken_of(kind="agent_output", actor="agent", price_factors={"speed": 2})
        self._broken_of(cost=12.5)
        self._broken_of(currency="euro")
        self._broken_of(forked_from={"session_id": "s-1"})
        self._broken_of(forked_from={"session_id": "s-1", "instant": "yesterday"})
        self._broken_of(kind="retraction", retracts={"source": "ledger"})
        self._broken_of(kind="retraction", retracts="u-1")
        self._broken_of(kind="timesheet_confirmation", day="2026-11-19",
                        replaces={"source": "ledger", "session_id": "s-1"})
        self._broken_of(kind="purge", purge_reason="content", purged_keys=["u-1"])
        self._broken_of(kind="purge", purge_reason="content",
                        purged_keys=[{"source": "ledger", "note": "u-1"}])
        self._broken_of(kind="timesheet_confirmation", day="2026-11-19",
                        entries=[{"project": "alpha", "duration": "900"}])
        self._broken_of(kind="purge", purge_reason="content", purged_sessions=["s-1"])
        self._broken_of(kind="annotation", annotates="session-1")
        self._broken_of(machine=7)
        self._broken_of(repo_hint=7)
        self._broken_of(labels={"team": 1})

    def test_decode_holds_an_event_whole_in_every_typed_column(self) -> None:
        """An event whose typed columns all hold the shapes the table gives them decodes
        as an event, and the reading keeps every field (`event-schema.md` › Encoding)."""
        event = sample_event(
            kind="agent_output", actor="agent",
            tokens={"input": 10}, requests={"web_search": 2},
            price_factors={"speed": "fast"}, duration=900,
            start="2026-11-19T08:00:00.000Z", end="2026-11-19T09:00:00.000Z",
            day="2026-11-19", cost="12.50", currency="EUR",
            forked_from={"session_id": "s-9", "instant": "2026-11-19T08:00:00.000Z"},
            retracts={"source": "ledger", "event_uid": "u-1"},
            replaces={"source": "ledger", "event_uid": "u-2"},
            purged_keys=[{"source": "claude-code-jsonl", "native_id": "n-1"},
                         {"source": "ledger", "event_uid": "u-3"}],
            entries=[{"project": "alpha", "duration": 900}],
            purged_sessions=[{"tool": "claude-code", "session_id": "s-1"}],
            annotates={"tool": "claude-code", "session_id": "s-1"},
            repo_hint="example.org/team/app", labels={"team": "invented"},
            corrected_version="1.2.3")
        decoded = events.decode_line(events.encode_event(event))
        self.assertEqual(decoded.state, "event")
        self.assertFalse(decoded.newer)
        self.assertEqual(decoded.event, event)

    def test_newer_line_of_an_unknown_kind_stays_left_out(self) -> None:
        """A line of a newer schema version that holds a kind this schema does not know is
        left out, not broken, even when a typed column of the table is in another shape
        too: the unknown kind decides first (`event-schema.md` › Encoding)."""
        decoded = events.decode_line(
            events.encode_event(sample_event(schema_version=NEWER, kind="daydream",
                                             writer_version=1)))
        self.assertEqual(decoded.state, "left_out")
        self.assertTrue(decoded.newer)
        self.assertIsNone(decoded.event)

    def test_a_left_out_line_keeps_the_fields_it_shows_in_known(self) -> None:
        decoded = events.decode_line(
            events.encode_event(sample_event(schema_version=NEWER, kind="daydream",
                                             writer_version=1)))
        self.assertEqual((decoded.state, decoded.event), ("left_out", None))
        self.assertEqual(decoded.known["timestamp"], sample_event()["timestamp"])
        self.assertEqual(decoded.known["kind"], "daydream")  # the column of the index
        self.assertNotIn("writer_version", decoded.known)   # another shape: dropped
        read = events.decode_line(events.encode_event(sample_event()))
        self.assertEqual(read.known, read.event)

    def test_event_uid_that_is_not_text_is_broken(self) -> None:
        for value in (7, ["u-1"], {"u": 1}):
            self._broken_of(event_uid=value)
        decoded = events.decode_line(
            events.encode_event(sample_event(event_uid="tool_call:toolu_w1")))
        self.assertEqual((decoded.state, decoded.event["event_uid"]),
                         ("event", "tool_call:toolu_w1"))

    def test_instant_that_the_calendar_does_not_hold_is_broken(self) -> None:
        for instant in ("2026-02-30T10:00:00.000Z", "2026-04-31T10:00:00.000Z",
                        "2025-02-29T10:00:00.000Z"):
            with self.subTest(instant=instant):
                self._broken_of(timestamp=instant)
        leap = events.decode_line(
            events.encode_event(sample_event(timestamp="2024-02-29T10:00:00.000Z")))
        self.assertEqual(leap.state, "event")

    def test_an_entry_without_duration_is_broken(self) -> None:
        self._broken_of(kind="timesheet_confirmation", day="2026-11-19",
                        entries=[{"project": "alpha", "note": "invented"}])

    def test_a_purged_session_without_tool_or_session_id_is_broken(self) -> None:
        for item in ({"tool": "claude-code"}, {"session_id": "s-1"},
                     {"tool": 5, "session_id": "s-1"}):
            with self.subTest(item=item):
                self._broken_of(kind="purge", purge_reason="content", purged_sessions=[item])

    def test_key_with_native_identifier(self) -> None:
        event = sample_event(native_id="m1", session_id="s-1", event_uid="u-1")
        self.assertEqual(events.event_key(event), events.EventKey("claude-code-jsonl", "m1"))

    def test_key_without_native_identifier(self) -> None:
        event = sample_event(session_id="s-1", event_uid="u-1")
        self.assertEqual(
            events.event_key(event),
            events.EventKey("claude-code-jsonl", session_id="s-1", event_uid="u-1"))

    def test_key_without_session_identifier(self) -> None:
        """The key of an event that holds neither a native identifier nor a session
        identifier, as the mapping of a record whose `sessionId` is absent gives: the key
        is the source and the event identifier, with the session part absent — the absent
        part of a key stays absent, as the key order reads it (`event-schema.md` › Keys
        and invariants)."""
        event = sample_event(event_uid="u-1")
        self.assertEqual(
            events.event_key(event),
            events.EventKey("claude-code-jsonl", session_id=None, event_uid="u-1"))

    def test_key_of_a_ledger_event(self) -> None:
        event = sample_event(source="ledger", event_uid="5e8f2c1a-9b4d-4e3a-8c7d-1f2e3a4b5c6d")
        self.assertEqual(
            events.event_key(event),
            events.EventKey("ledger", event_uid="5e8f2c1a-9b4d-4e3a-8c7d-1f2e3a4b5c6d"))

    def test_key_json_forms(self) -> None:
        self.assertEqual(events.EventKey("ledger", None, None, "u").to_json(),
                         {"source": "ledger", "event_uid": "u"})
        self.assertEqual(events.EventKey("claude-code-jsonl", "m1").to_json(),
                         {"source": "claude-code-jsonl", "native_id": "m1"})
        self.assertEqual(
            events.EventKey("claude-code-jsonl", session_id="s-1", event_uid="u-1").to_json(),
            {"source": "claude-code-jsonl", "session_id": "s-1", "event_uid": "u-1"})

    def test_key_from_json_reads_back_equal(self) -> None:
        keys = [
            events.EventKey("claude-code-jsonl", native_id="m1"),
            events.EventKey("claude-code-jsonl", session_id="s-1", event_uid="u-1"),
            events.EventKey("ledger", event_uid="u-2"),
        ]
        for key in keys:
            self.assertEqual(events.EventKey.from_json(key.to_json()), key)

    def test_absent_part_sorts_first(self) -> None:
        absent = sample_event(event_uid="u-1")
        given = sample_event(session_id="a", event_uid="u-2")
        self.assertLess(events.event_order(absent), events.event_order(given))
        self.assertLess(
            events.event_order(given),
            events.event_order(sample_event(session_id="b", event_uid="u-3")))

    def test_earliest_ingested_at_wins(self) -> None:
        early = (sample_event(ingested_at="2026-11-19T08:30:01.000Z"), "segments/a/2026-11.jsonl")
        late = (sample_event(ingested_at="2026-11-19T09:30:01.000Z"), "segments/b/2026-11.jsonl")
        self.assertEqual(events.winning_copy(early, late), early)
        self.assertEqual(events.winning_copy(late, early), early)

    def test_equal_instants_resolve_by_segment_name(self) -> None:
        same = "2026-11-19T08:30:01.000Z"
        first = (sample_event(ingested_at=same), "segments/a/2026-11.jsonl")
        second = (sample_event(ingested_at=same, event_uid="u-9"), "segments/b/2026-11.jsonl")
        self.assertEqual(events.winning_copy(first, second), first)
        self.assertEqual(events.winning_copy(second, first), first)

    def test_ledger_event_fields(self) -> None:
        moment = support.utc("2026-11-19T08:30:00.125")
        event = events.ledger_event(
            "timesheet_confirmation", "human", "0d5b3f52-9d8a-4c1e-b6e7-2a4f8e1d3c90", moment,
            {"day": "2026-11-19", "entries": [{"project": "p-1", "duration": 3600}]})
        self.assertEqual(event["schema_version"], 1)
        self.assertEqual(event["source"], "ledger")
        self.assertEqual(event["actor"], "human")
        self.assertEqual(event["kind"], "timesheet_confirmation")
        self.assertEqual(event["machine"], "0d5b3f52-9d8a-4c1e-b6e7-2a4f8e1d3c90")
        self.assertEqual(event["timestamp"], "2026-11-19T08:30:00.125Z")
        self.assertEqual(event["writer_version"], events.writer_version())
        self.assertNotIn("ingested_at", event)
        self.assertEqual(uuid.UUID(event["event_uid"]).version, 4)
        self.assertEqual(event["day"], "2026-11-19")
        self.assertEqual(event["entries"], [{"project": "p-1", "duration": 3600}])
        fixed = events.ledger_event(
            "annotation", "human", "m-1", moment, {"labels": {}},
            new_uid=lambda: "fixed-uid", version="5.0.0")
        self.assertEqual(fixed["event_uid"], "fixed-uid")
        self.assertEqual(fixed["writer_version"], "5.0.0")

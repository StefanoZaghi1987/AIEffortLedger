"""Tests of the configuration module: durations, patterns, the machine configuration, the
person configuration with its dated facts, its rules, and its report parameters, and the
writes of both configuration files."""

import unittest
from datetime import date, datetime, time, timezone
from operator import itemgetter
from pathlib import Path
from unittest import mock

import support
from ai_effort_ledger import configuration, events
from ai_effort_ledger.configuration import forms, values, writes
from ai_effort_ledger.configuration import person as person_file
from ai_effort_ledger.platform import salted_hash
from ai_effort_ledger.store import files as store_files

_PARAMETERS = ("idle_gap", "minimum_attention", "stale_limit", "headless_prompts",
               "timesheet_granularity", "language", "first_day_of_week")

# The person configuration of the tests, written by hand with invented values; the days
# and the instants are neutral examples.
_TOML_VALUES = """\
[[time_zone]]
zone = "Europe/Rome"
from = 2026-12-01T00:00:00Z

[[day_start]]
hour = 04:00:00
from = 2026-12-01
"""

# The same dated values, written as the basic strings that the command line appends (D5).
_STRING_VALUES = """\
[[time_zone]]
zone = "Europe/Rome"
from = "2026-12-01T00:00:00Z"

[[day_start]]
hour = "04:00"
from = "2026-12-01"
"""

_MINIMAL = """\
[[time_zone]]
zone = "Europe/Rome"
from = 1970-01-01T00:00:00Z
"""

_REPORT_TABLE = """\
[report]
idle_gap = "5min"
"""

_OPTION_TABLE = """\
[report]
idle_gap = "5min"
language = "it"
"""

_SINGLE_VALUES = """\
settle_time = "1h"

[[time_zone]]
zone = "Europe/Rome"
from = 1970-01-01T00:00:00Z

[report]
language = "it"
"""

_LATER_PHASES = """\
[[label_key]]
key = "tickets"

[[cost_source]]
name = "team"

type = "subscription"

[[price]]
provider = "example-provider"
model = "example-model"
currency = "EUR"
from = 2026-01-01
tokens = { input = "4" }
requests = { web_search = "0.01" }
price_factors = { speed = { fast = "2" } }

[[model_provider]]
model = "example-model"
provider = "example-provider"
from = 2026-01-01

[report]
first_day_of_week = "monday"
"""

_REMOVED_PHASE = """\
[[time_zone]]
zone = "Europe/Rome"
from = 1970-01-01T00:00:00Z

[[hourly_rate]]
amount = 40
currency = "EUR"
from = 2026-01-01
"""

_TOML_FAULT = """\
[[time_zone]]
zone = "Europe/Rome"
from = 2026-12-01T00:00:00Z extra
"""

_WRONG_ZONE = """\
[[time_zone]]
zone = "Europe/Nowhere"
from = 2026-12-01T00:00:00Z
"""

_DAY_STARTS = """\
# The day start hours of the test, invented.

preferred_remotes = ["origin", "upstream"]
[[day_start]]
hour = "04:00"
from = "2026-01-01"

# The person changed the hour.
[[day_start]]
hour = "08:30"
from = "2026-06-01"
"""

_RULES = """\
[[project]]
id = "example-product"
name = "Example Product"

[[work_item]]
project = "example-product"
id = "T-14"
name = "Example work item"

[[identity_rule]]
project = "example-product"
repository = "example/example-product"
branch = "release-*"
from = 2026-01-01
to = 2026-12-31

[[category_rule]]
tool = "mcp__*"
category = "web"
"""

_MACHINE_TOML = """\
machine = "0123456789abcdef"
installation = "5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f"
salt = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
store = 'D:\\Work\\Store'

[native_logs]
claude_code = ['D:\\Work\\Logs\\Claude Code']
"""

# The person configuration that an append starts from, with a comment and a blank line
# that the append has to keep.
_APPEND_START = """\
# The person configuration of the test, invented.

preferred_remotes = ["origin"]

[[day_start]]
hour = "04:00"
from = "2026-01-01"
"""

# The file that setup creates with the zone of the operating system, and without one.
_CREATED = """\
[[time_zone]]
zone = "Europe/Rome"
from = 1970-01-01T00:00:00Z

[[day_start]]
hour = 00:00:00
from = 1970-01-01
"""

_CREATED_DAY_ONLY = """\
[[day_start]]
hour = 00:00:00
from = 1970-01-01
"""


def _person(folder: Path, text: str) -> configuration.PersonConfiguration:
    """Write the person configuration text into the store folder and read it back."""
    (folder / "configuration.toml").write_text(text, encoding="utf-8")
    return configuration.read_person_configuration(folder)


_PROVIDER_ROW = """\
[[model_provider]]
model = "model-a"
provider = "provider-a.example"
from = 2026-12-01
"""


def _price(**changed: str | None) -> str:
    """The text of a price row with one table, each given key with the TOML value given,
    or without the key when the value is None."""
    held: dict[str, str | None] = {
        "provider": '"provider-a.example"', "model": '"model-a"', "currency": '"EUR"',
        "from": "2026-12-01", "tokens": '{ input = "4" }'} | changed
    lines = [f"{key} = {value}\n" for key, value in held.items() if value is not None]
    return "[[price]]\n" + "".join(lines)


class TestConfiguration(unittest.TestCase):
    """The reading of the configuration files follows the specification."""

    def test_duration_formats(self) -> None:
        p = configuration.parse_duration
        self.assertEqual((p("4h"), p("10min"), p("1h30min"), p("90s")), (14400, 600, 5400, 90))
        self.assertEqual(p("1:30", clock=True), 5400)
        with self.assertRaises(ValueError):
            p("4 hours")
        with self.assertRaises(ValueError):
            p("1:30")
        with self.assertRaises(ValueError):
            p("1:60", clock=True)

    def test_dated_values_as_toml_values_or_strings(self) -> None:
        # D5: both forms give the same entries.
        with support.TemporaryFolder() as folder:
            values = _person(folder, _TOML_VALUES)
            strings = _person(folder, _STRING_VALUES)
        expected_zone = configuration.TimeZoneEntry(
            "Europe/Rome", datetime(2026, 12, 1, tzinfo=timezone.utc), 1)
        expected_day = configuration.DayStartEntry(time(4, 0), date(2026, 12, 1), 5)
        self.assertEqual(values.time_zones, [expected_zone])
        self.assertEqual(values.day_starts, [expected_day])
        self.assertEqual(strings.time_zones, values.time_zones)
        self.assertEqual(strings.day_starts, values.day_starts)

    def test_the_definitions_of_the_forms(self) -> None:
        """The one definition of each form of a dated value, public in `configuration`,
        says of every text of the shared table whether it is a day, a local instant, an
        RFC 3339 instant with an offset or `Z`, or an hour (command-line.md › Form); every
        reader of a person's text reads its verdict, so what a version of `fromisoformat`
        would accept is not a form."""
        for one in support.FORM_TEXTS:
            with self.subTest(text=one.text):
                self.assertEqual(configuration.is_day(one.text), one.day)
                self.assertEqual(configuration.is_local_instant(one.text),
                                 one.local_instant)
                self.assertEqual(configuration.is_offset_instant(one.text),
                                 one.offset_instant)
                self.assertEqual(configuration.is_hour(one.text), one.hour)

    def test_a_month_is_four_digits_a_hyphen_and_a_month_of_the_calendar(self) -> None:
        """`is_month` holds `YYYY-MM` with a month from 01 to 12, and no other text
        (command-line.md › Form)."""
        self.assertTrue(configuration.is_month("2026-11"))
        self.assertTrue(configuration.is_month("2026-01"))
        self.assertTrue(configuration.is_month("2026-12"))
        for wrong in ("2026-13", "2026-00", "0000-11", "26-11", "2026-1", "2026/11",
                      "2026-11-01", "", "2026-11 ", "２０２６-11"):
            with self.subTest(wrong=wrong):
                self.assertFalse(configuration.is_month(wrong))

    def test_dated_basic_strings_read_the_forms_alone(self) -> None:
        """A dated value of the person configuration written as a basic string reads the
        form of its kind alone (command-line.md › Form): a text of no form makes the file
        unreadable with the line of its entry, the hour included; the words of the day of
        the run never name a day in the file."""
        cases = (
            (f'[[time_zone]]\nzone = "Europe/Rome"\nfrom = {{value}}\n', "offset_instant"),
            ("[[day_start]]\nhour = 04:00:00\nfrom = {value}\n", "day"),
            ('[[day_start]]\nhour = {value}\nfrom = 2026-12-01\n', "hour"),
        )
        for one in support.FORM_TEXTS:
            for entry_text, kind in cases:
                with self.subTest(text=one.text, entry=entry_text.splitlines()[0]):
                    takes = getattr(one, kind)
                    with support.TemporaryFolder() as folder:
                        path = folder / "configuration.toml"
                        path.write_text(_MINIMAL + "\n" + entry_text.format(
                            value=writes.basic_string(one.text)), encoding="utf-8")
                        if takes:
                            configuration.read_person_configuration(folder)
                        else:
                            with self.assertRaises(
                                configuration.ConfigurationUnreadable
                            ) as stopped:
                                configuration.read_person_configuration(folder)
                            self.assertEqual(stopped.exception.values,
                                             {"path": str(path), "line": 5})

    def test_append_checks_read_the_forms_alone(self) -> None:
        """The checks before an append read the same definitions: a dated value of no
        form stops the append with `wrong_value`, the key, the value, and the file
        unchanged; a value of a form is written and the file reads back."""
        cases = (
            ("time_zone", {"zone": "Europe/Rome"}, "from", "offset_instant"),
            ("day_start", {"hour": "04:00"}, "from", "day"),
            ("day_start", {"from": "2026-12-01"}, "hour", "hour"),
        )
        for one in support.FORM_TEXTS:
            for entry, held, key, kind in cases:
                values = {**held, key: one.text}
                with self.subTest(text=one.text, entry=entry, key=key):
                    with support.TemporaryFolder() as folder:
                        path = folder / "configuration.toml"
                        path.write_text(_MINIMAL, encoding="utf-8")
                        before = path.read_bytes()
                        if getattr(one, kind):
                            configuration.append_entry(folder, folder / "lock", entry,
                                                       values)
                            self.assertNotEqual(path.read_bytes(), before)
                        else:
                            with self.assertRaises(configuration.WrongValue) as stopped:
                                configuration.append_entry(folder, folder / "lock",
                                                           entry, values)
                            self.assertEqual(path.read_bytes(), before)
                            self.assertEqual(stopped.exception.values,
                                             {"key": key, "value": one.text})

    def test_defaults(self) -> None:
        # preferred_remotes ["origin"], settle_time 14400, ReportParameters().
        with support.TemporaryFolder() as folder:
            person = _person(folder, _MINIMAL)
        self.assertEqual(person.preferred_remotes, ["origin"])
        self.assertEqual(person.settle_time, 14400)
        defaults = configuration.ReportParameters()
        self.assertEqual(
            (defaults.idle_gap, defaults.minimum_attention, defaults.stale_limit,
             defaults.headless_prompts, defaults.timesheet_granularity, defaults.language,
             defaults.first_day_of_week),
            (600, 60, 14400, False, 900, "en", 1))
        parameters, layers = configuration.resolve_parameters({}, person)
        self.assertEqual(parameters, configuration.ReportParameters())
        self.assertEqual(layers, {name: "default" for name in _PARAMETERS})

    def test_report_table_overrides_defaults(self) -> None:
        # [report] idle_gap = "5min"
        with support.TemporaryFolder() as folder:
            person = _person(folder, _REPORT_TABLE)
        self.assertEqual(person.report, {"idle_gap": "5min"})
        parameters, layers = configuration.resolve_parameters({}, person)
        self.assertEqual(parameters.idle_gap, 300)
        self.assertEqual(layers["idle_gap"], "person")
        self.assertEqual(layers["stale_limit"], "default")

    def test_option_overrides_person(self) -> None:
        # layers "option", "person", "default"
        with support.TemporaryFolder() as folder:
            person = _person(folder, _OPTION_TABLE)
        options: dict[str, object] = {"idle_gap": 120, "headless_prompts": True}
        parameters, layers = configuration.resolve_parameters(options, person)
        self.assertEqual(
            (parameters.idle_gap, parameters.headless_prompts, parameters.language),
            (120, True, "it"))
        self.assertEqual(layers, {
            "idle_gap": "option",
            "minimum_attention": "default",
            "stale_limit": "default",
            "headless_prompts": "option",
            "timesheet_granularity": "default",
            "language": "person",
            "first_day_of_week": "default",
        })

    def test_single_values_are_the_keys_the_file_holds(self) -> None:
        """The reader names the single values that the file holds: no key when the file
        holds none, and each key it holds, outside the entries, so that a command shows
        the layer of a single value without reading the file again (configuration.md ›
        Format, › Order)."""
        with support.TemporaryFolder() as folder:
            self.assertEqual(_person(folder, _MINIMAL).single_values, frozenset())
            self.assertEqual(_person(folder, _DAY_STARTS).single_values,
                             frozenset({"preferred_remotes"}))
            self.assertEqual(_person(folder, _SINGLE_VALUES).single_values,
                             frozenset({"settle_time", "report"}))

    def test_dated_fact_conflict_names_the_first_repetition(self) -> None:
        """The function walks the rows in their order and gives the texts of the first row
        that repeats the key of an earlier row and of that earlier row — the earlier one
        first, whatever stands between the two; rows of distinct keys, or none, give None
        (configuration.md › Format)."""
        rows = [("a", 1), ("b", 2), ("c", 3), ("d", 2), ("e", 1)]
        key_of, describe = itemgetter(1), itemgetter(0)
        self.assertEqual(values.dated_fact_conflict(rows, key_of, describe), ("b", "d"))
        self.assertEqual(values.dated_fact_conflict(
            [("d", 2), ("a", 1), ("b", 2), ("e", 1)], key_of, describe), ("d", "b"))
        self.assertIsNone(values.dated_fact_conflict(rows[:3], key_of, describe))
        self.assertIsNone(values.dated_fact_conflict((), key_of, describe))

    def test_later_phase_keys_are_accepted(self) -> None:
        # [[label_key]], [[cost_source]], [[price]], [[model_provider]], first_day_of_week
        with support.TemporaryFolder() as folder:
            person = _person(folder, _LATER_PHASES)
        self.assertEqual(person.time_zones, [])
        self.assertEqual(person.day_starts, [])
        self.assertEqual(person.projects, [])
        self.assertEqual(person.work_items, [])
        self.assertEqual(person.identity_rules, [])
        self.assertEqual(person.category_rules, [])
        self.assertEqual(person.report, {"first_day_of_week": 1})

    def _left_out(self, key: str, path: Path, line: int) -> dict:
        """The warning of one key that the reader leaves out (configuration.md › Format)."""
        return {"code": "configuration_entry_unknown",
                "values": {"key": key, "file": str(path), "line": line}}

    def test_a_top_level_first_day_of_week_is_left_out(self) -> None:
        """`first_day_of_week` is a key of the `[report]` table (configuration.md ›
        Format): written at the top level of the file it names no key that the section
        gives that level, so the reader leaves it out with a warning at the line of the
        key, and no report takes it."""
        text = 'first_day_of_week = "mon"\n\n' + _MINIMAL
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, text)
        self.assertEqual(person.warnings, (self._left_out("first_day_of_week", path, 1),))
        self.assertEqual(person.report, {})
        self.assertEqual(person.single_values, frozenset())
        self.assertEqual(len(person.time_zones), 1)

    def test_an_entry_the_version_does_not_know_is_left_out_whole(self) -> None:
        # [[hourly_rate]] of _REMOVED_PHASE -> one warning (key "hourly_rate", line 5);
        # the rest applies
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, _REMOVED_PHASE)
        self.assertEqual(person.warnings, (self._left_out("hourly_rate", path, 5),))
        self.assertEqual([entry.zone for entry in person.time_zones], ["Europe/Rome"])

    def test_a_single_value_is_left_out_at_its_key_line(self) -> None:
        """A single value that the Format section does not name is left out at the line
        of its own assignment: no header names the key, so the reader takes the line that
        `_key_line` finds; the single value before it applies (configuration.md ›
        Format)."""
        text = 'preferred_remotes = ["origin", "upstream"]\nnonsense = true\n\n' + _MINIMAL
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, text)
        self.assertEqual(person.warnings, (self._left_out("nonsense", path, 2),))
        self.assertEqual(person.preferred_remotes, ["origin", "upstream"])
        self.assertEqual(person.single_values, frozenset({"preferred_remotes"}))

    def test_a_table_the_version_does_not_know_is_left_out_whole(self) -> None:
        """A single-table header that the Format section does not name, such as a
        `[reportx]` written for `[report]`, matches no assignment line: the reader leaves
        the table out at the line of the header, wherever in the file the header sits, and
        the keys inside it give no warning of their own (configuration.md › Format)."""
        text = "\n".join([
            "[[time_zone]]",
            'zone = "Europe/Rome"',
            "from = 1970-01-01T00:00:00Z",
            "",
            "[[day_start]]",
            "hour = 04:00:00",
            "from = 2026-12-01",
            "",
            "# The table of the report follows, its name mistyped; a single value here",
            "# would be a key of the last `[[day_start]]` entry.",
            "",
            "[reportx]",
            'idle_gap = "5min"',
            "nonsense = true",
        ]) + "\n"
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, text)
        self.assertEqual(person.warnings, (self._left_out("reportx", path, 12),))
        self.assertEqual(person.report, {})
        self.assertEqual(len(person.day_starts), 1)

    def test_unreadable_file_names_the_line(self) -> None:
        # ConfigurationUnreadable with line 3
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_TOML_FAULT, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.code, "configuration_unreadable")
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 3})
        self.assertEqual(stopped.exception.exit_code, 1)

    def test_entry_line_is_its_header_line(self) -> None:
        # [[day_start]] at lines 4 and 9 -> line 4, line 9
        with support.TemporaryFolder() as folder:
            person = _person(folder, _DAY_STARTS)
        self.assertEqual([entry.line for entry in person.day_starts], [4, 9])
        self.assertEqual(
            [entry.hour for entry in person.day_starts], [time(4, 0), time(8, 30)])
        self.assertEqual(
            [entry.start for entry in person.day_starts], [date(2026, 1, 1), date(2026, 6, 1)])
        self.assertEqual(person.preferred_remotes, ["origin", "upstream"])

    def test_valid_toml_with_wrong_value_is_unreadable_with_line(self) -> None:
        # zone "Europe/Nowhere"
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_WRONG_ZONE, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 1})

    def test_language_outside_the_languages_is_unreadable_with_line(self) -> None:
        text = _MINIMAL + '\n[report]\nlanguage = "fr"\n'  # the key is on line 6
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
            self.assertEqual(stopped.exception.values, {"path": str(path), "line": 6})
            for language in ("en", "it"):
                path.write_text(text.replace('"fr"', f'"{language}"'), encoding="utf-8")
                person = configuration.read_person_configuration(folder)
                self.assertEqual(person.report["language"], language)

    def test_first_day_of_week_reads_a_number_or_the_name_of_a_day(self) -> None:
        """The key holds the ISO 8601 number of the day, or the name of a day in English or
        in Italian, whose accent and case do not count; the reader keeps the number
        (configuration.md › Format; command-line.md › Form)."""
        cases = (("6", 6), ('"sabato"', 6), ('"Saturday"', 6), ('"lunedì"', 1),
                 ('"lunedi"', 1), ('"Domenica"', 7))
        for written, number in cases:
            with self.subTest(written=written), support.TemporaryFolder() as folder:
                text = f"{_MINIMAL}\n[report]\nfirst_day_of_week = {written}\n"
                person = _person(folder, text)
                self.assertEqual(person.report["first_day_of_week"], number)
                parameters, layers = configuration.resolve_parameters({}, person)
                self.assertEqual(parameters.first_day_of_week, number)
                self.assertEqual(layers["first_day_of_week"], "person")

    def test_a_first_day_of_week_outside_the_week_is_unreadable_at_its_key_line(self) -> None:
        """A number outside 1 to 7, a text that names no day, and a value of another type
        make the file unreadable at the line of the key (configuration.md › Format)."""
        for written in ("0", "8", '"mon"', "true", "6.0", '""'):
            with self.subTest(written=written), support.TemporaryFolder() as folder:
                path = folder / "configuration.toml"
                path.write_text(f"{_MINIMAL}\n[report]\nfirst_day_of_week = {written}\n",
                                encoding="utf-8")
                with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                    configuration.read_person_configuration(folder)
                self.assertEqual(stopped.exception.values, {"path": str(path), "line": 6})

    def test_the_default_is_monday(self) -> None:
        """The first day of the week is Monday by default, as in ISO 8601 (metrics.md ›
        Days)."""
        self.assertEqual(configuration.ReportParameters().first_day_of_week, 1)
        with support.TemporaryFolder() as folder:
            person = _person(folder, _MINIMAL)
        self.assertNotIn("first_day_of_week", person.report)
        parameters, layers = configuration.resolve_parameters({}, person)
        self.assertEqual(parameters.first_day_of_week, 1)
        self.assertEqual(layers["first_day_of_week"], "default")

    def test_parse_first_day_of_week_names_the_fourteen_days(self) -> None:
        """Each of the seven English and the seven Italian names gives the ISO 8601 number
        of its day, in any case and with or without its accent; any other text raises
        ValueError (command-line.md › Form)."""
        names = (("monday", "lunedì"), ("tuesday", "martedì"), ("wednesday", "mercoledì"),
                 ("thursday", "giovedì"), ("friday", "venerdì"), ("saturday", "sabato"),
                 ("sunday", "domenica"))
        for number, (english, italian) in enumerate(names, start=1):
            for name in (english, italian, english.upper(), italian.upper(),
                         italian.replace("ì", "i"), english.capitalize()):
                with self.subTest(name=name):
                    self.assertEqual(configuration.parse_first_day_of_week(name), number)
        for text in ("", "mon", "lun", "1", "7", " monday", "monday ", "mondays",
                     "montag"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                configuration.parse_first_day_of_week(text)

    def test_a_key_of_the_report_table_is_left_out_at_its_key_line(self) -> None:
        """A key of the `[report]` table that the Format section does not name is left
        out at the line of the key; the other keys of the table apply (configuration.md ›
        Format)."""
        text = _MINIMAL + '\n[report]\nidle_gap = "5min"\nnonsense = true\n'
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, text)
        self.assertEqual(person.warnings, (self._left_out("nonsense", path, 7),))
        self.assertEqual(person.report, {"idle_gap": "5min"})

    def test_missing_person_configuration_stops_with_setup_required(self) -> None:
        with support.TemporaryFolder() as folder:
            with self.assertRaises(configuration.SetupRequired) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.code, "setup_required")
        self.assertEqual(stopped.exception.values, {})
        self.assertEqual(stopped.exception.exit_code, 1)

    def test_rules_and_names_read_with_lines(self) -> None:
        with support.TemporaryFolder() as folder:
            person = _person(folder, _RULES)
        self.assertEqual(
            person.projects,
            [configuration.ProjectName("example-product", "Example Product")])
        self.assertEqual(
            person.work_items,
            [configuration.WorkItemName("example-product", "T-14", "Example work item")])
        self.assertEqual(
            person.identity_rules,
            [configuration.IdentityRule(
                project="example-product", repository="example/example-product", folder=None,
                branch="release-*", first=date(2026, 1, 1), last=date(2026, 12, 31), line=10)])
        self.assertEqual(
            person.category_rules,
            [configuration.CategoryRule("mcp__*", "web", 17)])

    def test_identity_rule_needs_a_condition(self) -> None:
        text = '[[identity_rule]]\nproject = "example-product"\n'
        with support.TemporaryFolder() as folder:
            (folder / "configuration.toml").write_text(text, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable):
                configuration.read_person_configuration(folder)

    def test_a_key_inside_an_entry_is_left_out_and_the_rule_applies(self) -> None:
        """A typo in an optional key of an identity rule warns, and the rule applies
        without it (configuration.md › Format)."""
        text = ('[[identity_rule]]\n'
                'project = "project-a"\n'
                'repository = "example/project-a"\n'
                'brnach = "release-*"\n')
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(text, encoding="utf-8")
            person = configuration.read_person_configuration(folder)
        self.assertEqual(person.identity_rules, [configuration.IdentityRule(
            project="project-a", repository="example/project-a", folder=None, branch=None,
            first=None, last=None, line=1)])
        self.assertEqual(person.warnings, ({"code": "configuration_entry_unknown", "values": {
            "key": "brnach", "file": str(path), "line": 1}},))

    def test_the_same_unknown_key_in_two_entries_warns_twice(self) -> None:
        # "brnach" in two identity rules -> two warnings, lines 1 and 5
        rule = ('[[identity_rule]]\n'
                'project = "project-a"\n'
                'repository = "example/project-a"\n'
                'brnach = "release-*"\n')
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, rule + rule)
        self.assertEqual(person.warnings, (self._left_out("brnach", path, 1),
                                           self._left_out("brnach", path, 5)))
        self.assertEqual([one.line for one in person.identity_rules], [1, 5])

    def test_the_warnings_come_in_the_order_of_the_lines_of_the_file(self) -> None:
        # [report] with nonsense at line 2, an identity rule with brnach at line 4, [reportx] at
        # line 8, the entries of _MINIMAL after them -> the lines of the warnings are [2, 4, 8],
        # although the reader reads [report] last
        text = "\n".join([
            "[report]",
            "nonsense = true",
            "",
            "[[identity_rule]]",
            'project = "project-a"',
            'repository = "example/project-a"',
            'brnach = "release-*"',
            "[reportx]",
            'idle_gap = "5min"',
            "",
        ]) + _MINIMAL
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            person = _person(folder, text)
        self.assertEqual(person.warnings, (self._left_out("nonsense", path, 2),
                                           self._left_out("brnach", path, 4),
                                           self._left_out("reportx", path, 8)))
        self.assertEqual(person.report, {})
        self.assertEqual(len(person.time_zones), 1)

    def test_a_wrong_form_in_a_known_key_is_still_unreadable(self) -> None:
        """A value of the wrong form in a key that the version knows makes the file
        unreadable, and so does an entry without a key that it needs once the reader has
        left out a key that it does not know (configuration.md › Format; ADR 0030)."""
        cases = (
            (_WRONG_ZONE, 1),
            ('[[identity_rule]]\nproject = "project-a"\nbrnach = "release-*"\n', 1),
        )
        for text, line in cases:
            with self.subTest(text=text.splitlines()[1]), \
                    support.TemporaryFolder() as folder:
                path = folder / "configuration.toml"
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                    configuration.read_person_configuration(folder)
                self.assertEqual(stopped.exception.values, {"path": str(path), "line": line})

    def test_later_phase_entries_give_no_warning(self) -> None:
        # [[label_key]], [[cost_source]], [[price]], [[model_provider]], on _LATER_PHASES
        # -> person.warnings == ()
        with support.TemporaryFolder() as folder:
            person = _person(folder, _LATER_PHASES)
        self.assertEqual(person.warnings, ())

    def test_price_rows_read_with_their_tables(self) -> None:
        """A price row reads with its three tables as the texts of the file, any number of
        decimals included (configuration.md › Format)."""
        text = (
            "[[price]]\n"
            'provider = "provider-a.example"\n'
            'model = "model-a"\n'
            'currency = "USD"\n'
            "from = 2026-12-01\n"
            "input_length_above = 200000\n"
            'tokens = { input = "4", output = "20.123456789" }\n'
            'requests = { web_search = "0.01" }\n'
            'price_factors = { speed = { fast = "2", standard = "1" } }\n'
        )
        with support.TemporaryFolder() as folder:
            person = _person(folder, _MINIMAL + "\n" + text)
        self.assertEqual(person.prices, (configuration.PriceRow(
            provider="provider-a.example", model="model-a", currency="USD",
            first=date(2026, 12, 1), input_length_above=200000,
            tokens={"input": "4", "output": "20.123456789"},
            requests={"web_search": "0.01"},
            price_factors={"speed": {"fast": "2", "standard": "1"}}, line=5),))
        self.assertEqual(person.warnings, ())

    def test_a_row_written_as_config_add_writes_it_reads_the_same(self) -> None:
        """The day and the whole number of a price row are TOML values or basic strings,
        the same row to the reader (configuration.md › Format)."""
        rows = []
        for first, above in (("2026-12-01", "200000"), ('"2026-12-01"', '"200000"')):
            with support.TemporaryFolder() as folder:
                rows.append(_person(folder, _price(**{
                    "from": first, "input_length_above": above})).prices)
        self.assertEqual(rows[0], rows[1])
        self.assertEqual((rows[0][0].first, rows[0][0].input_length_above),
                         (date(2026, 12, 1), 200000))

    def test_an_absent_key_of_a_price_row_reads_empty(self) -> None:
        """A price row needs one of its three tables; the others read as empty, and a row
        without a threshold holds None."""
        with support.TemporaryFolder() as folder:
            row = _person(folder, _price()).prices[0]
        self.assertEqual((row.input_length_above, row.tokens, row.requests, row.price_factors),
                         (None, {"input": "4"}, {}, {}))

    def test_a_price_row_without_a_table_is_unreadable(self) -> None:
        """An entry with none of its three tables is without a key that it needs."""
        self._unreadable_entry(_price(tokens=None))

    def test_a_price_row_with_a_value_of_a_wrong_form_is_unreadable(self) -> None:
        """A value of the wrong form, and an entry without a key that it needs, make the
        file unreadable at the line of the entry (configuration.md › Format)."""
        cases = (
            ("currency", '"usd"'), ("currency", None),
            ("tokens", "{ input = 4 }"), ("tokens", '{ input = "-4" }'), ("tokens", '"4"'),
            ("requests", '{ web_search = "x" }'),
            ("price_factors", '{ speed = "2" }'),
            ("price_factors", "{ speed = { fast = 2 } }"),
            ("input_length_above", '"200000.5"'), ("input_length_above", "200000.5"),
            ("input_length_above", "-1"), ("input_length_above", "true"),
            ("input_length_above", f'"{"1" * 5000}"'),
            ("from", '"2026-13-01"'), ("from", None),
            ("model", '""'), ("provider", '""'), ("provider", None),
        )
        for key, value in cases:
            with self.subTest(key=key, value=value):
                self._unreadable_entry(_price(**{key: value}))

    def test_provider_rows_read(self) -> None:
        """A provider row gives the provider of a model from a local day."""
        with support.TemporaryFolder() as folder:
            person = _person(folder, _MINIMAL + "\n" + _PROVIDER_ROW)
        self.assertEqual(person.providers, (configuration.ProviderRow(
            "model-a", "provider-a.example", date(2026, 12, 1), 5),))
        self.assertEqual(person.warnings, ())

    def test_a_provider_row_with_a_wrong_or_absent_value_is_unreadable(self) -> None:
        for old, new in (('"model-a"', '""'), ('provider = "provider-a.example"\n', ""),
                         ("2026-12-01", '"2026-12"')):
            with self.subTest(new=new):
                self._unreadable_entry(_PROVIDER_ROW.replace(old, new))

    def test_the_price_and_provider_readers_leave_out_an_unknown_key(self) -> None:
        """A key that the Format table does not name for a price or a provider row is left
        out with its warning; the keys inside the three tables of a price are never
        unknown (ADR 0030)."""
        price = _price(tokens='{ any_category = "4" }',
                       price_factors='{ any_factor = { any_value = "2" } }')
        for field, text in (("prices", price), ("providers", _PROVIDER_ROW)):
            with self.subTest(entry=field), support.TemporaryFolder() as folder:
                person = _person(folder, text + 'extra = "x"\n')
                self.assertEqual(person.warnings, (
                    self._left_out("extra", folder / "configuration.toml", 1),))
                self.assertEqual(len(getattr(person, field)), 1)

    def test_two_rows_of_one_key_and_one_start_are_a_dated_fact_conflict(self) -> None:
        """The key of a price row is its provider, model, and threshold, and that of a
        provider row its model; two rows of one key from one day give the texts of the
        two (configuration.md › Format)."""
        price = _price(currency='"USD"')
        with support.TemporaryFolder() as folder:
            rows = _person(folder, "\n".join((
                price, _price(currency='"EUR"'), _PROVIDER_ROW,
                _PROVIDER_ROW.replace("provider-a", "provider-b"))))
        self.assertEqual(
            configuration.dated_fact_conflict(
                rows.prices, person_file._price_key, person_file._describe_price),
            ("price provider-a.example model-a USD from 2026-12-01",
             "price provider-a.example model-a EUR from 2026-12-01"))
        self.assertEqual(
            configuration.dated_fact_conflict(
                rows.providers, person_file._provider_key, person_file._describe_provider),
            ("model_provider model-a provider-a.example from 2026-12-01",
             "model_provider model-a provider-b.example from 2026-12-01"))
        apart = "\n".join((
            price, _price(input_length_above="200000"), _price(**{"from": "2026-12-02"}),
            _price(model='"model-b"'), _price(provider='"provider-b.example"'),
            _PROVIDER_ROW, _PROVIDER_ROW.replace("12-01", "12-02"),
            _PROVIDER_ROW.replace("model-a", "model-b")))
        with support.TemporaryFolder() as folder:
            rows = _person(folder, apart)
        self.assertIsNone(configuration.dated_fact_conflict(
            rows.prices, person_file._price_key, person_file._describe_price))
        self.assertIsNone(configuration.dated_fact_conflict(
            rows.providers, person_file._provider_key, person_file._describe_provider))
        self.assertEqual(person_file._describe_price(rows.prices[1]),
                         "price provider-a.example model-a EUR above 200000 from 2026-12-01")

    def _unreadable_entry(self, entry: str) -> None:
        """The entry, after the entries of `_MINIMAL`, makes the file unreadable at the
        line of its header."""
        with support.TemporaryFolder() as folder:
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                _person(folder, _MINIMAL + "\n" + entry)
        self.assertEqual(stopped.exception.values["line"], 5)

    def test_every_entry_reader_leaves_out_a_key_the_format_does_not_name(self) -> None:
        """Every reader of an entry leaves out a key that the Keys column of the Format
        table does not name for it, with a warning at the line of the entry's header, and
        the entry reads back without it (configuration.md › Format)."""
        cases = (
            ("time_zones",
             '[[time_zone]]\n'
             'zone = "Europe/Rome"\n'
             "from = 2026-12-01T00:00:00Z\n"
             'extra = "x"\n'),
            ("day_starts",
             "[[day_start]]\n"
             "hour = 04:00:00\n"
             "from = 2026-12-01\n"
             'extra = "x"\n'),
            ("projects",
             "[[project]]\n"
             'id = "example-product"\n'
             'name = "Example Product"\n'
             'extra = "x"\n'),
            ("work_items",
             "[[work_item]]\n"
             'project = "example-product"\n'
             'id = "T-14"\n'
             'name = "Example work item"\n'
             'extra = "x"\n'),
            ("identity_rules",
             "[[identity_rule]]\n"
             'project = "example-product"\n'
             'repository = "example/example-product"\n'
             'extra = "x"\n'),
            ("category_rules",
             "[[category_rule]]\n"
             'tool = "mcp__*"\n'
             'category = "web"\n'
             'extra = "x"\n'),
        )
        for field, entry_text in cases:
            with self.subTest(entry=field), support.TemporaryFolder() as folder:
                path = folder / "configuration.toml"
                person = _person(folder, entry_text)
                self.assertEqual(person.warnings, (self._left_out("extra", path, 1),))
                self.assertEqual(len(getattr(person, field)), 1)

    def test_machine_configuration_reads_back_equal(self) -> None:
        # native_logs with Windows paths
        with support.TemporaryFolder() as folder:
            self.assertIsNone(configuration.read_machine_configuration(folder))
            (folder / "machine.toml").write_text(_MACHINE_TOML, encoding="utf-8")
            value = configuration.read_machine_configuration(folder)
        self.assertEqual(value, configuration.MachineConfiguration(
            machine="0123456789abcdef",
            installation="5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f",
            salt="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            store=r"D:\Work\Store",
            native_logs={"claude_code": [r"D:\Work\Logs\Claude Code"]}))

    def test_pattern_matches(self) -> None:
        # "mcp__*" matches "mcp__a__b"; "Edit" does not match "edit"
        matches = configuration.pattern_matches
        self.assertTrue(matches("mcp__*", "mcp__a__b"))
        self.assertFalse(matches("Edit", "edit"))
        self.assertTrue(matches("release-*", "release-1"))
        self.assertFalse(matches("release-*", "pre-release-1"))
        self.assertTrue(matches("*edit*", "built an editor"))
        self.assertTrue(matches("a*b*c", "a one b two c"))

    def test_a_duration_is_a_text_alone(self) -> None:
        """A duration is a text of whole numbers with the units `h`, `min`, and `s`
        (configuration.md › Format): a whole number names no duration, so `settle_time`
        and a duration key of the `[report]` table written as an integer make the file
        unreadable at the line of the key, while the text reads back whole seconds."""
        cases = (
            ("settle_time = 14400\n\n", 1),
            ("[report]\nidle_gap = 300\n\n", 2),
        )
        for added, line in cases:
            with self.subTest(text=added.splitlines()[0]):
                with support.TemporaryFolder() as folder:
                    path = folder / "configuration.toml"
                    path.write_text(added + _MINIMAL, encoding="utf-8")
                    with self.assertRaises(
                        configuration.ConfigurationUnreadable
                    ) as stopped:
                        configuration.read_person_configuration(folder)
                    self.assertEqual(stopped.exception.values,
                                     {"path": str(path), "line": line})
        with support.TemporaryFolder() as folder:
            person = _person(folder, 'settle_time = "4h"\n\n' + _MINIMAL)
        self.assertEqual(person.settle_time, 14400)

    def test_a_header_inside_a_text_value_names_no_entry(self) -> None:
        """A `[[name]]` header that a multi-line string value holds names no entry, so
        the entry after it keeps the line of its own header (configuration.md › Format)."""
        text = (
            "[[project]]\n"
            'id = "example-product"\n'
            'name = """\n'
            "[[day_start]]\n"
            '"""\n'
            "\n"
            "[[day_start]]\n"
            "hour = 04:00:00\n"
            "from = 2026-12-01\n"
        )
        with support.TemporaryFolder() as folder:
            person = _person(folder, text)
        self.assertEqual(person.projects, [configuration.ProjectName(
            "example-product", "[[day_start]]\n")])
        self.assertEqual([entry.line for entry in person.day_starts], [7])

    def test_an_indented_header_names_its_entry(self) -> None:
        """A header written behind spaces on its line names its entry as a header at the
        start of the line does."""
        text = ('preferred_remotes = ["origin"]\n'
                "  [[day_start]]\n"
                "hour = 04:00:00\n"
                "from = 2026-12-01\n")
        with support.TemporaryFolder() as folder:
            person = _person(folder, text)
        self.assertEqual([entry.line for entry in person.day_starts], [2])

    def test_an_unreadable_entry_behind_a_text_value_names_its_line(self) -> None:
        """A value that the reader cannot accept behind a multi-line string value stops
        the reader at the line of its entry, not at a line that the string holds."""
        text = (
            "[[project]]\n"
            'id = "alpha"\n'
            'name = """a note of the person\n'
            "[[time_zone]]\n"
            '"""\n'
            "\n"
            "[[time_zone]]\n"
            'zone = "Europe/Nowhere"\n'
            "from = 2026-12-01T00:00:00Z\n"
        )
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 7})

    def test_a_line_ending_backslash_still_counts_its_line(self) -> None:
        """A backslash at the end of a line in a multi-line basic string is valid TOML and
        the newline after it is a line of the file, so a header behind it keeps its line.
        The reader gets the text from `read_text`, which turns a CRLF into a newline, so
        no CRLF reaches the scan."""
        text = 'note = """first \\\nsecond"""\n[[project]]\nname = "a"\n'
        self.assertEqual(values._header_lines(text, "project"), [3])

    def test_a_comment_runs_to_the_end_of_its_line(self) -> None:
        """Triple quotes inside a comment open no string, so both entries behind it keep
        their lines, and an unreadable second entry names its own line."""
        text = (
            "[[time_zone]]\n"
            'zone = "Europe/Rome"\n'
            "from = 2026-12-01T00:00:00Z\n"
            "# a note with ''' and \"\"\" in it\n"
            "[[time_zone]]\n"
            'zone = "Europe/Paris"\n'
            "from = 2027-01-01T00:00:00Z\n"
        )
        with support.TemporaryFolder() as folder:
            person = _person(folder, text)
            self.assertEqual([entry.line for entry in person.time_zones], [1, 5])
            path = folder / "configuration.toml"
            path.write_text(text.replace("Paris", "Nowhere"), encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values["line"], 5)

    def test_no_entry_is_dropped_when_a_header_is_not_found(self) -> None:
        """A quoted header is valid TOML that the scan does not find: every entry that
        tomllib read is still returned, an entry that the scan did not place with the
        line of the first header the scan found."""
        text = (
            "[[day_start]]\n"
            "hour = 04:00:00\n"
            "from = 2026-12-01\n"
            '[["day_start"]]\n'
            "hour = 05:00:00\n"
            "from = 2027-01-01\n"
        )
        with support.TemporaryFolder() as folder:
            person = _person(folder, text)
        self.assertEqual([entry.line for entry in person.day_starts], [1, 1])

    def test_the_machine_refuses_an_empty_text(self) -> None:
        """An empty installation, salt, or store is an unreadable machine configuration:
        an empty text is a value that no key holds, and every reader would silently read
        it as absent."""
        for key in ("installation", "salt", "store"):
            with self.subTest(key=key), support.TemporaryFolder() as folder:
                path = folder / "machine.toml"
                text = f'machine = "0123456789abcdef"\n{key} = ""\n'
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                    configuration.read_machine_configuration(folder)
                self.assertEqual(stopped.exception.values, {"path": str(path), "line": 2})

    def test_an_empty_condition_is_unreadable(self) -> None:
        """A condition of an identity rule that the key is present for holds a text, and
        an empty text is a value the reader cannot accept as any empty value, not a rule
        that matches no event in silence."""
        text = '[[identity_rule]]\nproject = "example-product"\nbranch = ""\n'
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values, {"path": str(path), "line": 1})

    def test_a_category_outside_the_eight_is_unreadable(self) -> None:
        """A category rule gives one of the eight tool categories of the event schema;
        any other category makes the file unreadable at the line of the entry
        (configuration.md › Format)."""
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_RULES.replace('category = "web"', 'category = "paint"'),
                            encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(folder)
        self.assertEqual(stopped.exception.values["line"], 17)

    def test_a_relative_folder_in_a_rule_is_unreadable(self) -> None:
        """A folder in a rule is an absolute folder: it starts at `/` or `\\`, at a drive
        letter and a separator, or at the server of a UNC path; a relative folder makes
        the file unreadable at the line of the entry (configuration.md › Matching)."""
        for folder in ("home/u", "Work", "D:Work", "./x", "../Work"):
            with self.subTest(folder=folder), support.TemporaryFolder() as work:
                path = work / "configuration.toml"
                path.write_text(_RULES.replace('branch = "release-*"\n',
                                               f'branch = "release-*"\nfolder = "{folder}"\n'),
                                encoding="utf-8")
                with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                    configuration.read_person_configuration(work)
                self.assertEqual(stopped.exception.values["line"], 10)
        for kept in ("/home/u", r"\home\u", r"D:\Work", "D:/Work", r"\\server\share\x"):
            self.assertTrue(configuration.is_absolute_folder(kept), kept)

    def test_a_to_before_its_from_is_unreadable(self) -> None:
        """An entry whose `to` comes before its `from` makes the file unreadable at the
        line of the entry (configuration.md › Format)."""
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text(_RULES.replace("2026-01-01", "2027-01-05"), encoding="utf-8")
            with self.assertRaises(configuration.ConfigurationUnreadable) as stopped:
                configuration.read_person_configuration(work)
            self.assertEqual(stopped.exception.values["line"], 10)

    def test_config_add_refuses_a_relative_folder_and_a_reversed_range(self) -> None:
        """Before it appends, the append checks an absolute folder and a `to` that does
        not come before its `from`; a wrong value leaves the file as it was
        (configuration.md › Writes)."""
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text("", encoding="utf-8")
            for values in ({"project": "example-product", "folder": "Work"},
                           {"project": "example-product", "from": "2026-12-05",
                            "to": "2026-12-01"}):
                with self.subTest(values=values), self.assertRaises(configuration.WrongValue):
                    configuration.append_entry(work, work / "lock", "identity_rule", values)
                self.assertEqual(path.read_text(encoding="utf-8"), "")


class TestConfigurationWrites(unittest.TestCase):
    """The writes of the configuration follow the specification: the entry that the
    command line appends at the end of the person configuration, the file that setup
    creates, and the machine configuration that setup writes as a whole."""

    def test_append_writes_basic_strings_at_end(self) -> None:
        # comments and layout of the file stay byte for byte
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_APPEND_START, encoding="utf-8")
            values = configuration.append_entry(
                folder, folder / "lock", "project",
                {"id": "example-product", "name": "Example Product"})
            text = path.read_text(encoding="utf-8")
            person = configuration.read_person_configuration(folder)
        self.assertEqual(values, {"id": "example-product", "name": "Example Product"})
        self.assertEqual(text, _APPEND_START + "[[project]]\n"
                         'id = "example-product"\n'
                         'name = "Example Product"\n')
        self.assertEqual(person.projects,
                         [configuration.ProjectName("example-product", "Example Product")])
        self.assertEqual(person.day_starts,
                         [configuration.DayStartEntry(time(4, 0), date(2026, 1, 1), 5)])

    def test_value_cannot_add_an_entry(self) -> None:
        # name 'a"\n[[project]]\nid = "x' -> one entry, exact text
        name = 'a"\n[[project]]\nid = "x'
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text("", encoding="utf-8")
            configuration.append_entry(folder, folder / "lock", "project",
                                       {"id": "example-product", "name": name})
            text = path.read_text(encoding="utf-8")
            person = configuration.read_person_configuration(folder)
        self.assertEqual(text, "[[project]]\n"
                         'id = "example-product"\n'
                         'name = "a\\"\\n[[project]]\\nid = \\"x"\n')
        self.assertEqual(len(person.projects), 1)
        self.assertEqual(person.projects, [configuration.ProjectName("example-product", name)])

    def test_append_keeps_non_ascii_and_backslashes(self) -> None:
        # folder r"D:\Work\Città Example" reads back equal
        folder_name = "D:\\Work\\Città Example"
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text("", encoding="utf-8")
            configuration.append_entry(folder, folder / "lock", "identity_rule",
                                       {"project": "example-product", "folder": folder_name})
            person = configuration.read_person_configuration(folder)
        rule = configuration.IdentityRule(project="example-product", repository=None,
                                          folder=folder_name, branch=None, first=None,
                                          last=None, line=1)
        self.assertEqual(person.identity_rules, [rule])

    def test_wrong_values_stop_with_exit_2(self) -> None:
        # zone "Mars/Base", hour "25:00", category "cooking", time-zone "from"
        # "2026-12-01" (needs an RFC 3339 instant)
        cases = [
            ("time_zone", {"zone": "Mars/Base", "from": "2026-12-01T00:00:00Z"}, "zone"),
            ("day_start", {"hour": "25:00", "from": "2026-12-01"}, "hour"),
            ("category_rule", {"tool": "mcp__*", "category": "cooking"}, "category"),
            ("time_zone", {"zone": "Europe/Rome", "from": "2026-12-01"}, "from"),
        ]
        for entry, values, key in cases:
            with self.subTest(entry=entry, key=key):
                with support.TemporaryFolder() as folder:
                    path = folder / "configuration.toml"
                    path.write_text(_MINIMAL, encoding="utf-8")
                    before = path.read_bytes()
                    with self.assertRaises(configuration.WrongValue) as stopped:
                        configuration.append_entry(folder, folder / "lock", entry, values)
                    self.assertEqual(path.read_bytes(), before)
                self.assertEqual(stopped.exception.code, "wrong_value")
                self.assertEqual(stopped.exception.values, {"key": key, "value": values[key]})
                self.assertEqual(stopped.exception.exit_code, 2)

    def test_failed_read_restores_content(self) -> None:
        # a reader that fails after the append -> old bytes back
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            path.write_text(_MINIMAL, encoding="utf-8")
            before = path.read_bytes()
            with mock.patch.object(configuration.writes, "read_person_configuration",
                                   side_effect=configuration.ConfigurationUnreadable(path, 3)):
                with self.assertRaises(configuration.ConfigurationUnreadable):
                    configuration.append_entry(folder, folder / "lock", "project",
                                               {"id": "example-product",
                                                "name": "Example Product"})
            self.assertEqual(path.read_bytes(), before)

    def test_append_refuses_a_start_the_list_holds(self) -> None:
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n',
                            encoding="utf-8")
            before = path.read_bytes()
            for same in ({"zone": "Europe/Rome", "from": "1970-01-01T00:00:00Z"},
                         {"zone": "Asia/Tokyo", "from": "1970-01-01T01:00:00+01:00"}):
                with self.subTest(same=same), \
                        self.assertRaises(configuration.DatedFactConflict) as stopped:
                    configuration.append_entry(work, work / "lock", "time_zone", same)
                self.assertEqual((stopped.exception.code, stopped.exception.exit_code),
                                 ("dated_fact_conflict", 1))
                self.assertEqual(set(stopped.exception.values), {"first", "second"})
                self.assertEqual(path.read_bytes(), before)
            configuration.append_entry(work, work / "lock", "time_zone",
                                       {"zone": "Asia/Tokyo", "from": "2026-12-01T00:00:00Z"})
            self.assertEqual(len(configuration.read_person_configuration(work).time_zones), 2)

    def test_append_names_the_two_entries_of_one_start(self) -> None:
        """The texts of the conflict name the entry of the file first and the new entry
        second, as the describer of the list names each: the `from` of the file is a TOML
        value and the one of the new values a basic string, with another offset for a time
        zone — the same instant to the key (configuration.md › Format)."""
        with support.TemporaryFolder() as work:
            path = work / "configuration.toml"
            path.write_text('[[time_zone]]\nzone = "Europe/Rome"\nfrom = 1970-01-01T00:00:00Z\n'
                            '\n[[day_start]]\nhour = 04:00:00\nfrom = 2026-01-01\n',
                            encoding="utf-8")
            cases = (
                ("time_zone", {"zone": "Asia/Tokyo", "from": "1970-01-01T01:00:00+01:00"},
                 "time_zone Europe/Rome from 1970-01-01T00:00:00Z",
                 "time_zone Asia/Tokyo from 1970-01-01T00:00:00Z"),
                ("day_start", {"hour": "08:30", "from": "2026-01-01"},
                 "day_start 04:00 from 2026-01-01", "day_start 08:30 from 2026-01-01"),
            )
            for entry, new, first, second in cases:
                with self.subTest(entry=entry), \
                        self.assertRaises(configuration.DatedFactConflict) as stopped:
                    configuration.append_entry(work, work / "lock", entry, new)
                self.assertEqual(stopped.exception.values, {"first": first, "second": second})

    def test_conflict_keys_read_the_file_and_the_new_values_alike(self) -> None:
        """Each key function reads a row of the file, with the TOML types, and the values
        of a new entry, basic strings, as the same key (configuration.md › Format)."""
        start = datetime(1970, 1, 1, tzinfo=timezone.utc)
        for row in ({"zone": "Asia/Tokyo", "from": start},
                    {"zone": "Asia/Tokyo", "from": "1970-01-01T01:00:00+01:00"}):
            with self.subTest(row=row):
                self.assertEqual(writes._CONFLICT_KEYS["time_zone"](row), (start,))
        for row in ({"hour": time(4, 0), "from": date(2026, 1, 1)},
                    {"hour": "04:00", "from": "2026-01-01"}):
            with self.subTest(row=row):
                self.assertEqual(writes._CONFLICT_KEYS["day_start"](row), (date(2026, 1, 1),))

    def test_create_person_configuration(self) -> None:
        # zone "Europe/Rome" -> [[time_zone]] from 1970-01-01T00:00:00Z and [[day_start]]
        # 00:00 from 1970-01-01
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            entries = configuration.create_person_configuration(folder, "Europe/Rome")
            text = path.read_text(encoding="utf-8")
            person = configuration.read_person_configuration(folder)
        self.assertEqual(entries, [
            {"zone": "Europe/Rome", "from": "1970-01-01T00:00:00Z"},
            {"hour": "00:00", "from": "1970-01-01"},
        ])
        self.assertEqual(text, _CREATED)
        self.assertEqual(person.time_zones, [configuration.TimeZoneEntry(
            "Europe/Rome", datetime(1970, 1, 1, tzinfo=timezone.utc), 1)])
        self.assertEqual(person.day_starts,
                         [configuration.DayStartEntry(time(0, 0), date(1970, 1, 1), 5)])

    def test_create_without_zone_writes_no_time_zone(self) -> None:
        with support.TemporaryFolder() as folder:
            path = folder / "configuration.toml"
            entries = configuration.create_person_configuration(folder, None)
            text = path.read_text(encoding="utf-8")
            person = configuration.read_person_configuration(folder)
        self.assertEqual(entries, [{"hour": "00:00", "from": "1970-01-01"}])
        self.assertEqual(text, _CREATED_DAY_ONLY)
        self.assertEqual(person.time_zones, [])
        self.assertEqual(person.day_starts,
                         [configuration.DayStartEntry(time(0, 0), date(1970, 1, 1), 1)])

    def test_machine_configuration_written_whole(self) -> None:
        value = configuration.MachineConfiguration(
            machine="0123456789abcdef",
            installation="5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f5f",
            salt="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            store=r"D:\Work\Store",
            native_logs={"claude_code": [r"D:\Work\Logs\Claude Code"]})
        least = configuration.MachineConfiguration(machine="fedcba9876543210",
                                                   installation=None, salt=None, store=None,
                                                   native_logs={})
        with support.TemporaryFolder() as folder:
            configuration.write_machine_configuration(folder, value)
            self.assertEqual(configuration.read_machine_configuration(folder), value)
            configuration.write_machine_configuration(folder, least)
            self.assertEqual(configuration.read_machine_configuration(folder), least)

    def test_new_machine_identifier_when_installation_changes(self) -> None:
        salt = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        value = configuration.MachineConfiguration(
            machine="0123456789abcdef", installation=salted_hash("guid-one", salt),
            salt=salt, store=None, native_logs={})
        changed, wrote = configuration.refresh_machine(value, "guid-two",
                                                       lambda: "fedcba9876543210")
        self.assertTrue(wrote)
        self.assertEqual(changed.machine, "fedcba9876543210")
        self.assertNotEqual(changed.salt, salt)
        self.assertEqual(changed.installation, salted_hash("guid-two", changed.salt))
        kept, wrote = configuration.refresh_machine(value, "guid-one",
                                                    lambda: "fedcba9876543210")
        self.assertFalse(wrote)
        self.assertEqual(kept, value)
        created, wrote = configuration.refresh_machine(None, "guid-one",
                                                       lambda: "fedcba9876543210")
        self.assertTrue(wrote)
        self.assertEqual(created.machine, "fedcba9876543210")
        self.assertEqual(created.installation, salted_hash("guid-one", created.salt))

    def test_no_check_when_system_gives_no_identifier(self) -> None:
        # installation None -> machine kept
        value = configuration.MachineConfiguration(
            machine="0123456789abcdef",
            installation=salted_hash("guid-one", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"),
            salt="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            store=r"D:\Work\Store", native_logs={})
        kept, wrote = configuration.refresh_machine(value, None, lambda: "fedcba9876543210")
        self.assertFalse(wrote)
        self.assertEqual(kept, value)

    def test_currency_and_decimal_forms_equal_events(self) -> None:
        """The forms that `forms.py` copies from `events` give each text of the shared
        tables the verdict that the original gives it (tests/test_events.py)."""
        for text, accepted in support.CURRENCY_TEXTS:
            with self.subTest(currency=text):
                self.assertEqual(configuration.is_currency(text), accepted)
        for text, accepted in support.DECIMAL_TEXTS:
            with self.subTest(decimal=text):
                self.assertEqual(configuration.is_decimal(text), accepted)

    def test_a_whole_number_is_digits_alone(self) -> None:
        for text, accepted in (("0", True), ("200000", True), ("", False), ("1.0", False),
                               ("-1", False), ("+1", False), ("1_000", False), (" 1", False),
                               ("\u0661\u0662", False)):
            with self.subTest(text=text):
                self.assertEqual(configuration.is_whole_number(text), accepted)

    def test_category_constant_equals_events(self) -> None:
        # the copied constant equals events.FIXED_VALUES["tool_category"]; the test
        # imports both modules, the package does not
        self.assertEqual(forms.TOOL_CATEGORIES, events.FIXED_VALUES["tool_category"])

    def test_store_escaper_equals_the_writes_escaper(self) -> None:
        """The escaper of the store metadata writes the same TOML basic string as the one
        of the writes of the configurations, byte for byte: on the empty text, a double
        quote and a backslash of their own, every control character, DEL, non-ASCII
        letters, and one invented text that holds them together
        (`configuration.md` › Writes; architecture.md › Modules leaves the two escapes no
        shared home, so the test imports both modules — the package does not — and pins
        them together)."""
        controls = "".join(chr(number) for number in range(0x20))
        texts = [
            "",
            'a quote "',
            "a backslash \\",
            'both "\\ of them',
            controls,
            "\x7f",
            "àèìòù Å ç ñ",
            f"a\tb\nc\rd\be\f{controls}x\"y\\z\x7f à",
        ]
        for text in texts:
            with self.subTest(text=repr(text)):
                self.assertEqual(store_files._basic_string(text), writes.basic_string(text))

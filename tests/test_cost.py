"""Tests of the cost module: the provider table. Every row and every identifier is invented:
no price and no provider of a release stands in a test."""

import unittest
from collections.abc import Sequence
from datetime import date

from ai_effort_ledger import configuration, cost


def _person(
    providers: Sequence[configuration.ProviderRow] = (),
) -> configuration.PersonConfiguration:
    """A person configuration that holds the given rows and nothing else."""
    return configuration.PersonConfiguration(
        time_zones=[], day_starts=[], projects=[], work_items=[], identity_rules=[],
        category_rules=[], preferred_remotes=[], settle_time=14400, report={},
        providers=tuple(providers))


def _provider(model: str, provider: str, first: date, line: int = 0) -> configuration.ProviderRow:
    """A provider row; a shipped row has no line of a file."""
    return configuration.ProviderRow(model, provider, first, line)


class ProviderTableTests(unittest.TestCase):
    """The provider of a model comes from the two layers of the provider table (metrics.md ›
    Cost; configuration.md › Format)."""

    def test_the_provider_of_a_model_comes_from_its_exact_identifier(self) -> None:
        person = _person([_provider("model-a", "provider-a.example", date(2026, 12, 1), 5)])
        shipped = (_provider("model-a", "provider-b.example", date(2026, 1, 1)),)
        table = cost.ProviderTable(person, shipped)
        self.assertEqual(table.provider_of("model-a", date(2026, 6, 1)), "provider-b.example")
        self.assertEqual(table.provider_of("model-a", date(2026, 12, 1)), "provider-a.example")
        self.assertIsNone(table.provider_of("model-a", date(2025, 6, 1)))
        self.assertIsNone(table.provider_of("Model-A", date(2026, 6, 1)))
        self.assertIsNone(table.provider_of("model-b", date(2026, 6, 1)))

    def test_a_model_served_by_two_providers_in_two_periods(self) -> None:
        """Each row is valid to the day before the next one, whatever their order in the
        file."""
        table = cost.ProviderTable(_person([
            _provider("model-a", "provider-b.example", date(2026, 6, 1), 9),
            _provider("model-a", "provider-a.example", date(2026, 1, 1), 5)]))
        for day, provider in ((date(2026, 1, 1), "provider-a.example"),
                              (date(2026, 5, 31), "provider-a.example"),
                              (date(2026, 6, 1), "provider-b.example"),
                              (date(2027, 1, 1), "provider-b.example")):
            with self.subTest(day=day):
                self.assertEqual(table.provider_of("model-a", day), provider)

    def test_the_shipped_row_applies_again_outside_the_row_of_the_person(self) -> None:
        table = cost.ProviderTable(
            _person([_provider("model-a", "provider-a.example", date(2026, 6, 1), 5)]),
            (_provider("model-a", "provider-b.example", date(2026, 1, 1)),))
        self.assertEqual(table.provider_of("model-a", date(2026, 5, 31)), "provider-b.example")
        self.assertEqual(table.provider_of("model-a", date(2026, 6, 1)), "provider-a.example")

    def test_a_later_shipped_row_does_not_win_over_the_row_of_the_person(self) -> None:
        table = cost.ProviderTable(
            _person([_provider("model-a", "provider-a.example", date(2026, 1, 1), 5)]),
            (_provider("model-a", "provider-b.example", date(2026, 6, 1)),))
        self.assertEqual(table.provider_of("model-a", date(2026, 12, 1)), "provider-a.example")

    def test_each_model_identifier_in_use_with_no_provider_is_named_once(self) -> None:
        """A model is named when one day of its use has no provider, in the order of the
        identifiers as text (command-line.md › JSON documents)."""
        table = cost.ProviderTable(_person([
            _provider("model-a", "provider-a.example", date(2026, 6, 1), 5),
            _provider("model-d", "provider-a.example", date(2026, 6, 1), 9)]))
        used = {
            "model-d": [date(2026, 6, 2), date(2026, 5, 31)],
            "model-c": [date(2026, 6, 1)],
            "model-b": [date(2026, 6, 1), date(2026, 6, 2)],
            "model-a": [date(2026, 6, 1)],
        }
        self.assertEqual(table.models_without_provider(used), [
            {"code": "model_without_provider", "values": {"model": model}}
            for model in ("model-b", "model-c", "model-d")])

    def test_two_provider_rows_of_one_model_from_one_day_stop(self) -> None:
        with self.assertRaises(configuration.DatedFactConflict) as stopped:
            cost.ProviderTable(_person([
                _provider("model-a", "provider-a.example", date(2026, 6, 1), 5),
                _provider("model-a", "provider-b.example", date(2026, 6, 1), 9)]))
        self.assertEqual(stopped.exception.values, {
            "first": "model_provider model-a provider-a.example from 2026-06-01",
            "second": "model_provider model-a provider-b.example from 2026-06-01"})


if __name__ == "__main__":
    unittest.main()

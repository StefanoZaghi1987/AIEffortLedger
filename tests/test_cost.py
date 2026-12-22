"""Tests of the cost module: the provider table, the price table, the list-price cost of an
agent output, and the figures of cost. Every row and every identifier is invented:
no price and no provider of a release stands in a test."""

import unittest
from collections.abc import Sequence
from datetime import date, datetime, time, timezone
from decimal import Decimal
from typing import Any

from ai_effort_ledger import configuration, cost
from ai_effort_ledger.days import LocalDays
from ai_effort_ledger.events import Event, event_key


def _person(
    providers: Sequence[configuration.ProviderRow] = (),
    prices: Sequence[configuration.PriceRow] = (),
) -> configuration.PersonConfiguration:
    """A person configuration that holds the given rows and nothing else."""
    return configuration.PersonConfiguration(
        time_zones=[], day_starts=[], projects=[], work_items=[], identity_rules=[],
        category_rules=[], preferred_remotes=[], settle_time=14400, report={},
        providers=tuple(providers), prices=tuple(prices))


def _provider(model: str, provider: str, first: date, line: int = 0) -> configuration.ProviderRow:
    """A provider row; a shipped row has no line of a file."""
    return configuration.ProviderRow(model, provider, first, line)


def _price(
    first: date,
    tokens: dict[str, str],
    currency: str = "USD",
    above: int | None = None,
    requests: dict[str, str] | None = None,
    price_factors: dict[str, dict[str, str]] | None = None,
) -> configuration.PriceRow:
    """A price row of model-a of provider-a.example."""
    return configuration.PriceRow("provider-a.example", "model-a", currency, first, above,
                                  tokens, requests or {}, price_factors or {}, 0)


def _output(uid: str = "uid-1", model: str = "model-a",
            timestamp: str = "2026-12-02T10:00:00.000Z", **fields: Any) -> Event:
    """An agent output with the usage given."""
    return {"source": "claude-code-jsonl", "session_id": "session-1", "kind": "agent_output",
            "model": model, "event_uid": uid, "timestamp": timestamp, **fields}


def _days(zone: str = "Etc/UTC") -> LocalDays:
    """The local days of a person who starts the day at midnight in one time zone."""
    return LocalDays(
        [configuration.TimeZoneEntry(zone, datetime(1970, 1, 1, tzinfo=timezone.utc), 1)],
        [configuration.DayStartEntry(time(0, 0), date(1970, 1, 1), 5)])


_YEAR = date(2026, 1, 1)
_DECEMBER = date(2026, 12, 1)
_PROVIDERS = (_provider("model-a", "provider-a.example", _YEAR),)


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


class PriceTableTests(unittest.TestCase):
    """The row that prices an output comes from the layers and the threshold (metrics.md ›
    Cost; configuration.md › Format)."""

    def _row(self, table: cost.PriceTable, day: date, length: int = 0) -> cost.ValidRow | None:
        return table.row_of("provider-a.example", "model-a", day, length)

    def test_the_input_length_picks_the_row_with_the_highest_threshold(self) -> None:
        """The input length adds the input, cache-read, and cache-write tokens; an input
        length equal to a threshold is not above it."""
        output = _output(tokens={"input": 150000, "cache_read": 60000,
                                 "cache_write_5m": 15000, "cache_write_1h": 5000,
                                 "output": 900000})
        self.assertEqual(cost.input_length(output), 230000)
        table = cost.PriceTable(_person(prices=[
            _price(_YEAR, {"input": "1"}),
            _price(_YEAR, {"input": "3"}, above=200000),
            _price(_YEAR, {"input": "2"}, above=100000)]))
        for length, price in ((230000, "3"), (200000, "2"), (100000, "1"), (0, "1")):
            with self.subTest(length=length):
                self.assertEqual(self._row(table, _DECEMBER, length).tokens, {"input": price})

    def test_a_threshold_not_yet_valid_leaves_the_row_below_it(self) -> None:
        table = cost.PriceTable(_person(prices=[
            _price(_YEAR, {"input": "1"}), _price(_DECEMBER, {"input": "3"}, above=200000)]))
        self.assertEqual(self._row(table, date(2026, 11, 30), 230000).tokens, {"input": "1"})
        self.assertEqual(self._row(table, _DECEMBER, 230000).tokens, {"input": "3"})

    def test_a_row_with_a_threshold_prices_alone(self) -> None:
        table = cost.PriceTable(_person(prices=[
            _price(_YEAR, {"input": "1", "output": "5"}),
            _price(_YEAR, {"input": "3"}, above=200000)]))
        output = _output(tokens={"input": 230000, "output": 10})
        row = self._row(table, _DECEMBER, cost.input_length(output))
        self.assertEqual(cost.list_price_cost(output, row), cost.Priced(None, ("output",)))

    def test_the_row_of_the_person_wins_while_valid_in_the_currency_of_the_shipped_row(
            self) -> None:
        """Price by price and multiplier by multiplier; outside its days the shipped row
        applies again."""
        table = cost.PriceTable(
            _person(prices=[_price(_DECEMBER, {"output": "22"},
                                   price_factors={"speed": {"fast": "3"}})]),
            (_price(_YEAR, {"input": "4", "output": "20"}, requests={"web_search": "0.01"},
                    price_factors={"speed": {"fast": "2", "standard": "1"}}),))
        self.assertEqual(self._row(table, _DECEMBER), cost.ValidRow(
            "USD", {"input": "4", "output": "22"}, {"web_search": "0.01"},
            {"speed": {"fast": "3", "standard": "1"}}))
        self.assertEqual(self._row(table, date(2026, 11, 30)), cost.ValidRow(
            "USD", {"input": "4", "output": "20"}, {"web_search": "0.01"},
            {"speed": {"fast": "2", "standard": "1"}}))

    def test_a_row_of_the_person_in_another_currency_replaces_the_shipped_row(self) -> None:
        table = cost.PriceTable(
            _person(prices=[_price(_DECEMBER, {"output": "22"}, currency="EUR")]),
            (_price(_YEAR, {"input": "4", "output": "20"}, requests={"web_search": "0.01"}),))
        self.assertEqual(self._row(table, _DECEMBER),
                         cost.ValidRow("EUR", {"output": "22"}, {}, {}))

    def test_two_price_rows_of_one_key_from_one_day_stop(self) -> None:
        rows = [_price(_YEAR, {"input": "4"}), _price(_YEAR, {"input": "5"}, currency="EUR")]
        with self.assertRaises(configuration.DatedFactConflict) as stopped:
            cost.PriceTable(_person(prices=rows))
        self.assertEqual(stopped.exception.values, {
            "first": "price provider-a.example model-a USD from 2026-01-01",
            "second": "price provider-a.example model-a EUR from 2026-01-01"})


class ListPriceCostTests(unittest.TestCase):
    """The list-price cost of an agent output, computed by hand (metrics.md › Cost)."""

    _ROW = cost.ValidRow("USD", {"input": "4", "output": "20"}, {"web_search": "0.01"},
                         {"speed": {"fast": "2", "standard": "1"},
                          "service_tier": {"standard": "1"}})

    def test_the_list_price_cost_of_an_output(self) -> None:
        """1,000,000 input tokens at 4 and 500,000 output tokens at 20 give 14; the
        multipliers 2 and 1 give 28; three web searches at 0.01 add 0.03, not
        multiplied."""
        output = _output(tokens={"input": 1000000, "output": 500000},
                         requests={"web_search": 3},
                         price_factors={"speed": "fast", "service_tier": "standard"})
        self.assertEqual(cost.list_price_cost(output, self._ROW),
                         cost.Priced(Decimal("28.03"), ()))

    def test_the_cost_is_exact_beyond_the_default_precision(self) -> None:
        """The product 123456789 x 1.0000000000000000000000000001 has more digits than the
        default context of Python keeps."""
        row = cost.ValidRow("USD", {"input": "1.0000000000000000000000000001"}, {}, {})
        self.assertEqual(
            cost.list_price_cost(_output(tokens={"input": 123456789}), row).cost,
            Decimal("123.4567890000000000000000000123456789"))

    def test_a_price_factor_of_empty_text_counts_as_absent(self) -> None:
        output = _output(tokens={"input": 1000000}, price_factors={"speed": "", "region": ""})
        self.assertEqual(cost.list_price_cost(output, self._ROW), cost.Priced(Decimal(4), ()))

    def test_a_value_of_a_price_factor_without_a_multiplier_has_no_price(self) -> None:
        """The multipliers of the other factors do not rescue it (ADR 0028); a factor that
        the row does not hold is unpriced too."""
        output = _output(tokens={"input": 1000000},
                         price_factors={"speed": "turbo", "service_tier": "standard"})
        self.assertEqual(cost.list_price_cost(output, self._ROW),
                         cost.Priced(None, ("speed=turbo",)))
        output = _output(tokens={"input": 1000000}, price_factors={"region": "north"})
        self.assertEqual(cost.list_price_cost(output, self._ROW),
                         cost.Priced(None, ("region=north",)))

    def test_a_token_category_with_a_count_of_zero_needs_no_price(self) -> None:
        output = _output(tokens={"input": 100, "cache_read": 0})
        self.assertEqual(cost.list_price_cost(output, self._ROW),
                         cost.Priced(Decimal("0.0004"), ()))

    def test_a_category_with_a_count_above_zero_and_no_price_is_unknown(self) -> None:
        output = _output(tokens={"input": 100, "cache_read": 10}, requests={"web_fetch": 1})
        self.assertEqual(cost.list_price_cost(output, self._ROW),
                         cost.Priced(None, ("cache_read", "web_fetch")))


class ListPriceCostsTests(unittest.TestCase):
    """The costs of the outputs of a report, with their two warnings (metrics.md › Cost;
    command-line.md › JSON documents)."""

    def _costs(self, outputs: Sequence[Event], prices: Sequence[configuration.PriceRow],
               zone: str = "Etc/UTC") -> cost.OutputCosts:
        """The costs over shipped rows alone."""
        return cost.list_price_costs(outputs, cost.PriceTable(_person(), prices),
                                     cost.ProviderTable(_person(), _PROVIDERS), _days(zone))

    def test_each_output_takes_the_prices_of_its_local_day(self) -> None:
        """23:30 UTC of 30 November is 1 December in Rome."""
        output = _output(timestamp="2026-11-30T23:30:00.000Z", tokens={"input": 1000000})
        prices = (_price(_YEAR, {"input": "4"}), _price(_DECEMBER, {"input": "5"}))
        for zone, expected in (("Etc/UTC", "4"), ("Europe/Rome", "5")):
            with self.subTest(zone=zone):
                self.assertEqual(
                    self._costs([output], prices, zone),
                    cost.OutputCosts({event_key(output): cost.OutputCost(
                        "model-a", "USD", Decimal(expected))}, []))

    def test_the_input_length_of_the_output_reaches_the_table(self) -> None:
        outputs = [_output("uid-1", tokens={"input": 200000}),
                   _output("uid-2", tokens={"input": 100000, "cache_read": 100001})]
        found = self._costs(outputs, (
            _price(_YEAR, {"input": "1", "cache_read": "1"}),
            _price(_YEAR, {"input": "10", "cache_read": "0"}, above=200000)))
        self.assertEqual([one.cost for one in found.costs.values()],
                         [Decimal("0.2"), Decimal(1)])

    def test_each_model_with_something_unpriced_is_named_once_with_what_has_no_price(
            self) -> None:
        outputs = [_output("uid-1", tokens={"input": 10, "output": 4}),
                   _output("uid-2", tokens={"cache_write_1h": 5}),
                   _output("uid-3", tokens={"cache_read": 7, "output": 1}),
                   _output("uid-4", tokens={"input": 1000000})]
        found = self._costs(outputs, (_price(_YEAR, {"input": "4"}),))
        self.assertEqual(found.warnings, [{"code": "model_without_price", "values": {
            "model": "model-a", "unpriced": ["cache_read", "cache_write_1h", "output"]}}])
        self.assertEqual([(one.currency, one.cost) for one in found.costs.values()],
                         [("USD", None), ("USD", None), ("USD", None), ("USD", Decimal(4))])

    def test_an_output_before_the_first_shipped_day_has_no_price(self) -> None:
        output = _output(timestamp="2026-11-30T10:00:00.000Z",
                         tokens={"input": 10, "output": 4, "cache_read": 0},
                         price_factors={"speed": "fast", "region": ""})
        found = self._costs([output], (_price(_DECEMBER, {"input": "4", "output": "20"}),))
        self.assertEqual(found, cost.OutputCosts(
            {event_key(output): cost.OutputCost("model-a", None, None)},
            [{"code": "model_without_price", "values": {
                "model": "model-a", "unpriced": ["input", "output", "speed=fast"]}}]))

    def test_an_output_without_a_provider_has_an_unknown_cost_and_both_warnings(self) -> None:
        """An output with no usage adds no name, and its model is still named."""
        outputs = [_output("uid-1", model="model-b", tokens={"input": 3}),
                   _output("uid-2", model="model-c")]
        found = self._costs(outputs, (_price(_YEAR, {"input": "4"}),))
        self.assertEqual(list(found.costs.values()), [
            cost.OutputCost("model-b", None, None), cost.OutputCost("model-c", None, None)])
        self.assertEqual(found.warnings, [
            {"code": "model_without_price",
             "values": {"model": "model-b", "unpriced": ["input"]}},
            {"code": "model_without_price", "values": {"model": "model-c", "unpriced": []}},
            {"code": "model_without_provider", "values": {"model": "model-b"}},
            {"code": "model_without_provider", "values": {"model": "model-c"}}])


class CostFigureTests(unittest.TestCase):
    """The figures by model and currency, and the totals by currency (metrics.md › Cost;
    command-line.md › Reports, › JSON documents)."""

    @staticmethod
    def _figures(
        **outputs_of: Sequence[tuple[str, str | None, str | None]],
    ) -> dict[str, list[cost.CostFigure]]:
        """The figures of each named bucket, from the model, the currency, and the cost of
        its outputs, and those of the person, which holds every output."""
        costs, keys = {}, {}
        for bucket, outputs in outputs_of.items():
            keys[bucket] = []
            for number, (model, currency, amount) in enumerate(outputs):
                key = event_key(_output(f"{bucket}-{number}"))
                costs[key] = cost.OutputCost(
                    model, currency, None if amount is None else Decimal(amount))
                keys[bucket].append(key)
        return cost.list_price_figures(costs, {**keys, "person": list(costs)})

    def test_a_figure_sums_its_known_costs_and_is_unknown_when_they_total_zero(self) -> None:
        for costs, expected in (([Decimal("4"), None], Decimal("4")), ([None], None),
                                ([Decimal("0")], Decimal("0")), ([Decimal("0"), None], None),
                                ([None, Decimal("4")], Decimal("4")), ([], Decimal("0"))):
            with self.subTest(costs=costs):
                self.assertEqual(cost.sum_of_costs(costs), expected)

    def test_a_sum_is_exact_beyond_the_default_precision(self) -> None:
        self.assertEqual(
            cost.sum_of_costs([Decimal("1e20"), Decimal("1e-20")]),
            Decimal("100000000000000000000.00000000000000000001"))

    def test_costs_in_different_currencies_never_combine(self) -> None:
        figures = self._figures(one=[
            ("model-a", "USD", "4"), ("model-b", "EUR", "3"), ("model-a", "USD", "0.5"),
            ("model-b", "USD", "1")])["one"]
        self.assertEqual(figures, [
            cost.CostFigure("model-a", "USD", Decimal("4.5")),
            cost.CostFigure("model-b", "EUR", Decimal("3")),
            cost.CostFigure("model-b", "USD", Decimal("1"))])
        self.assertEqual(cost.totals_by_currency(figures),
                         {"EUR": Decimal("3"), "USD": Decimal("5.5")})

    def test_the_figures_of_the_buckets_add_up_to_the_person(self) -> None:
        """An unknown part takes no part in a sum: the person holds the known one."""
        figures = self._figures(first=[("model-a", "USD", None)],
                                second=[("model-a", "USD", "4")],
                                third=[("model-a", "USD", "0.25"), ("model-a", "USD", None)])
        self.assertEqual(figures["first"], [cost.CostFigure("model-a", "USD", None)])
        self.assertEqual(figures["person"], [
            cost.CostFigure("model-a", "USD", Decimal("4.25"))])
        parts = [one for bucket in ("first", "second", "third") for one in figures[bucket]]
        self.assertEqual(cost.sum_of_costs(one.cost for one in parts),
                         figures["person"][0].cost)

    def test_the_rows_come_in_code_point_order_and_the_row_without_a_currency_last(
            self) -> None:
        figures = self._figures(one=[
            ("model-a", None, None), ("model-a", "USD", "1"), ("model-B", "USD", "1"),
            ("model-a", "EUR", "1"), ("model-B", None, None)])["one"]
        self.assertEqual([(one.model, one.currency) for one in figures], [
            ("model-B", "USD"), ("model-B", None),
            ("model-a", "EUR"), ("model-a", "USD"), ("model-a", None)])

    def test_an_output_without_a_row_is_a_row_with_no_currency_and_an_unknown_cost(
            self) -> None:
        figures = self._figures(one=[("model-a", None, None), ("model-b", "USD", None)],
                                empty=[])
        self.assertEqual(figures["one"], [cost.CostFigure("model-a", None, None),
                                          cost.CostFigure("model-b", "USD", None)])
        self.assertEqual(cost.totals_by_currency(figures["one"]), {"USD": None})
        self.assertEqual(figures["empty"], [])


if __name__ == "__main__":
    unittest.main()

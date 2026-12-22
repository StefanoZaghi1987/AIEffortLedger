"""The layered price table and the list-price cost of the agent outputs (metrics.md › Cost;
configuration.md › Format; ADR 0028)."""

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import MAX_EMAX, MAX_PREC, MIN_EMIN, Context, Decimal, Inexact, localcontext
from typing import NamedTuple

from ..configuration import PersonConfiguration, PriceRow
from ..configuration.person import _describe_price, _price_key
from ..days import LocalDays
from ..events import Event, EventKey, event_key, parse_instant
from .tables import ProviderTable, dated_lists, stop_conflict, valid_row

EXACT = Context(prec=MAX_PREC, Emax=MAX_EMAX, Emin=MIN_EMIN, traps=[Inexact])
"""The arithmetic of every cost: sums and products of finite decimals, which no precision
rounds; an operation that would round raises (metrics.md › Cost)."""

_PER_TOKEN = Decimal("0.000001")
"""A price of tokens is per million tokens: the scale is a product, never a division."""


class ValidRow(NamedTuple):
    """The prices that apply to an agent output, after the layers and the threshold, as the
    decimal texts of the rows: per million tokens of each token category, per request of
    each request type, and the price multiplier of each value of each price factor."""

    currency: str
    tokens: Mapping[str, str]
    requests: Mapping[str, str]
    price_factors: Mapping[str, Mapping[str, str]]


class Priced(NamedTuple):
    """The list-price cost of an agent output, or None when something of it has no price;
    `unpriced` names each token category, request type, and value of a price factor without
    a price, in the order of the texts, and is empty when the cost is known."""

    cost: Decimal | None
    unpriced: tuple[str, ...]


class OutputCost(NamedTuple):
    """The list-price cost of an agent output with its model; the currency is None when no
    row applies to the output, and the cost is None when it is unknown."""

    model: str
    currency: str | None
    cost: Decimal | None


class OutputCosts(NamedTuple):
    """The list-price cost of each agent output by its event key, with the warnings
    `model_without_price` and `model_without_provider`."""

    costs: dict[EventKey, OutputCost]
    warnings: list[dict]


_NO_PRICES = ValidRow("", {}, {}, {})
"""A row without prices: what an output that no row applies to leaves unpriced."""


class PriceTable:
    """The price table in its two layers, the shipped rows and the rows of the person
    (configuration.md › Format).

    The rows with the same provider, model, and threshold of input length form one dated
    list in each layer. Two rows of the person of one list from one day stop the
    construction with `DatedFactConflict`.
    """

    def __init__(self, person: PersonConfiguration, shipped: Sequence[PriceRow] = ()) -> None:
        stop_conflict(person.prices, _price_key, _describe_price)
        self._person = dated_lists(person.prices, _list_of)
        self._shipped = dated_lists(shipped, _list_of)
        self._thresholds: dict[tuple[str, str], list[int]] = {}
        for provider, model, threshold in {*self._person, *self._shipped}:
            held = self._thresholds.setdefault((provider, model), [])
            if threshold is not None:
                held.append(threshold)
        for held in self._thresholds.values():
            held.sort(reverse=True)

    def row_of(
        self, provider: str, model: str, day: date, input_length: int,
    ) -> ValidRow | None:
        """The row valid on the local day for an output of the input length: of the valid
        rows whose threshold the input length is above, the one with the highest threshold,
        else the row without a threshold, which never adds a price to the first (metrics.md
        › Cost); None when no row applies."""
        thresholds = self._thresholds.get((provider, model), ())
        for threshold in (*(one for one in thresholds if input_length > one), None):
            row = self._layered((provider, model, threshold), day)
            if row is not None:
                return row
        return None

    def _layered(self, key: tuple[str, str, int | None], day: date) -> ValidRow | None:
        """The row of one dated list on the day, after the layers: a valid row of the person
        in the currency of the valid shipped row wins price by price and multiplier by
        multiplier, and one in another currency replaces the whole shipped row."""
        person = valid_row(self._person.get(key, ()), day)
        shipped = valid_row(self._shipped.get(key, ()), day)
        row = person or shipped
        if row is None:
            return None
        if person is None or shipped is None or person.currency != shipped.currency:
            return ValidRow(row.currency, row.tokens, row.requests, row.price_factors)
        factors = {
            factor: {**shipped.price_factors.get(factor, {}),
                     **person.price_factors.get(factor, {})}
            for factor in {**shipped.price_factors, **person.price_factors}}
        return ValidRow(person.currency, {**shipped.tokens, **person.tokens},
                        {**shipped.requests, **person.requests}, factors)


def input_length(output: Event) -> int:
    """The input length of an agent output: its input, cache-write, and cache-read tokens
    (GLOSSARY › Input length)."""
    return sum(count for category, count in output.get("tokens", {}).items()
               if category in ("input", "cache_read") or category.startswith("cache_write"))


def list_price_cost(output: Event, row: ValidRow) -> Priced:
    """The list-price cost of an agent output with the prices of the row: the tokens times
    their prices, times the multipliers of the values of all its price factors, plus the
    requests times theirs (metrics.md › Cost).

    A count of 0 needs no price, and a price factor of empty text counts as absent.
    Anything else without a price makes the cost unknown and is named, a value of a price
    factor as `<factor>=<value>`.
    """
    unpriced: set[str] = set()
    with localcontext(EXACT):
        cost = _sum_of(output.get("tokens", {}), row.tokens, unpriced) * _PER_TOKEN
        for factor, value in output.get("price_factors", {}).items():
            if not value:
                continue
            multiplier = row.price_factors.get(factor, {}).get(value)
            if multiplier is None:
                unpriced.add(f"{factor}={value}")
            else:
                cost *= Decimal(multiplier)
        cost += _sum_of(output.get("requests", {}), row.requests, unpriced)
    return Priced(None if unpriced else cost, tuple(sorted(unpriced)))


def list_price_costs(
    agent_outputs: Sequence[Event],
    prices: PriceTable,
    providers: ProviderTable,
    local: LocalDays,
) -> OutputCosts:
    """The list-price cost of each agent output, with the provider and the prices valid on
    its local day (metrics.md › Cost).

    The warnings hold one `model_without_price` for each model with an output whose cost is
    unknown, with every name of its outputs that has no price, then one
    `model_without_provider` for each model identifier without a provider on a day of its
    use; a model without a provider has no valid price, so it gives both.
    """
    costs: dict[EventKey, OutputCost] = {}
    used: dict[str, set[date]] = {}
    unpriced: dict[str, set[str]] = {}
    for output in agent_outputs:
        model = output["model"]
        day = local.local_day(parse_instant(output["timestamp"]))
        used.setdefault(model, set()).add(day)
        provider = providers.provider_of(model, day)
        row = None
        if provider is not None:
            row = prices.row_of(provider, model, day, input_length(output))
        priced = list_price_cost(output, row or _NO_PRICES)
        cost = priced.cost if row else None
        if cost is None:
            unpriced.setdefault(model, set()).update(priced.unpriced)
        costs[event_key(output)] = OutputCost(model, row.currency if row else None, cost)
    warnings = [
        {"code": "model_without_price",
         "values": {"model": model, "unpriced": sorted(unpriced[model])}}
        for model in sorted(unpriced)]
    return OutputCosts(costs, warnings + providers.models_without_provider(used))


def _list_of(row: PriceRow) -> tuple[str, str, int | None]:
    """The key of the dated list that holds the row (configuration.md › Format)."""
    return row.provider, row.model, row.input_length_above


def _sum_of(
    counts: Mapping[str, int], prices: Mapping[str, str], unpriced: set[str],
) -> Decimal:
    """The sum of the counts times their prices, in the exact arithmetic of the caller; the
    name of a count above 0 without a price joins `unpriced`."""
    total = Decimal(0)
    for name, count in counts.items():
        if not count:
            continue
        price = prices.get(name)
        if price is None:
            unpriced.add(name)
        else:
            total += count * Decimal(price)
    return total

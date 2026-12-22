"""The figures of cost: the sum of the costs of a set of agent outputs, by model and
currency, and the totals by currency (metrics.md › Cost; command-line.md › Reports)."""

from collections.abc import Iterable, Mapping
from decimal import Decimal, localcontext
from typing import NamedTuple, TypeVar

from ..events import EventKey
from .list_price import EXACT, OutputCost

_Key = TypeVar("_Key")


class CostFigure(NamedTuple):
    """The cost of one model in one currency; the currency is None for the outputs that no
    row of the price table applies to, and the cost is None when it is unknown."""

    model: str
    currency: str | None
    cost: Decimal | None


def sum_of_costs(costs: Iterable[Decimal | None]) -> Decimal | None:
    """The figure that holds the costs: the exact sum of the known ones, or None, unknown,
    when that sum is 0 and one of the costs is unknown (metrics.md › Cost)."""
    total = Decimal(0)
    unknown = False
    with localcontext(EXACT):
        for cost in costs:
            if cost is None:
                unknown = True
            else:
                total += cost
    return None if unknown and not total else total


def list_price_figures(
    costs: Mapping[EventKey, OutputCost],
    outputs_of: Mapping[_Key, Iterable[EventKey]],
) -> dict[_Key, list[CostFigure]]:
    """The figures of list-price cost of each key, such as a bucket, from the event keys of
    its agent outputs: one for each model and currency that the outputs name, in the order
    of the model and then of the currency as text, one without a currency last
    (command-line.md › Reports)."""
    return {key: _figures(costs[output] for output in outputs)
            for key, outputs in outputs_of.items()}


def totals_by_currency(figures: Iterable[CostFigure]) -> dict[str, Decimal | None]:
    """The sum of the figures of each currency, in the order of the currencies as text;
    costs in different currencies never combine, and a figure without a currency is in no
    total (metrics.md › Cost; command-line.md › JSON documents)."""
    held: dict[str, list[Decimal | None]] = {}
    for figure in figures:
        if figure.currency is not None:
            held.setdefault(figure.currency, []).append(figure.cost)
    return {currency: sum_of_costs(held[currency]) for currency in sorted(held)}


def _figures(costs: Iterable[OutputCost]) -> list[CostFigure]:
    """One figure for each model and currency of the costs, in the order of the rows."""
    held: dict[tuple[str, str | None], list[Decimal | None]] = {}
    for one in costs:
        held.setdefault((one.model, one.currency), []).append(one.cost)
    order = sorted(held, key=lambda key: (key[0], key[1] is None, key[1] or ""))
    return [CostFigure(model, currency, sum_of_costs(held[model, currency]))
            for model, currency in order]

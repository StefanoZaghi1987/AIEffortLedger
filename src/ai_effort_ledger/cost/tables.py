"""The dated tables of the cost and the provider table: which row of the person or shipped
row is valid on a local day (configuration.md › Format; metrics.md › Cost)."""

from bisect import bisect_right
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from datetime import date
from operator import attrgetter
from typing import TypeVar

from ..configuration import (
    DatedFactConflict,
    PersonConfiguration,
    PriceRow,
    ProviderRow,
    dated_fact_conflict,
)
from ..configuration.person import _describe_provider, _provider_key

_Row = TypeVar("_Row", PriceRow, ProviderRow)
_Key = TypeVar("_Key", bound=Hashable)

_FIRST = attrgetter("first")


def dated_lists(
    rows: Iterable[_Row], key_of: Callable[[_Row], _Key],
) -> dict[_Key, list[_Row]]:
    """The rows of one layer as dated lists: the rows of each key in the order of their
    first days."""
    lists: dict[_Key, list[_Row]] = {}
    for row in sorted(rows, key=_FIRST):
        lists.setdefault(key_of(row), []).append(row)
    return lists


def valid_row(rows: Sequence[_Row], day: date) -> _Row | None:
    """The row of one dated list that is valid on the day: each is valid from its first day
    to the day before the first day of the next one, and never before its own."""
    position = bisect_right(rows, day, key=_FIRST)
    return rows[position - 1] if position else None


def stop_conflict(
    rows: Sequence[_Row],
    key_of: Callable[[_Row], Hashable],
    describe: Callable[[_Row], str],
) -> None:
    """Stop with DatedFactConflict at the first two rows of the person that share their key
    and their first day (configuration.md › Format)."""
    pair = dated_fact_conflict(rows, key_of, describe)
    if pair is not None:
        raise DatedFactConflict(*pair)


class ProviderTable:
    """The provider of each model identifier on each local day: a row of the person wins over
    a shipped row while it is valid (configuration.md › Format).

    Two rows of the person of one model from one day stop the construction with
    `DatedFactConflict`.
    """

    def __init__(
        self, person: PersonConfiguration, shipped: Sequence[ProviderRow] = (),
    ) -> None:
        stop_conflict(person.providers, _provider_key, _describe_provider)
        model_of = attrgetter("model")
        self._layers = (dated_lists(person.providers, model_of), dated_lists(shipped, model_of))

    def provider_of(self, model: str, day: date) -> str | None:
        """The provider of the model on the local day, or None when no row gives one; the
        identifier is compared in its exact form (metrics.md › Cost)."""
        for layer in self._layers:
            row = valid_row(layer.get(model, ()), day)
            if row is not None:
                return row.provider
        return None

    def models_without_provider(self, used: Mapping[str, Iterable[date]]) -> list[dict]:
        """One warning value `model_without_provider` for each model identifier that has no
        provider on a day of its use, in the order of the identifiers as text
        (command-line.md › JSON documents)."""
        return [
            {"code": "model_without_provider", "values": {"model": model}}
            for model in sorted(used)
            if any(self.provider_of(model, day) is None for day in used[model])
        ]

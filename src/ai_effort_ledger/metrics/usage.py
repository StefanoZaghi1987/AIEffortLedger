"""The measured token usage: the tokens of the agent outputs by model and by token
category, and the sum of such tables (metrics.md › Quantities, event-schema.md › Fields)."""

from collections.abc import Iterable, Mapping, Sequence

from ..events import Event


def token_usage(agent_outputs: Sequence[Event]) -> dict[str, dict[str, int]]:
    """The token usage of the agent outputs: model, then token category, then the sum of
    the counts of its outputs. The `token_parts` of an output are parts of a category,
    already inside its count, so they add nothing (event-schema.md › Fields)."""
    usage: dict[str, dict[str, int]] = {}
    for output in agent_outputs:
        for category, count in output.get("tokens", {}).items():
            held = usage.setdefault(output["model"], {})
            held[category] = held.get(category, 0) + count
    return usage


def summed_token_usage(
    tables: Iterable[Mapping[str, Mapping[str, int]]],
) -> dict[str, dict[str, int]]:
    """The sum of tables of token usage: each category of each model adds its counts, so
    the tables of the parts of a report add up to the table of the whole (metrics.md ›
    Quantities)."""
    usage: dict[str, dict[str, int]] = {}
    for table in tables:
        for model, categories in table.items():
            held = usage.setdefault(model, {})
            for category, count in categories.items():
                held[category] = held.get(category, 0) + count
    return usage

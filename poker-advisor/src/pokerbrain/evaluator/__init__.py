"""Hand evaluation.

Two evaluators, one rank space:

* :func:`evaluate_naive` reads the hand-ranking rules straight off the page.
* :func:`evaluate` is the lookup-table version and is what everything else uses.

Both return a *canonical rank* in ``1..7462`` where higher is stronger, so ranks
from either can be compared directly, and ``rank + phevaluator_rank == 7463``.
"""

from __future__ import annotations

from collections.abc import Iterable

from pokerbrain.evaluator.canonical import (
    NUM_HAND_CLASSES,
    RANK_OF_VALUE,
    VALUE_OF_RANK,
    category_of,
)
from pokerbrain.evaluator.categories import HandCategory, HandValue, describe_value
from pokerbrain.evaluator.fast import evaluate, evaluate_mask, warm_up
from pokerbrain.evaluator.naive import best_five_naive, value_naive

__all__ = [
    "NUM_HAND_CLASSES",
    "RANK_OF_VALUE",
    "VALUE_OF_RANK",
    "HandCategory",
    "HandValue",
    "best_five",
    "category_of",
    "describe",
    "evaluate",
    "evaluate_mask",
    "evaluate_naive",
    "value_naive",
    "warm_up",
]


def evaluate_naive(cards: Iterable[int]) -> int:
    """Canonical rank from the naive evaluator. Higher is better."""
    return RANK_OF_VALUE[value_naive(cards)]


def best_five(cards: Iterable[int]) -> list[int]:
    """The five cards making the best hand, sorted by card index."""
    return best_five_naive(cards)


def describe(rank: int) -> str:
    """A human-readable description of a canonical rank."""
    value = VALUE_OF_RANK[rank] if 1 <= rank <= NUM_HAND_CLASSES else None
    if value is None:
        raise ValueError(f"rank out of range: {rank}")
    return describe_value(value)

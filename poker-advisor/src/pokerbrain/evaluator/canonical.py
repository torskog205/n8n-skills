"""The canonical rank space.

There are exactly 7462 distinguishable five-card poker hands. We enumerate one
representative of each, evaluate it with the naive evaluator, sort the resulting
hand values, and number them ``1`` (worst: 7-5-4-3-2 high) to ``7462`` (best: a
royal flush). Every evaluator in this package returns a number in that space, so
ranks are directly comparable and directly convertible to and from the external
reference implementations.
"""

from __future__ import annotations

from collections.abc import Iterator

from pokerbrain.evaluator.categories import HandCategory, HandValue
from pokerbrain.evaluator.naive import value_5_naive

__all__ = [
    "NUM_HAND_CLASSES",
    "RANK_OF_VALUE",
    "VALUE_OF_RANK",
    "category_of",
    "iter_class_representatives",
    "iter_rank_count_vectors",
]

NUM_RANKS = 13
MAX_PER_RANK = 4


def iter_rank_count_vectors(total: int, max_count: int = MAX_PER_RANK) -> Iterator[tuple[int, ...]]:
    """Every way to pick ``total`` cards as per-rank counts, lowest rank first."""
    counts = [0] * NUM_RANKS

    def walk(index: int, left: int) -> Iterator[tuple[int, ...]]:
        if index == NUM_RANKS - 1:
            if left <= max_count:
                counts[index] = left
                yield tuple(counts)
                counts[index] = 0
            return
        for count in range(min(max_count, left) + 1):
            counts[index] = count
            yield from walk(index + 1, left - count)
        counts[index] = 0

    yield from walk(0, total)


def cards_for_counts(counts: tuple[int, ...]) -> list[int]:
    """Concrete cards with these rank counts, arranged so no flush is possible.

    Suits are handed out least-loaded-first, which keeps any single suit down to
    two cards for a five-card hand and three for a seven-card hand.
    """
    load = [0, 0, 0, 0]
    cards: list[int] = []
    for rank, count in enumerate(counts):
        if not count:
            continue
        chosen = sorted(range(4), key=lambda suit: (load[suit], suit))[:count]
        for suit in chosen:
            load[suit] += 1
            cards.append(rank * 4 + suit)
    if max(load) >= 5:  # pragma: no cover - defensive
        raise AssertionError("suit assignment produced a flush")
    return cards


def iter_class_representatives() -> Iterator[list[int]]:
    """One five-card hand per distinguishable hand class (7462 of them)."""
    # Flushes and straight flushes: any five ranks, all in the same suit.
    for counts in iter_rank_count_vectors(5, max_count=1):
        yield [rank * 4 + 0 for rank, count in enumerate(counts) if count]
    # Everything else: any five ranks with repeats, suited so as not to make a flush.
    for counts in iter_rank_count_vectors(5):
        yield cards_for_counts(counts)


def _build() -> tuple[list[HandValue], dict[HandValue, int]]:
    values = sorted({value_5_naive(cards) for cards in iter_class_representatives()})
    return values, {value: rank for rank, value in enumerate(values, start=1)}


_VALUES, RANK_OF_VALUE = _build()

#: ``VALUE_OF_RANK[rank]`` is the hand value for a rank; index 0 is unused.
VALUE_OF_RANK: list[HandValue | None] = [None, *_VALUES]

NUM_HAND_CLASSES = len(_VALUES)

_CATEGORY_OF_RANK: list[HandCategory | None] = [None] + [
    HandCategory(value[0]) for value in _VALUES
]


def category_of(rank: int) -> HandCategory:
    """The hand category of a canonical rank."""
    if not 1 <= rank <= NUM_HAND_CLASSES:
        raise ValueError(f"rank out of range: {rank}")
    category = _CATEGORY_OF_RANK[rank]
    assert category is not None
    return category

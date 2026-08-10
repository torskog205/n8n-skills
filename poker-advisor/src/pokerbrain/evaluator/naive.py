"""The naive evaluator.

Written first and written to be obviously correct rather than fast: it reads the
hand-ranking rules more or less straight off the page. Everything else in the
evaluator package is checked against it.

Cost is a few microseconds for five cards and roughly twenty times that for
seven, since it tries all 21 five-card subsets.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from itertools import combinations

from pokerbrain.evaluator.categories import HandCategory, HandValue, make_value

__all__ = ["best_five_naive", "value_5_naive", "value_naive"]

_WHEEL = [12, 3, 2, 1, 0]  # A-5-4-3-2, with the ace playing low
_WHEEL_HIGH = 3  # ...so the straight is "five high"


def _check_cards(cards: Sequence[int]) -> None:
    if not 5 <= len(cards) <= 7:
        raise ValueError(f"expected 5 to 7 cards, got {len(cards)}")
    for card in cards:
        if not 0 <= card < 52:
            raise ValueError(f"card index out of range: {card}")
    if len(set(cards)) != len(cards):
        raise ValueError("duplicate cards in hand")


def value_5_naive(cards: Sequence[int]) -> HandValue:
    """The hand value of exactly five cards."""
    if len(cards) != 5:
        raise ValueError(f"expected exactly 5 cards, got {len(cards)}")

    ranks = sorted((card >> 2 for card in cards), reverse=True)
    suits = {card & 3 for card in cards}
    is_flush = len(suits) == 1

    counts = Counter(ranks)
    # groups: most frequent first, then highest rank first
    groups = sorted(counts.items(), key=lambda item: (item[1], item[0]), reverse=True)
    distinct = sorted(counts, reverse=True)

    straight_high = None
    if len(distinct) == 5:
        if distinct[0] - distinct[4] == 4:
            straight_high = distinct[0]
        elif distinct == _WHEEL:
            straight_high = _WHEEL_HIGH

    if is_flush and straight_high is not None:
        return make_value(HandCategory.STRAIGHT_FLUSH, (straight_high,))
    if groups[0][1] == 4:
        return make_value(HandCategory.FOUR_OF_A_KIND, (groups[0][0], groups[1][0]))
    if groups[0][1] == 3 and groups[1][1] == 2:
        return make_value(HandCategory.FULL_HOUSE, (groups[0][0], groups[1][0]))
    if is_flush:
        return make_value(HandCategory.FLUSH, tuple(ranks))
    if straight_high is not None:
        return make_value(HandCategory.STRAIGHT, (straight_high,))
    if groups[0][1] == 3:
        kickers = tuple(sorted((g[0] for g in groups[1:]), reverse=True))
        return make_value(HandCategory.THREE_OF_A_KIND, (groups[0][0], *kickers))
    if groups[0][1] == 2 and groups[1][1] == 2:
        return make_value(HandCategory.TWO_PAIR, (groups[0][0], groups[1][0], groups[2][0]))
    if groups[0][1] == 2:
        kickers = tuple(sorted((g[0] for g in groups[1:]), reverse=True))
        return make_value(HandCategory.ONE_PAIR, (groups[0][0], *kickers))
    return make_value(HandCategory.HIGH_CARD, tuple(ranks))


def value_naive(cards: Iterable[int]) -> HandValue:
    """The hand value of the best five of 5, 6 or 7 cards."""
    cards = list(cards)
    _check_cards(cards)
    if len(cards) == 5:
        return value_5_naive(cards)
    return max(value_5_naive(five) for five in combinations(cards, 5))


def best_five_naive(cards: Iterable[int]) -> list[int]:
    """The five cards that make the best hand, sorted by card index."""
    cards = list(cards)
    _check_cards(cards)
    if len(cards) == 5:
        return sorted(cards)
    best = max(combinations(cards, 5), key=value_5_naive)
    return sorted(best)

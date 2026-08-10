"""Hand categories and the internal "hand value" tuple.

A *hand value* is ``(category, t1, t2, t3, t4, t5)``: the category followed by up
to five tiebreakers in order of significance, padded with ``-1``. Comparing two
values with ordinary tuple comparison gives the poker ordering, which is what the
canonical rank table is built from.
"""

from __future__ import annotations

from enum import IntEnum

from pokerbrain.cards import RANK_NAMES, RANK_NAMES_PLURAL

__all__ = ["HandCategory", "HandValue", "describe_value", "make_value"]


class HandCategory(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8


HandValue = tuple[int, int, int, int, int, int]

_PAD = (-1,) * 5


def make_value(category: HandCategory, tiebreakers: tuple[int, ...] = ()) -> HandValue:
    if len(tiebreakers) > 5:
        raise ValueError("a hand value has at most five tiebreakers")
    return (int(category), *tiebreakers, *_PAD[len(tiebreakers) :])


def describe_value(value: HandValue) -> str:
    category = HandCategory(value[0])
    t = value[1:]
    name = RANK_NAMES
    plural = RANK_NAMES_PLURAL
    match category:
        case HandCategory.STRAIGHT_FLUSH:
            return f"Straight Flush, {name[t[0]]} high"
        case HandCategory.FOUR_OF_A_KIND:
            return f"Four of a Kind, {plural[t[0]]} with a {name[t[1]]}"
        case HandCategory.FULL_HOUSE:
            return f"Full House, {plural[t[0]]} full of {plural[t[1]]}"
        case HandCategory.FLUSH:
            return f"Flush, {name[t[0]]} high"
        case HandCategory.STRAIGHT:
            return f"Straight, {name[t[0]]} high"
        case HandCategory.THREE_OF_A_KIND:
            return f"Three of a Kind, {plural[t[0]]}"
        case HandCategory.TWO_PAIR:
            return f"Two Pair, {plural[t[0]]} and {plural[t[1]]}"
        case HandCategory.ONE_PAIR:
            return f"Pair of {plural[t[0]]}"
        case _:
            return f"{name[t[0]]} high"

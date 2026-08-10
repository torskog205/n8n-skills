"""Lookup tables for the fast evaluator.

Two tables, built once on first use:

``flush_table()``
    Indexed by the 13-bit rank mask of a suit that holds five or more cards.
    When any suit is that long the best hand is necessarily the flush or the
    straight flush - with only seven cards you cannot hold five of one suit and
    also make quads or a full house - so this table short-circuits everything.

``rank_table()``
    Indexed by a perfect hash of the per-rank card counts: three bits per rank,
    which is exactly enough because no rank can appear more than four times. The
    key is a plain sum over the cards, and the value is the best *non-flush*
    hand available from those ranks.

Both tables store canonical ranks, so the fast evaluator is a couple of loads and
a dictionary lookup. The values in them are computed directly from rank counts
rather than by searching five-card subsets; the tests check every entry against
the naive evaluator.
"""

from __future__ import annotations

from pokerbrain.evaluator.canonical import (
    RANK_OF_VALUE,
    cards_for_counts,
    iter_rank_count_vectors,
)
from pokerbrain.evaluator.categories import HandCategory, HandValue, make_value

__all__ = [
    "HAND_SIZES",
    "flush_table",
    "flush_value",
    "nonflush_value",
    "rank_key_of_card",
    "rank_table",
    "straight_high",
]

HAND_SIZES = (5, 6, 7)

_WHEEL_MASK = (1 << 12) | (1 << 3) | (1 << 2) | (1 << 1) | 1
_STRAIGHTS: list[tuple[int, int]] = [
    (sum(1 << rank for rank in range(high - 4, high + 1)), high) for high in range(12, 3, -1)
] + [(_WHEEL_MASK, 3)]

#: ``rank_key_of_card[card]`` - add these up to get the perfect-hash key.
rank_key_of_card = tuple(1 << (3 * (card >> 2)) for card in range(52))


def straight_high(rank_mask: int) -> int | None:
    """The top card of the best straight in a 13-bit rank mask, or None."""
    for mask, high in _STRAIGHTS:
        if rank_mask & mask == mask:
            return high
    return None


def _top_ranks(rank_mask: int, count: int) -> tuple[int, ...]:
    out = []
    for rank in range(12, -1, -1):
        if rank_mask >> rank & 1:
            out.append(rank)
            if len(out) == count:
                break
    return tuple(out)


def flush_value(rank_mask: int) -> HandValue:
    """Best hand for a suit holding these ranks (five or more of them)."""
    if rank_mask.bit_count() < 5:
        raise ValueError("a flush needs at least five cards of one suit")
    high = straight_high(rank_mask)
    if high is not None:
        return make_value(HandCategory.STRAIGHT_FLUSH, (high,))
    return make_value(HandCategory.FLUSH, _top_ranks(rank_mask, 5))


def nonflush_value(counts: tuple[int, ...]) -> HandValue:
    """Best five-card hand from these per-rank counts, ignoring flushes."""
    present = 0
    quads: list[int] = []
    trips: list[int] = []
    pairs: list[int] = []
    for rank in range(12, -1, -1):
        count = counts[rank]
        if not count:
            continue
        present |= 1 << rank
        if count == 4:
            quads.append(rank)
        elif count == 3:
            trips.append(rank)
        elif count == 2:
            pairs.append(rank)

    if quads:
        quad = quads[0]
        kicker = _top_ranks(present & ~(1 << quad), 1)[0]
        return make_value(HandCategory.FOUR_OF_A_KIND, (quad, kicker))

    if trips and (len(trips) > 1 or pairs):
        trip = trips[0]
        pair = max(trips[1:] + pairs)
        return make_value(HandCategory.FULL_HOUSE, (trip, pair))

    high = straight_high(present)
    if high is not None:
        return make_value(HandCategory.STRAIGHT, (high,))

    if trips:
        trip = trips[0]
        kickers = _top_ranks(present & ~(1 << trip), 2)
        return make_value(HandCategory.THREE_OF_A_KIND, (trip, *kickers))

    if len(pairs) >= 2:
        high_pair, low_pair = pairs[0], pairs[1]
        rest = present & ~(1 << high_pair) & ~(1 << low_pair)
        return make_value(HandCategory.TWO_PAIR, (high_pair, low_pair, *_top_ranks(rest, 1)))

    if pairs:
        pair = pairs[0]
        kickers = _top_ranks(present & ~(1 << pair), 3)
        return make_value(HandCategory.ONE_PAIR, (pair, *kickers))

    return make_value(HandCategory.HIGH_CARD, _top_ranks(present, 5))


_FLUSH_TABLE: list[int] | None = None
_RANK_TABLE: dict[int, int] | None = None


def flush_table() -> list[int]:
    """8192 entries indexed by 13-bit rank mask; 0 where a flush is impossible."""
    global _FLUSH_TABLE
    if _FLUSH_TABLE is None:
        table = [0] * (1 << 13)
        for rank_mask in range(1 << 13):
            if rank_mask.bit_count() >= 5:
                table[rank_mask] = RANK_OF_VALUE[flush_value(rank_mask)]
        _FLUSH_TABLE = table
    return _FLUSH_TABLE


def rank_table() -> dict[int, int]:
    """Perfect-hash table from per-rank counts to the best non-flush rank."""
    global _RANK_TABLE
    if _RANK_TABLE is None:
        table: dict[int, int] = {}
        for size in HAND_SIZES:
            for counts in iter_rank_count_vectors(size):
                key = sum(count << (3 * rank) for rank, count in enumerate(counts))
                table[key] = RANK_OF_VALUE[nonflush_value(counts)]
        _RANK_TABLE = table
    return _RANK_TABLE


def iter_table_entries():
    """(counts, cards, rank) for every rank-table entry - used by the tests."""
    for size in HAND_SIZES:
        for counts in iter_rank_count_vectors(size):
            key = sum(count << (3 * rank) for rank, count in enumerate(counts))
            yield counts, cards_for_counts(counts), rank_table()[key]

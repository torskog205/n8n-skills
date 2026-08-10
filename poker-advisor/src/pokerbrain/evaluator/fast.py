"""The fast evaluator: constant-time 5-, 6- and 7-card evaluation via lookup tables."""

from __future__ import annotations

from collections.abc import Iterable

from pokerbrain.evaluator.tables import flush_table, rank_key_of_card, rank_table

__all__ = ["evaluate", "evaluate_mask", "warm_up"]


def evaluate(cards: Iterable[int]) -> int:
    """Canonical rank of the best five-card hand in 5 to 7 cards. Higher is better."""
    cards = tuple(cards)
    count = len(cards)
    if not 5 <= count <= 7:
        raise ValueError(f"expected 5 to 7 cards, got {count}")

    clubs = diamonds = hearts = spades = 0
    key = 0
    for card in cards:
        if not 0 <= card < 52:
            raise ValueError(f"card index out of range: {card}")
        suit = card & 3
        bit = 1 << (card >> 2)
        if suit == 0:
            clubs |= bit
        elif suit == 1:
            diamonds |= bit
        elif suit == 2:
            hearts |= bit
        else:
            spades |= bit
        key += rank_key_of_card[card]

    if clubs.bit_count() + diamonds.bit_count() + hearts.bit_count() + spades.bit_count() != count:
        raise ValueError("duplicate cards in hand")

    for suited in (clubs, diamonds, hearts, spades):
        if suited.bit_count() >= 5:
            return flush_table()[suited]

    return rank_table()[key]


def evaluate_mask(mask: int) -> int:
    """Canonical rank of the cards set in a 52-bit mask."""
    if mask >> 52:
        raise ValueError("mask has bits set outside the 52-card deck")
    return evaluate([card for card in range(52) if mask >> card & 1])


def warm_up() -> None:
    """Build the lookup tables now rather than on the first evaluation."""
    flush_table()
    rank_table()

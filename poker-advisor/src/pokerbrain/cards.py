"""Cards as bits in a 52-bit integer.

A card is an ``int`` in ``0..51`` with ``index = rank * 4 + suit``:

* rank ``0..12`` maps to ``2..A``
* suit ``0..3`` maps to clubs, diamonds, hearts, spades

A *set* of cards is a 52-bit ``int`` with one bit per card. Union is ``|``,
"do these two sets conflict" is ``&``, and card removal is ``& ~mask``. Sorting
card indices sorts by rank first and suit second, which is the order humans
expect to read them in.

This encoding is deliberately the same one ``phevaluator`` uses, so the
cross-validation tests can pass card indices straight through.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Sequence

__all__ = [
    "FULL_DECK_MASK",
    "NUM_CARDS",
    "NUM_RANKS",
    "NUM_SUITS",
    "RANK_CHARS",
    "RANK_NAMES",
    "RANK_NAMES_PLURAL",
    "SUIT_CHARS",
    "Deck",
    "card_mask",
    "card_rank",
    "card_suit",
    "card_to_pretty",
    "card_to_str",
    "cards_mask",
    "cards_to_pretty",
    "cards_to_str",
    "make_card",
    "mask_count",
    "mask_to_cards",
    "mask_to_str",
    "masks_conflict",
    "parse_card",
    "parse_cards",
]

NUM_RANKS = 13
NUM_SUITS = 4
NUM_CARDS = NUM_RANKS * NUM_SUITS
FULL_DECK_MASK = (1 << NUM_CARDS) - 1

RANK_CHARS = "23456789TJQKA"
SUIT_CHARS = "cdhs"
SUIT_GLYPHS = "♣♦♥♠"

RANK_NAMES = (
    "Deuce", "Three", "Four", "Five", "Six", "Seven", "Eight",
    "Nine", "Ten", "Jack", "Queen", "King", "Ace",
)  # fmt: skip
RANK_NAMES_PLURAL = (
    "Deuces", "Threes", "Fours", "Fives", "Sixes", "Sevens", "Eights",
    "Nines", "Tens", "Jacks", "Queens", "Kings", "Aces",
)  # fmt: skip

_RANK_INDEX = {char: i for i, char in enumerate(RANK_CHARS)}
_SUIT_INDEX = {char: i for i, char in enumerate(SUIT_CHARS)}
_SUIT_INDEX.update({glyph: i for i, glyph in enumerate(SUIT_GLYPHS)})

_SEPARATORS = " ,\t\n\r"


def make_card(rank: int, suit: int) -> int:
    """Build a card index from a rank (0=deuce) and a suit (0=clubs)."""
    if not 0 <= rank < NUM_RANKS:
        raise ValueError(f"rank out of range: {rank}")
    if not 0 <= suit < NUM_SUITS:
        raise ValueError(f"suit out of range: {suit}")
    return rank * NUM_SUITS + suit


def card_rank(card: int) -> int:
    return card >> 2


def card_suit(card: int) -> int:
    return card & 3


def parse_card(text: str) -> int:
    """Parse a single card such as ``"As"``, ``"td"`` or ``"9♥"``."""
    if not isinstance(text, str) or len(text) != 2:
        raise ValueError(f"not a card: {text!r}")
    rank = _RANK_INDEX.get(text[0].upper())
    suit = _SUIT_INDEX.get(text[1] if text[1] in SUIT_GLYPHS else text[1].lower())
    if rank is None or suit is None:
        raise ValueError(f"not a card: {text!r}")
    return rank * NUM_SUITS + suit


def parse_cards(cards: str | Iterable[str], *, unique: bool = True) -> list[int]:
    """Parse ``"AsKdTh"``, ``"As Kd Th"``, ``"As,Kd,Th"`` or ``["As", "Kd"]``."""
    if isinstance(cards, str):
        stripped = "".join(ch for ch in cards if ch not in _SEPARATORS)
        if len(stripped) % 2:
            raise ValueError(f"not a whole number of cards: {cards!r}")
        tokens = [stripped[i : i + 2] for i in range(0, len(stripped), 2)]
    else:
        tokens = list(cards)
    parsed = [parse_card(token) for token in tokens]
    if unique and len(set(parsed)) != len(parsed):
        raise ValueError(f"duplicate cards in {cards!r}")
    return parsed


def card_to_str(card: int) -> str:
    if not 0 <= card < NUM_CARDS:
        raise ValueError(f"card index out of range: {card}")
    return RANK_CHARS[card >> 2] + SUIT_CHARS[card & 3]


def card_to_pretty(card: int) -> str:
    if not 0 <= card < NUM_CARDS:
        raise ValueError(f"card index out of range: {card}")
    return RANK_CHARS[card >> 2] + SUIT_GLYPHS[card & 3]


def cards_to_str(cards: Iterable[int]) -> str:
    return "".join(card_to_str(c) for c in cards)


def cards_to_pretty(cards: Iterable[int]) -> str:
    return " ".join(card_to_pretty(c) for c in cards)


def card_mask(card: int) -> int:
    if not 0 <= card < NUM_CARDS:
        raise ValueError(f"card index out of range: {card}")
    return 1 << card


def cards_mask(cards: Iterable[int]) -> int:
    mask = 0
    for card in cards:
        mask |= card_mask(card)
    return mask


def mask_to_cards(mask: int) -> list[int]:
    """Card indices in a mask, ascending (rank first, then suit)."""
    if mask & ~FULL_DECK_MASK:
        raise ValueError("mask has bits set outside the 52-card deck")
    return [card for card in range(NUM_CARDS) if mask >> card & 1]


def mask_to_str(mask: int) -> str:
    return cards_to_str(mask_to_cards(mask))


def mask_count(mask: int) -> int:
    return mask.bit_count()


def masks_conflict(a: int, b: int) -> bool:
    """True when the two card sets share at least one card."""
    return bool(a & b)


class Deck:
    """A shuffled or scripted deck that deals without replacement."""

    def __init__(
        self,
        seed: int | None = None,
        cards: Sequence[int] | None = None,
        rng: random.Random | None = None,
    ) -> None:
        if cards is not None:
            self._cards = list(cards)
            if len(set(self._cards)) != len(self._cards):
                raise ValueError("scripted deck contains duplicate cards")
            for card in self._cards:
                card_mask(card)  # range check
        else:
            self._cards = list(range(NUM_CARDS))
            (rng or random.Random(seed)).shuffle(self._cards)
        self._pos = 0

    @property
    def remaining(self) -> list[int]:
        return self._cards[self._pos :]

    @property
    def remaining_mask(self) -> int:
        return cards_mask(self.remaining)

    def deal(self, count: int = 1) -> list[int]:
        if count < 0:
            raise ValueError("cannot deal a negative number of cards")
        if self._pos + count > len(self._cards):
            raise ValueError(
                f"deck exhausted: asked for {count}, {len(self._cards) - self._pos} left"
            )
        dealt = self._cards[self._pos : self._pos + count]
        self._pos += count
        return dealt

    def remove(self, cards: Iterable[int]) -> None:
        """Take specific cards out of what is left to deal."""
        dead = set(cards)
        unknown = dead - set(self.remaining)
        if unknown:
            raise ValueError(f"cannot remove cards that are not in the deck: {sorted(unknown)}")
        self._cards = self._cards[: self._pos] + [c for c in self.remaining if c not in dead]

    def __len__(self) -> int:
        return len(self._cards) - self._pos

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Deck({len(self)} cards left)"

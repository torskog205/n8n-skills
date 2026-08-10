"""Cross-validation of the fast lookup-table evaluator.

Three independent references:
  1. the naive evaluator (written first, optimised for obviousness),
  2. the textbook class/frequency counts,
  3. phevaluator, an external reference implementation.
"""

from __future__ import annotations

import os
import random
from itertools import combinations

import pytest

from pokerbrain.cards import cards_to_str, parse_cards
from pokerbrain.evaluator import (
    NUM_HAND_CLASSES,
    evaluate,
    evaluate_mask,
    evaluate_naive,
)
from pokerbrain.evaluator.canonical import iter_class_representatives

phevaluator = pytest.importorskip("phevaluator", reason="dev-only reference implementation")


def _xval_hands(default: int) -> int:
    return int(os.environ.get("POKERBRAIN_XVAL_HANDS", default))


def test_fast_and_naive_agree_on_the_documented_examples():
    for text in [
        "AsKsQsJsTs",
        "5h4h3h2hAh",
        "7c7d7h7s2c",
        "7c7d7h2s2c",
        "As9s7s4s2s",
        "9c8d7h6s5c",
        "AsAdAh7s2c",
        "AsAdKhKs2c",
        "AsAd9h7s2c",
        "AsQd9h7s2c",
        "AsKs9s4s2sKdKh",
        "9c8d7h6s5c4d2h",
    ]:
        cards = parse_cards(text)
        assert evaluate(cards) == evaluate_naive(cards), text


def test_fast_evaluator_covers_every_hand_class():
    """One representative of each of the 7462 classes, straight through the tables."""
    seen = set()
    for cards in iter_class_representatives():
        fast = evaluate(cards)
        assert fast == evaluate_naive(cards), cards_to_str(cards)
        seen.add(fast)
    assert seen == set(range(1, NUM_HAND_CLASSES + 1))


def test_fast_evaluator_accepts_a_52_bit_mask():
    cards = parse_cards("AsKs9s4s2sKdKh")
    mask = 0
    for card in cards:
        mask |= 1 << card
    assert evaluate_mask(mask) == evaluate(cards)


def test_fast_evaluator_rejects_bad_input():
    with pytest.raises(ValueError):
        evaluate(parse_cards("AsKsQsJs"))
    with pytest.raises(ValueError):
        evaluate(parse_cards("AsKsQsJsTs9s8s7s"))


@pytest.mark.parametrize("num_cards", [5, 6, 7])
def test_fast_matches_naive_on_random_hands(num_cards):
    rng = random.Random(20240517 + num_cards)
    hands = _xval_hands(5_000)
    deck = list(range(52))
    for _ in range(hands):
        cards = rng.sample(deck, num_cards)
        assert evaluate(cards) == evaluate_naive(cards), cards_to_str(cards)


def test_fast_matches_phevaluator_on_random_seven_card_hands():
    """phevaluator ranks 1 (best) .. 7462 (worst); ours is the mirror image."""
    from phevaluator import evaluate_cards

    rng = random.Random(31337)
    deck = list(range(52))
    for _ in range(_xval_hands(20_000)):
        cards = rng.sample(deck, 7)
        assert evaluate(cards) + evaluate_cards(*cards) == NUM_HAND_CLASSES + 1


@pytest.mark.slow
def test_fast_matches_naive_on_every_five_card_hand():
    """All 2,598,960 five-card hands."""
    for cards in combinations(range(52), 5):
        assert evaluate(cards) == evaluate_naive(cards), cards


@pytest.mark.slow
def test_fast_matches_phevaluator_on_one_million_random_hands():
    from phevaluator import evaluate_cards

    rng = random.Random(1_000_000)
    deck = list(range(52))
    for _ in range(_xval_hands(1_000_000)):
        cards = rng.sample(deck, 7)
        assert evaluate(cards) + evaluate_cards(*cards) == NUM_HAND_CLASSES + 1

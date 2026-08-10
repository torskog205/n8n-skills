"""Hand-ranking rules, exhaustively exercised against the naive evaluator.

These tests are the specification: they encode the rules of Texas Hold'em hand
ranking directly, so that the fast lookup-table evaluator can later be checked
against something that was written to be obviously correct rather than fast.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

import pytest

from pokerbrain.cards import cards_to_str, parse_cards
from pokerbrain.evaluator import (
    NUM_HAND_CLASSES,
    HandCategory,
    best_five,
    category_of,
    describe,
    evaluate_naive,
)


def rank(text: str) -> int:
    """Canonical strength of a hand written as '"AsKsQsJsTs"'. Higher is stronger."""
    return evaluate_naive(parse_cards(text))


def cat(text: str) -> HandCategory:
    return category_of(rank(text))


# --------------------------------------------------------------------------------------
# Categories
# --------------------------------------------------------------------------------------

CATEGORY_EXAMPLES = [
    ("AsKsQsJsTs", HandCategory.STRAIGHT_FLUSH),
    ("5h4h3h2hAh", HandCategory.STRAIGHT_FLUSH),  # the wheel is a straight flush
    ("7c7d7h7s2c", HandCategory.FOUR_OF_A_KIND),
    ("7c7d7h2s2c", HandCategory.FULL_HOUSE),
    ("As9s7s4s2s", HandCategory.FLUSH),
    ("9c8d7h6s5c", HandCategory.STRAIGHT),
    ("5h4c3d2sAh", HandCategory.STRAIGHT),  # the wheel is a straight
    ("AsAdAh7s2c", HandCategory.THREE_OF_A_KIND),
    ("AsAdKhKs2c", HandCategory.TWO_PAIR),
    ("AsAd9h7s2c", HandCategory.ONE_PAIR),
    ("AsQd9h7s2c", HandCategory.HIGH_CARD),
]


@pytest.mark.parametrize(("hand", "expected"), CATEGORY_EXAMPLES)
def test_hand_is_classified_into_the_right_category(hand, expected):
    assert cat(hand) is expected


def test_categories_are_ordered_strictly():
    ordered = [hand for hand, _ in CATEGORY_EXAMPLES if hand != "5h4h3h2hAh"]
    # one representative per category, strongest first
    representatives = [
        "AsKsQsJsTs",  # straight flush
        "7c7d7h7s2c",  # quads
        "7c7d7h2s2c",  # full house
        "As9s7s4s2s",  # flush
        "9c8d7h6s5c",  # straight
        "AsAdAh7s2c",  # trips
        "AsAdKhKs2c",  # two pair
        "AsAd9h7s2c",  # one pair
        "AsQd9h7s2c",  # high card
    ]
    assert len(representatives) == len(HandCategory)
    ranks = [rank(h) for h in representatives]
    assert ranks == sorted(ranks, reverse=True), ranks
    assert len(set(ranks)) == len(ranks)
    assert ordered  # sanity: the parametrised list above is non-empty


# --------------------------------------------------------------------------------------
# Within-category comparisons
# --------------------------------------------------------------------------------------


def test_straight_flushes_are_ordered_by_top_card_with_the_wheel_lowest():
    royal = rank("AsKsQsJsTs")
    king_high = rank("KsQsJsTs9s")
    six_high = rank("6s5s4s3s2s")
    wheel = rank("5s4s3s2sAs")
    assert royal > king_high > six_high > wheel
    assert category_of(wheel) is HandCategory.STRAIGHT_FLUSH


def test_quads_compare_on_quad_rank_then_kicker():
    assert rank("8c8d8h8sKc") > rank("7c7d7h7sAc")
    assert rank("7c7d7h7sAc") > rank("7c7d7h7sKc")
    assert rank("7c7d7h7sKc") == rank("7c7d7h7sKd")  # suits are irrelevant


def test_full_houses_compare_on_trips_before_pair():
    assert rank("8c8d8h2s2c") > rank("7c7d7hAsAc")
    assert rank("7c7d7hAsAc") > rank("7c7d7hKsKc")
    assert rank("7c7d7hKsKc") == rank("7h7s7dKhKd")


def test_flushes_compare_card_by_card():
    assert rank("AhQh9h7h5h") > rank("KhQhJhTh8h")
    assert rank("AhQh9h7h5h") > rank("AhQh9h7h4h")
    assert rank("AhQh9h7h5h") == rank("AsQs9s7s5s")


def test_straights_compare_on_top_card_and_the_wheel_is_the_weakest():
    assert rank("AsKdQhJcTs") > rank("KsQdJhTc9s")
    assert rank("6s5d4h3c2s") > rank("5s4d3h2cAs")
    assert category_of(rank("5s4d3h2cAs")) is HandCategory.STRAIGHT
    # ...and an ace-low straight is not an ace-high anything
    assert rank("5s4d3h2cAs") < rank("6s5d4h3c2s")


def test_ace_cannot_wrap_around():
    assert category_of(rank("QsKdAh2c3s")) is HandCategory.HIGH_CARD


def test_trips_compare_on_trip_rank_then_both_kickers():
    assert rank("9c9d9hAs2c") > rank("8c8d8hAsKc")
    assert rank("9c9d9hAs2c") > rank("9c9d9hKsQc")
    assert rank("9c9d9hAsKc") > rank("9c9d9hAsQc")


def test_two_pair_compares_top_pair_then_bottom_pair_then_kicker():
    assert rank("AsAdKhKc2s") > rank("QsQdJhJcAs")
    assert rank("AsAdKhKc2s") > rank("AsAdQhQcKs")
    assert rank("AsAdKhKcQs") > rank("AsAdKhKcJs")


def test_one_pair_compares_pair_then_three_kickers():
    assert rank("AsAd7h5c3s") > rank("KsKdQhJcTs")
    assert rank("AsAdKh5c3s") > rank("AsAdQh5c3s")
    assert rank("AsAdKhQc3s") > rank("AsAdKhJc3s")
    assert rank("AsAdKhQcJs") > rank("AsAdKhQcTs")


def test_high_card_compares_all_five_cards():
    assert rank("AsQd9h7c5s") > rank("KsQdJh9c7s")
    assert rank("AsQd9h7c5s") > rank("AsQd9h7c4s")
    assert rank("AsQd9h7c5s") == rank("AhQs9c7d5h")


# --------------------------------------------------------------------------------------
# Seven-card selection
# --------------------------------------------------------------------------------------


def test_seven_card_hand_picks_the_best_five():
    # a flush is available and beats the two pair that also exists
    seven = "AsKs9s4s2s KdKh"
    assert cat(seven) is HandCategory.FLUSH
    assert cards_to_str(best_five(parse_cards(seven))) == "2s4s9sKsAs"


def test_seven_card_hand_can_ignore_both_hole_cards():
    board_plays = rank("AsKsQsJsTs 2c3d")
    assert cat("AsKsQsJsTs 2c3d") is HandCategory.STRAIGHT_FLUSH
    assert board_plays == rank("AsKsQsJsTs")


def test_seven_cards_prefer_the_higher_of_two_possible_straights():
    assert rank("9c8d7h6s5c4d2h") == rank("9c8d7h6s5c")


def test_seven_cards_prefer_the_best_full_house_available():
    # 7s7d7h + AsAd, not 7s7d7h + 2c2s
    assert rank("7s7d7hAsAd2c2s") == rank("7s7d7hAsAd")


def test_six_and_seven_card_hands_are_supported():
    assert cat("AsKsQsJsTs2c") is HandCategory.STRAIGHT_FLUSH
    assert cat("AsAdKhKc2s3d4h") is HandCategory.TWO_PAIR


def test_evaluator_rejects_too_few_or_too_many_cards():
    for text in ["AsKsQsJs", "AsKsQsJsTs9s8s7s"]:
        with pytest.raises(ValueError):
            evaluate_naive(parse_cards(text))


def test_evaluator_rejects_duplicate_cards():
    with pytest.raises(ValueError):
        evaluate_naive(parse_cards("AsAsKdQhJc", unique=False))


# --------------------------------------------------------------------------------------
# Exhaustive structure of the rank space
# --------------------------------------------------------------------------------------


def test_rank_space_has_7462_classes_with_the_textbook_shape():
    assert NUM_HAND_CLASSES == 7462
    counts = Counter(category_of(r) for r in range(1, NUM_HAND_CLASSES + 1))
    assert counts == {
        HandCategory.HIGH_CARD: 1277,
        HandCategory.ONE_PAIR: 2860,
        HandCategory.TWO_PAIR: 858,
        HandCategory.THREE_OF_A_KIND: 858,
        HandCategory.STRAIGHT: 10,
        HandCategory.FLUSH: 1277,
        HandCategory.FULL_HOUSE: 156,
        HandCategory.FOUR_OF_A_KIND: 156,
        HandCategory.STRAIGHT_FLUSH: 10,
    }


def test_rank_space_is_monotone_in_category():
    """Ranks are laid out so that every hand of a stronger category outranks every
    hand of a weaker one."""
    highest_seen: dict[HandCategory, int] = {}
    lowest_seen: dict[HandCategory, int] = {}
    for r in range(1, NUM_HAND_CLASSES + 1):
        c = category_of(r)
        lowest_seen.setdefault(c, r)
        highest_seen[c] = r
    ordered = sorted(HandCategory)
    for weaker, stronger in zip(ordered, ordered[1:], strict=False):
        assert highest_seen[weaker] < lowest_seen[stronger]


def test_describe_is_human_readable():
    assert describe(rank("AsKsQsJsTs")) == "Straight Flush, Ace high"
    assert describe(rank("5h4h3h2hAh")) == "Straight Flush, Five high"
    assert describe(rank("7c7d7h7s2c")) == "Four of a Kind, Sevens with a Deuce"
    assert describe(rank("7c7d7hKsKc")) == "Full House, Sevens full of Kings"
    assert describe(rank("As9s7s4s2s")) == "Flush, Ace high"
    assert describe(rank("9c8d7h6s5c")) == "Straight, Nine high"
    assert describe(rank("AsAdAh7s2c")) == "Three of a Kind, Aces"
    assert describe(rank("AsAdKhKs2c")) == "Two Pair, Aces and Kings"
    assert describe(rank("AsAd9h7s2c")) == "Pair of Aces"
    assert describe(rank("AsQd9h7s2c")) == "Ace high"


@pytest.mark.slow
def test_every_five_card_hand_lands_in_the_expected_category():
    """All 2,598,960 five-card hands, counted by category."""
    counts = Counter()
    for hand in combinations(range(52), 5):
        counts[category_of(evaluate_naive(hand))] += 1
    assert counts == {
        HandCategory.HIGH_CARD: 1_302_540,
        HandCategory.ONE_PAIR: 1_098_240,
        HandCategory.TWO_PAIR: 123_552,
        HandCategory.THREE_OF_A_KIND: 54_912,
        HandCategory.STRAIGHT: 10_200,
        HandCategory.FLUSH: 5_108,
        HandCategory.FULL_HOUSE: 3_744,
        HandCategory.FOUR_OF_A_KIND: 624,
        HandCategory.STRAIGHT_FLUSH: 40,
    }
    assert sum(counts.values()) == 2_598_960

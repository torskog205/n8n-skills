"""Card / deck module tests: parsing, printing, and the 52-bit mask representation."""

from __future__ import annotations

import pytest

from pokerbrain.cards import (
    FULL_DECK_MASK,
    NUM_CARDS,
    RANK_CHARS,
    SUIT_CHARS,
    Deck,
    card_mask,
    card_rank,
    card_suit,
    card_to_pretty,
    card_to_str,
    cards_mask,
    cards_to_str,
    make_card,
    mask_count,
    mask_to_cards,
    mask_to_str,
    masks_conflict,
    parse_card,
    parse_cards,
)


def test_every_card_round_trips_through_string_form():
    seen = set()
    for rank in range(13):
        for suit in range(4):
            card = make_card(rank, suit)
            text = card_to_str(card)
            assert text == RANK_CHARS[rank] + SUIT_CHARS[suit]
            assert parse_card(text) == card
            assert card_rank(card) == rank
            assert card_suit(card) == suit
            seen.add(card)
    assert len(seen) == NUM_CARDS
    assert seen == set(range(NUM_CARDS))


def test_parse_card_is_case_insensitive_and_accepts_pretty_suits():
    assert parse_card("as") == parse_card("As") == parse_card("AS")
    assert parse_card("td") == parse_card("Td")
    assert parse_card("A♠") == parse_card("As")
    assert parse_card("9♥") == parse_card("9h")


@pytest.mark.parametrize("bad", ["", "A", "Axs", "1s", "Ax", "As ", " As", "AsKd"])
def test_parse_card_rejects_junk(bad):
    with pytest.raises(ValueError):
        parse_card(bad)


def test_parse_cards_accepts_several_spellings():
    expected = [parse_card("As"), parse_card("Kd"), parse_card("Th")]
    assert parse_cards("AsKdTh") == expected
    assert parse_cards("As Kd Th") == expected
    assert parse_cards("As,Kd,Th") == expected
    assert parse_cards(["As", "Kd", "Th"]) == expected
    assert parse_cards("") == []


def test_parse_cards_rejects_duplicates_by_default():
    with pytest.raises(ValueError):
        parse_cards("AsAs")
    assert len(parse_cards("AsAs", unique=False)) == 2


def test_pretty_printing():
    assert card_to_pretty(parse_card("As")) == "A♠"
    assert cards_to_str(parse_cards("AsKd")) == "AsKd"
    assert mask_to_str(cards_mask(parse_cards("2c3d"))) == "2c3d"


def test_mask_is_one_bit_per_card():
    for card in range(NUM_CARDS):
        assert card_mask(card) == 1 << card
        assert mask_count(card_mask(card)) == 1

    deck_mask = cards_mask(range(NUM_CARDS))
    assert deck_mask == FULL_DECK_MASK
    assert mask_count(FULL_DECK_MASK) == 52
    assert mask_to_cards(FULL_DECK_MASK) == list(range(NUM_CARDS))


def test_mask_set_algebra():
    hero = cards_mask(parse_cards("AsKs"))
    villain = cards_mask(parse_cards("QhQd"))
    board = cards_mask(parse_cards("As7c2d"))

    # union is an OR
    assert mask_count(hero | villain) == 4
    # conflict test is an AND
    assert not masks_conflict(hero, villain)
    assert masks_conflict(hero, board)
    # card removal is a mask
    remaining = FULL_DECK_MASK & ~(hero | villain)
    assert mask_count(remaining) == 48
    assert not masks_conflict(remaining, hero)


def test_mask_to_cards_is_sorted_by_rank_then_suit():
    mask = cards_mask(parse_cards("2c As Kd 2d"))
    assert [card_to_str(c) for c in mask_to_cards(mask)] == ["2c", "2d", "Kd", "As"]


def test_deck_deals_without_replacement_and_is_seed_reproducible():
    a = Deck(seed=1234)
    b = Deck(seed=1234)
    assert a.deal(9) == b.deal(9)
    assert len(a.remaining) == 52 - 9

    deck = Deck(seed=7)
    dealt = deck.deal(52)
    assert len(set(dealt)) == 52
    assert deck.remaining == []
    with pytest.raises(ValueError):
        deck.deal(1)


def test_deck_can_be_scripted_and_removes_dealt_cards_from_the_mask():
    deck = Deck(cards=parse_cards("AsKsQsJsTs"))
    assert cards_to_str(deck.deal(2)) == "AsKs"
    assert deck.remaining_mask == cards_mask(parse_cards("QsJsTs"))


def test_deck_can_have_cards_removed_up_front():
    deck = Deck(seed=3)
    deck.remove(parse_cards("AsKs"))
    assert len(deck.remaining) == 50
    assert not masks_conflict(deck.remaining_mask, cards_mask(parse_cards("AsKs")))

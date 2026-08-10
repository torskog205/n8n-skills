"""Side-pot specification.

Written before the pot code existed, because side pots are where home-grown poker
engines go wrong. The invariant that matters more than any individual scenario:

    the pot always balances to the chips paid in, and every chip paid in is
    either won by somebody or returned to the player who put it there.
"""

from __future__ import annotations

import random

import pytest

from pokerbrain.cards import parse_cards
from pokerbrain.pots import Pot, award_pots, build_pots
from pokerbrain.state import Action, GameState

# --------------------------------------------------------------------------------------
# build_pots: layering contributions into main + side pots
# --------------------------------------------------------------------------------------


def test_single_pot_when_everybody_paid_the_same():
    pots = build_pots({0: 50, 1: 50, 2: 50}, folded=set())
    assert pots == [Pot(amount=150, eligible=(0, 1, 2))]


def test_three_simultaneous_all_ins_produce_a_main_pot_and_two_side_pots():
    # P0 200 (uncalled excess already returned), P1 100, P2 60, P3 25
    pots = build_pots({0: 100, 1: 100, 2: 60, 3: 25}, folded=set())
    assert pots == [
        Pot(amount=100, eligible=(0, 1, 2, 3)),  # 25 x 4
        Pot(amount=105, eligible=(0, 1, 2)),  # 35 x 3
        Pot(amount=80, eligible=(0, 1)),  # 40 x 2
    ]
    assert sum(p.amount for p in pots) == 285


def test_four_simultaneous_all_ins_produce_three_side_pots():
    pots = build_pots({0: 10, 1: 20, 2: 30, 3: 40, 4: 40}, folded=set())
    assert pots == [
        Pot(amount=50, eligible=(0, 1, 2, 3, 4)),
        Pot(amount=40, eligible=(1, 2, 3, 4)),
        Pot(amount=30, eligible=(2, 3, 4)),
        Pot(amount=20, eligible=(3, 4)),
    ]
    assert sum(p.amount for p in pots) == 140


def test_folded_players_pay_into_the_pot_but_are_not_eligible():
    pots = build_pots({0: 10, 1: 40, 2: 20, 3: 40}, folded={0})
    # levels 10 / 20 / 40; the 10 and 20 layers share an eligible set and merge
    assert pots == [
        Pot(amount=70, eligible=(1, 2, 3)),
        Pot(amount=40, eligible=(1, 3)),
    ]
    assert sum(p.amount for p in pots) == 150


def test_a_layer_that_only_folded_players_could_win_still_merges_downward():
    # everyone but P2 folded; all their chips are dead money in P2's pot
    pots = build_pots({0: 30, 1: 30, 2: 10}, folded={0, 1})
    assert pots == [Pot(amount=70, eligible=(2,))]


def test_players_who_paid_nothing_are_ignored():
    pots = build_pots({0: 0, 1: 25, 2: 25}, folded=set())
    assert pots == [Pot(amount=50, eligible=(1, 2))]


def test_no_contributions_means_no_pots():
    assert build_pots({}, folded=set()) == []
    assert build_pots({0: 0, 1: 0}, folded=set()) == []


def test_eligibility_shrinks_monotonically_and_amounts_are_positive():
    pots = build_pots({0: 5, 1: 17, 2: 23, 3: 23, 4: 99}, folded={3})
    for pot in pots:
        assert pot.amount > 0
    for earlier, later in zip(pots, pots[1:], strict=False):
        assert set(later.eligible) < set(earlier.eligible)


@pytest.mark.parametrize("seed", range(50))
def test_pot_layers_always_balance_to_the_chips_paid_in(seed):
    rng = random.Random(seed)
    n = rng.randint(2, 6)
    contributions = {i: rng.randint(0, 200) for i in range(n)}
    folded = {i for i in range(n) if rng.random() < 0.4}
    if len(folded) == n:  # somebody has to be left to win it
        folded.pop()
    pots = build_pots(contributions, folded)
    assert sum(p.amount for p in pots) == sum(contributions.values())
    for pot in pots:
        assert pot.eligible, "every layer must have at least one eligible player"
        assert not (set(pot.eligible) & folded)


# --------------------------------------------------------------------------------------
# award_pots: handing the layers out
# --------------------------------------------------------------------------------------


def test_each_pot_goes_to_the_best_eligible_hand():
    pots = [
        Pot(amount=100, eligible=(0, 1, 2, 3)),
        Pot(amount=105, eligible=(0, 1, 2)),
        Pot(amount=80, eligible=(0, 1)),
    ]
    ranks = {0: 3000, 1: 2000, 2: 4000, 3: 5000}
    payouts = award_pots(pots, ranks, odd_chip_order=[0, 1, 2, 3])
    assert payouts == {3: 100, 2: 105, 0: 80}
    assert sum(payouts.values()) == sum(p.amount for p in pots)


def test_a_pot_with_a_single_eligible_player_needs_no_hand_rank():
    pots = [Pot(amount=40, eligible=(2,))]
    assert award_pots(pots, {}, odd_chip_order=[0, 1, 2]) == {2: 40}


def test_tied_hands_split_the_pot():
    pots = [Pot(amount=100, eligible=(0, 1))]
    payouts = award_pots(pots, {0: 4000, 1: 4000}, odd_chip_order=[0, 1])
    assert payouts == {0: 50, 1: 50}


def test_odd_chips_go_to_the_first_player_in_odd_chip_order():
    pots = [Pot(amount=101, eligible=(0, 1))]
    assert award_pots(pots, {0: 7, 1: 7}, odd_chip_order=[1, 0]) == {0: 50, 1: 51}
    assert award_pots(pots, {0: 7, 1: 7}, odd_chip_order=[0, 1]) == {0: 51, 1: 50}


def test_odd_chips_are_spread_one_at_a_time_across_a_three_way_split():
    pots = [Pot(amount=101, eligible=(0, 1, 2))]
    payouts = award_pots(pots, {0: 7, 1: 7, 2: 7}, odd_chip_order=[2, 0, 1])
    assert payouts == {2: 34, 0: 34, 1: 33}
    assert sum(payouts.values()) == 101


@pytest.mark.parametrize("seed", range(50))
def test_awarding_never_creates_or_destroys_chips(seed):
    rng = random.Random(1000 + seed)
    n = rng.randint(2, 6)
    contributions = {i: rng.randint(1, 300) for i in range(n)}
    folded = {i for i in range(n) if rng.random() < 0.3}
    if len(folded) == n:
        folded.pop()
    pots = build_pots(contributions, folded)
    ranks = {i: rng.randint(1, 7462) for i in range(n) if i not in folded}
    payouts = award_pots(pots, ranks, odd_chip_order=list(range(n)))
    assert sum(payouts.values()) == sum(contributions.values())


# --------------------------------------------------------------------------------------
# End-to-end: side pots produced by an actual hand
# --------------------------------------------------------------------------------------

BOARD = "Kd8c4h2s3h"


def test_three_way_all_in_hand_splits_into_three_pots_and_balances():
    """P0 covers everyone; P1, P2 and P3 are all-in for different amounts.

    P3 wins the main pot, P2 the first side pot, P0 the second, and P0's
    uncalled excess comes back to them.
    """
    gs = GameState.new_hand(
        stacks=[200, 100, 60, 25],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in ("AcKc", "QcQd", "8s8d", "KsKh")],
        board=parse_cards(BOARD),
    )
    # 4-handed: P0 button, P1 small blind, P2 big blind, P3 under the gun.
    assert gs.to_act == 3
    gs.apply(Action.raise_to(25))  # P3 all-in
    assert gs.to_act == 0
    gs.apply(Action.raise_to(200))  # P0 all-in over the top
    assert gs.to_act == 1
    gs.apply(Action.call())  # P1 all-in for 100
    assert gs.to_act == 2
    gs.apply(Action.call())  # P2 all-in for 60

    assert gs.is_complete
    result = gs.result
    assert [(p.amount, p.eligible) for p in result.pots] == [
        (100, (0, 1, 2, 3)),
        (105, (0, 1, 2)),
        (80, (0, 1)),
    ]
    assert result.payouts == {3: 100, 2: 105, 0: 80}
    # P0 shoved 200 but only 100 was called; the excess comes back.
    assert result.final_stacks == [180, 0, 105, 100]
    assert sum(result.final_stacks) == 200 + 100 + 60 + 25
    assert sum(p.amount for p in result.pots) == result.chips_paid_in


def test_dead_money_from_a_folded_player_stays_in_the_main_pot():
    gs = GameState.new_hand(
        stacks=[100, 40, 20, 100],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in ("AcKc", "QcQd", "8s8d", "KsKh")],
        board=parse_cards(BOARD),
    )
    gs.apply(Action.raise_to(10))  # P3 (UTG) opens
    gs.apply(Action.call())  # P0 (BTN) calls 10
    gs.apply(Action.raise_to(40))  # P1 (SB) all-in
    gs.apply(Action.call())  # P2 (BB) all-in for 20
    gs.apply(Action.call())  # P3 calls 40
    assert gs.to_act == 0
    gs.apply(Action.fold())  # P0 folds, leaving 10 dead

    assert gs.is_complete
    result = gs.result
    assert [(p.amount, p.eligible) for p in result.pots] == [
        (70, (1, 2, 3)),
        (40, (1, 3)),
    ]
    assert result.chips_paid_in == 110
    assert sum(p.amount for p in result.pots) == 110
    assert sum(result.final_stacks) == 100 + 40 + 20 + 100


def test_six_max_hand_with_three_all_ins_and_two_folds_balances():
    gs = GameState.new_hand(
        stacks=[500, 30, 75, 120, 200, 60],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[
            parse_cards(h) for h in ("AcQc", "QsQh", "8s8d", "KsKh", "9c9d", "Jc Jd")
        ],
        board=parse_cards(BOARD),
    )
    # 6-max: P0 BTN, P1 SB, P2 BB, P3 UTG, P4 HJ, P5 CO
    assert gs.to_act == 3
    gs.apply(Action.raise_to(120))  # P3 all-in
    gs.apply(Action.fold())  # P4
    gs.apply(Action.call())  # P5 all-in for 60
    gs.apply(Action.fold())  # P0
    gs.apply(Action.call())  # P1 all-in for 30
    gs.apply(Action.call())  # P2 all-in for 75

    assert gs.is_complete
    result = gs.result
    # levels 30 / 60 / 75 / 120(uncalled above 75 -> returned)
    assert [(p.amount, p.eligible) for p in result.pots] == [
        (120, (1, 2, 3, 5)),
        (90, (2, 3, 5)),
        (30, (2, 3)),
    ]
    assert sum(p.amount for p in result.pots) == result.chips_paid_in == 240
    assert sum(result.final_stacks) == 500 + 30 + 75 + 120 + 200 + 60
    # P3 has kings and covers; nobody else can beat trip kings
    assert result.payouts == {3: 240}


def test_all_in_short_of_a_full_raise_does_not_reopen_the_betting():
    gs = GameState.new_hand(
        stacks=[100, 100, 26],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in ("AcKc", "QcQd", "8s8d")],
        board=parse_cards(BOARD),
    )
    # 3-handed: P0 BTN, P1 SB, P2 BB. Preflop action starts on the button.
    gs.apply(Action.raise_to(20))  # P0 opens
    gs.apply(Action.fold())  # P1 folds
    gs.apply(Action.raise_to(26))  # P2 all-in for less than a full raise
    assert gs.to_act == 0
    legal = gs.legal_actions()
    assert legal.can_call and legal.call_cost == 6
    assert not legal.can_raise, "a short all-in must not reopen the betting"
    gs.apply(Action.call())
    assert gs.is_complete
    assert sum(gs.result.final_stacks) == 226

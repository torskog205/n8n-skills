"""Game state machine: blinds, positions, streets, betting rounds, all-ins."""

from __future__ import annotations

import random

import pytest

from pokerbrain.cards import cards_to_str, parse_cards
from pokerbrain.state import (
    Action,
    ActionType,
    GameState,
    IllegalAction,
    Street,
    position_names,
)


def new_6max(stacks=None, button=0, **kwargs) -> GameState:
    return GameState.new_hand(
        stacks=stacks if stacks is not None else [100] * 6,
        button=button,
        sb=1,
        bb=2,
        seed=99,
        **kwargs,
    )


# --------------------------------------------------------------------------------------
# Setup, blinds and positions
# --------------------------------------------------------------------------------------


def test_blinds_are_posted_and_show_up_in_the_log():
    gs = new_6max()
    assert gs.players[1].street_committed == 1
    assert gs.players[2].street_committed == 2
    assert gs.players[1].stack == 99
    assert gs.players[2].stack == 98
    assert gs.pot == 3
    posts = [r for r in gs.log.actions if r.action in ("post_sb", "post_bb")]
    assert [(r.player_id, r.action, r.size) for r in posts] == [
        (1, "post_sb", 1),
        (2, "post_bb", 2),
    ]


def test_six_max_positions():
    assert position_names(6, button=0) == {
        0: "BTN",
        1: "SB",
        2: "BB",
        3: "UTG",
        4: "HJ",
        5: "CO",
    }
    assert position_names(6, button=3)[3] == "BTN"
    assert position_names(6, button=3)[4] == "SB"
    assert position_names(2, button=0) == {0: "BTN/SB", 1: "BB"}
    assert set(position_names(3, button=0).values()) == {"BTN", "SB", "BB"}


def test_preflop_action_starts_left_of_the_big_blind():
    assert new_6max().to_act == 3
    assert new_6max(button=4).to_act == 1  # BB is seat 0, UTG is seat 1


def test_postflop_action_starts_left_of_the_button():
    gs = new_6max()
    for _ in range(4):  # UTG, HJ, CO, BTN limp
        gs.apply(Action.call())
    gs.apply(Action.call())  # SB completes
    gs.apply(Action.check())  # BB checks its option
    assert gs.street is Street.FLOP
    assert gs.to_act == 1  # small blind acts first postflop


def test_heads_up_button_posts_the_small_blind_and_acts_first_preflop():
    gs = GameState.new_hand(stacks=[100, 100], button=0, sb=1, bb=2, seed=1)
    assert gs.players[0].street_committed == 1  # button is the small blind
    assert gs.players[1].street_committed == 2
    assert gs.to_act == 0
    gs.apply(Action.call())
    gs.apply(Action.check())
    assert gs.street is Street.FLOP
    assert gs.to_act == 1  # big blind acts first postflop


def test_short_stacks_post_what_they_can_and_are_all_in():
    gs = GameState.new_hand(stacks=[100, 1, 100], button=0, sb=1, bb=2, seed=1)
    assert gs.players[1].stack == 0
    assert gs.players[1].all_in


def test_new_hand_validates_its_inputs():
    with pytest.raises(ValueError):
        GameState.new_hand(stacks=[100], button=0, sb=1, bb=2)
    with pytest.raises(ValueError):
        GameState.new_hand(stacks=[100] * 7, button=0, sb=1, bb=2)
    with pytest.raises(ValueError):
        GameState.new_hand(stacks=[100, 100], button=5, sb=1, bb=2)
    with pytest.raises(ValueError):
        GameState.new_hand(stacks=[100, 100], button=0, sb=5, bb=2)
    with pytest.raises(ValueError):
        GameState.new_hand(stacks=[100, 0], button=0, sb=1, bb=2)


def test_hole_cards_and_board_can_be_scripted():
    gs = new_6max(
        hole_cards=[parse_cards(h) for h in ("AsKs", "2c2d", "7h8h", "QsQd", "Jc9c", "4s5s")],
        board=parse_cards("AhKh7c2s3d"),
    )
    assert cards_to_str(gs.players[0].hole) == "AsKs"
    while not gs.is_complete:
        gs.apply(Action.call() if gs.legal_actions().call_cost else Action.check())
    assert cards_to_str(gs.board) == "AhKh7c2s3d"


# --------------------------------------------------------------------------------------
# Betting mechanics
# --------------------------------------------------------------------------------------


def test_legal_actions_facing_the_big_blind():
    gs = new_6max()
    legal = gs.legal_actions()
    assert legal.can_fold and legal.can_call and legal.can_raise
    assert not legal.can_check
    assert legal.call_cost == 2
    assert legal.min_raise_to == 4  # a full raise is one big blind more
    assert legal.max_raise_to == 100


def test_min_raise_is_the_size_of_the_last_raise():
    gs = new_6max()
    gs.apply(Action.raise_to(7))  # raised by 5 over the big blind
    legal = gs.legal_actions()
    assert legal.min_raise_to == 12
    with pytest.raises(IllegalAction):
        gs.apply(Action.raise_to(11))
    gs.apply(Action.raise_to(12))
    assert gs.legal_actions().min_raise_to == 17


def test_a_bet_postflop_must_be_at_least_one_big_blind():
    gs = new_6max()
    for _ in range(5):
        gs.apply(Action.call())
    gs.apply(Action.check())
    assert gs.street is Street.FLOP
    legal = gs.legal_actions()
    assert legal.can_check and not legal.can_call
    assert legal.min_raise_to == 2
    with pytest.raises(IllegalAction):
        gs.apply(Action.bet(1))
    gs.apply(Action.bet(2))


def test_checking_is_illegal_when_facing_a_bet():
    gs = new_6max()
    with pytest.raises(IllegalAction):
        gs.apply(Action.check())


def test_betting_is_illegal_when_facing_a_bet():
    gs = new_6max()
    with pytest.raises(IllegalAction):
        gs.apply(Action.bet(10))


def test_raising_more_than_your_stack_is_illegal():
    gs = new_6max(stacks=[50] * 6)
    with pytest.raises(IllegalAction):
        gs.apply(Action.raise_to(51))


def test_the_big_blind_gets_an_option_to_raise_a_limped_pot():
    gs = new_6max()
    for _ in range(4):
        gs.apply(Action.call())  # UTG, HJ, CO, BTN limp
    gs.apply(Action.call())  # SB completes
    assert gs.to_act == 2  # big blind still has the option
    legal = gs.legal_actions()
    assert legal.can_check and legal.can_raise and not legal.can_call
    gs.apply(Action.raise_to(10))
    assert gs.street is Street.PREFLOP
    assert gs.to_act == 3


def test_the_hand_ends_when_everyone_folds_to_the_big_blind():
    gs = new_6max()
    for _ in range(5):
        gs.apply(Action.fold())
    assert gs.is_complete
    # the uncalled half of the big blind comes straight back, so the pot is 2
    assert gs.result.payouts == {2: 2}
    assert gs.result.refunds == {2: 1}
    assert gs.result.final_stacks == [100, 99, 101, 100, 100, 100]
    assert gs.result.went_to_showdown is False


def test_streets_advance_through_the_board():
    gs = new_6max()
    for _ in range(5):
        gs.apply(Action.call())
    gs.apply(Action.check())
    assert gs.street is Street.FLOP and len(gs.board) == 3
    for _ in range(6):
        gs.apply(Action.check())
    assert gs.street is Street.TURN and len(gs.board) == 4
    for _ in range(6):
        gs.apply(Action.check())
    assert gs.street is Street.RIVER and len(gs.board) == 5
    for _ in range(6):
        gs.apply(Action.check())
    assert gs.is_complete
    assert gs.result.went_to_showdown


def test_all_in_call_for_less_than_the_bet_is_allowed():
    gs = GameState.new_hand(stacks=[100, 100, 15], button=0, sb=1, bb=2, seed=5)
    gs.apply(Action.raise_to(40))  # BTN
    gs.apply(Action.fold())  # SB
    legal = gs.legal_actions()  # BB has 15 behind
    assert legal.can_call and legal.call_cost == 13
    assert legal.max_raise_to == 15
    gs.apply(Action.call())
    assert gs.players[2].all_in
    assert gs.is_complete


def test_action_stops_when_only_one_player_can_still_act():
    gs = GameState.new_hand(stacks=[100, 20, 20], button=0, sb=1, bb=2, seed=5)
    gs.apply(Action.raise_to(20))  # BTN shoves
    gs.apply(Action.call())  # SB all-in
    gs.apply(Action.call())  # BB all-in
    assert gs.is_complete
    assert len(gs.board) == 5


def test_a_covered_all_in_still_runs_the_board_out_without_further_betting():
    gs = GameState.new_hand(stacks=[100, 100, 10], button=0, sb=1, bb=2, seed=5)
    gs.apply(Action.call())  # BTN limps
    gs.apply(Action.call())  # SB completes
    gs.apply(Action.raise_to(10))  # BB shoves for 10
    gs.apply(Action.call())
    gs.apply(Action.call())
    assert gs.street is Street.FLOP
    assert gs.to_act == 1  # two players with chips behind still get to bet
    gs.apply(Action.check())
    gs.apply(Action.check())
    assert gs.street is Street.TURN


def test_you_cannot_act_after_the_hand_is_over():
    gs = new_6max()
    for _ in range(5):
        gs.apply(Action.fold())
    assert gs.to_act is None
    with pytest.raises(IllegalAction):
        gs.apply(Action.check())


def test_folding_when_you_could_check_is_legal_but_recorded():
    gs = new_6max()
    for _ in range(5):
        gs.apply(Action.call())
    gs.apply(Action.check())
    gs.apply(Action.fold())  # SB folds on the flop with no bet to face
    assert gs.players[1].folded
    assert gs.log.actions[-1].action == ActionType.FOLD.value


# --------------------------------------------------------------------------------------
# Invariants
# --------------------------------------------------------------------------------------


def random_hand(seed: int, num_players: int) -> GameState:
    rng = random.Random(seed)
    stacks = [rng.randint(2, 400) for _ in range(num_players)]
    gs = GameState.new_hand(stacks=stacks, button=rng.randrange(num_players), sb=1, bb=2, seed=seed)
    while not gs.is_complete:
        legal = gs.legal_actions()
        choices = []
        if legal.can_check:
            choices.append(Action.check())
        if legal.can_call:
            choices.append(Action.call())
        if legal.can_fold:
            choices.append(Action.fold())
        if legal.can_raise:
            size = rng.randint(legal.min_raise_to, legal.max_raise_to)
            choices.append(Action.bet(size) if legal.is_opening_bet else Action.raise_to(size))
        gs.apply(rng.choice(choices))
        gs.check_invariants()
    return gs


@pytest.mark.parametrize("num_players", [2, 3, 4, 5, 6])
def test_chips_are_conserved_over_many_random_hands(num_players):
    for seed in range(200):
        gs = random_hand(seed * 7 + num_players, num_players)
        result = gs.result
        assert sum(result.final_stacks) == sum(gs.starting_stacks)
        assert sum(p.amount for p in result.pots) == result.chips_paid_in
        assert sum(result.payouts.values()) == result.chips_paid_in
        assert all(stack >= 0 for stack in result.final_stacks)


@pytest.mark.parametrize("num_players", [2, 3, 4, 5, 6])
def test_random_hands_never_deal_a_card_twice(num_players):
    for seed in range(50):
        gs = random_hand(seed * 13 + 1, num_players)
        dealt = list(gs.board)
        for player in gs.players:
            dealt.extend(player.hole)
        assert len(set(dealt)) == len(dealt)

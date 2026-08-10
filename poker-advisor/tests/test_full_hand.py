"""Phase 1 acceptance: a full 6-max hand plays out programmatically and balances."""

from __future__ import annotations

import pytest

from pokerbrain.cards import parse_cards
from pokerbrain.evaluator import evaluate
from pokerbrain.handlog import HandLog, replay
from pokerbrain.runner import always_call_policy, play_hand, random_policy
from pokerbrain.state import Action, GameState, Street


def test_a_full_six_max_hand_plays_out_and_the_pot_balances():
    gs = GameState.new_hand(stacks=[100] * 6, button=0, sb=1, bb=2, seed=2024)
    play_hand(gs, random_policy(seed=7))

    assert gs.is_complete
    result = gs.result
    assert sum(result.final_stacks) == 600
    assert sum(p.amount for p in result.pots) == result.chips_paid_in
    assert sum(result.payouts.values()) == result.chips_paid_in
    assert HandLog.from_jsonl(gs.log.to_jsonl()) == gs.log
    assert replay(gs.log).result == result


def test_a_scripted_six_max_hand_reaches_showdown_with_the_right_winner():
    gs = GameState.new_hand(
        stacks=[100] * 6,
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in ("AsKs", "QcQd", "8s8d", "KhKd", "Jc9c", "4s5h")],
        board=parse_cards("Kc8c4h2s3d"),
    )
    for _ in range(4):  # UTG, HJ, CO, BTN
        gs.apply(Action.call())
    gs.apply(Action.call())  # SB
    gs.apply(Action.check())  # BB option

    assert gs.street is Street.FLOP
    for _ in range(6):
        gs.apply(Action.check())
    assert gs.street is Street.TURN
    for _ in range(6):
        gs.apply(Action.check())
    assert gs.street is Street.RIVER
    for _ in range(6):
        gs.apply(Action.check())

    assert gs.is_complete
    result = gs.result
    assert result.went_to_showdown
    # P3 has KhKd for trip kings on Kc8c4h2s3d
    assert result.payouts == {3: 12}
    assert result.showdown_ranks[3] == evaluate(parse_cards("KhKdKc8c4h2s3d"))
    assert result.final_stacks == [98, 98, 98, 110, 98, 98]
    assert sum(result.final_stacks) == 600


def test_a_split_pot_hands_the_odd_chip_to_the_first_seat_left_of_the_button():
    """The board plays for both players and the pot is odd, so one chip is left over."""
    gs = GameState.new_hand(
        stacks=[100, 100, 100],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in ("2c3c", "4d5d", "2h3h")],
        board=parse_cards("AhKdQcJs9h"),
    )
    gs.apply(Action.call())  # P0 on the button limps
    gs.apply(Action.fold())  # P1 in the small blind folds, leaving 1 dead
    gs.apply(Action.check())  # P2 in the big blind checks its option
    for _ in range(6):  # three streets, two players, all checks
        gs.apply(Action.check())

    result = gs.result
    assert result.went_to_showdown
    assert result.showdown_ranks[0] == result.showdown_ranks[2]  # the board plays
    # pot is 1 + 2 + 2 = 5; P2 is nearer the button's left than P0, so takes the odd chip
    assert [(p.amount, p.eligible) for p in result.pots] == [(5, (0, 2))]
    assert result.payouts == {0: 2, 2: 3}
    assert result.final_stacks == [100, 99, 101]
    assert sum(result.final_stacks) == 300


@pytest.mark.parametrize("num_players", [2, 3, 4, 5, 6])
def test_many_hands_at_a_table_conserve_chips(num_players):
    """Play a session: winners' chips carry over, the table total never moves."""
    stacks = [100] * num_players
    button = 0
    total = sum(stacks)
    for hand_no in range(200):
        playable = [i for i, s in enumerate(stacks) if s > 0]
        if len(playable) < 2:
            break
        seats = {seat: stacks[seat] for seat in playable}
        gs = GameState.new_hand(
            stacks=[seats[s] for s in playable],
            button=hand_no % len(playable),
            sb=1,
            bb=2,
            seed=hand_no * 31 + num_players,
        )
        play_hand(gs, random_policy(seed=hand_no))
        for local_idx, seat in enumerate(playable):
            stacks[seat] = gs.result.final_stacks[local_idx]
        assert sum(stacks) == total
        button = (button + 1) % num_players
    assert button >= 0


def test_always_call_policy_reaches_showdown():
    gs = GameState.new_hand(stacks=[50] * 6, button=2, sb=1, bb=2, seed=5)
    play_hand(gs, always_call_policy)
    assert gs.result.went_to_showdown
    assert len(gs.board) == 5
    assert sum(gs.result.final_stacks) == 300

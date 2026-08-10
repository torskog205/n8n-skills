"""Hand serialisation: the (player_id, street, action, size, pot_before, stack_before,
board) tuple, its JSONL form, and round-tripping it back through the engine."""

from __future__ import annotations

import json

import pytest

from pokerbrain.cards import parse_cards
from pokerbrain.handlog import HandLog, read_jsonl, replay, write_jsonl
from pokerbrain.state import Action, GameState

HOLE = ("AsKs", "QcQd", "8s8d", "KhKd", "Jc9c", "4s5h")
BOARD = "Kc8c4h2s3d"


def scripted_hand() -> GameState:
    gs = GameState.new_hand(
        stacks=[100, 120, 80, 200, 60, 100],
        button=0,
        sb=1,
        bb=2,
        hole_cards=[parse_cards(h) for h in HOLE],
        board=parse_cards(BOARD),
        hand_id="test-0001",
    )
    gs.apply(Action.raise_to(6))  # P3 UTG
    gs.apply(Action.fold())  # P4 HJ
    gs.apply(Action.call())  # P5 CO
    gs.apply(Action.fold())  # P0 BTN
    gs.apply(Action.fold())  # P1 SB
    gs.apply(Action.call())  # P2 BB
    # flop
    gs.apply(Action.check())  # P2
    gs.apply(Action.bet(10))  # P3
    gs.apply(Action.fold())  # P5
    gs.apply(Action.call())  # P2
    # turn
    gs.apply(Action.check())
    gs.apply(Action.check())
    # river
    gs.apply(Action.check())
    gs.apply(Action.bet(25))
    gs.apply(Action.call())
    return gs


def test_records_are_the_seven_tuple_from_the_plan():
    gs = scripted_hand()
    tuples = gs.log.to_tuples()
    assert all(len(t) == 7 for t in tuples)
    assert tuples[0] == (1, "preflop", "post_sb", 1, 0, 120, "")
    assert tuples[1] == (2, "preflop", "post_bb", 2, 1, 80, "")
    assert tuples[2] == (3, "preflop", "raise", 6, 3, 200, "")
    # first flop action: pot is 6 + 6 + 6 plus the small blind's dead chip, board is out
    first_flop = next(t for t in tuples if t[1] == "flop")
    assert first_flop == (2, "flop", "check", 0, 19, 74, "Kc8c4h")
    first_river = next(t for t in tuples if t[1] == "river")
    assert first_river[6] == BOARD


def test_stack_before_and_pot_before_track_the_hand():
    gs = scripted_hand()
    for record in gs.log.actions:
        assert record.stack_before >= record.size >= 0
    pots = [r.pot_before for r in gs.log.actions]
    assert pots == sorted(pots), "pot_before never goes down during a hand"
    total_paid = sum(r.size for r in gs.log.actions)
    result = gs.result
    assert total_paid == result.chips_paid_in + sum(result.refunds.values())


def test_hand_log_round_trips_through_jsonl():
    log = scripted_hand().log
    text = log.to_jsonl()
    assert all(json.loads(line) for line in text.splitlines())
    assert HandLog.from_jsonl(text) == log


def test_jsonl_lines_are_typed_and_ordered():
    log = scripted_hand().log
    kinds = [json.loads(line)["t"] for line in log.to_jsonl().splitlines()]
    assert kinds[0] == "meta"
    assert kinds[-1] == "result"
    assert set(kinds[1:-1]) == {"action"}


def test_many_hands_round_trip_through_a_file(tmp_path):
    logs = []
    for seed in range(20):
        gs = GameState.new_hand(stacks=[100] * 6, button=seed % 6, sb=1, bb=2, seed=seed)
        while not gs.is_complete:
            legal = gs.legal_actions()
            gs.apply(Action.call() if legal.can_call else Action.check())
        logs.append(gs.log)

    path = tmp_path / "hands.jsonl"
    write_jsonl(path, logs)
    assert read_jsonl(path) == logs


def test_replaying_a_log_reproduces_the_hand_exactly():
    original = scripted_hand()
    replayed = replay(original.log)
    assert replayed.log == original.log
    assert replayed.result == original.result
    assert replayed.board == original.board


@pytest.mark.parametrize("seed", range(60))
def test_random_hands_replay_identically(seed):
    import random

    rng = random.Random(seed)
    num_players = rng.randint(2, 6)
    gs = GameState.new_hand(
        stacks=[rng.randint(5, 300) for _ in range(num_players)],
        button=rng.randrange(num_players),
        sb=1,
        bb=2,
        seed=seed,
    )
    while not gs.is_complete:
        legal = gs.legal_actions()
        options = []
        if legal.can_check:
            options.append(Action.check())
        if legal.can_call:
            options.append(Action.call())
        if legal.can_fold:
            options.append(Action.fold())
        if legal.can_raise:
            to = rng.randint(legal.min_raise_to, legal.max_raise_to)
            options.append(Action.bet(to) if legal.is_opening_bet else Action.raise_to(to))
        gs.apply(rng.choice(options))

    log = gs.log
    assert HandLog.from_jsonl(log.to_jsonl()) == log
    assert replay(log).log == log


def test_replay_rejects_a_tampered_log():
    log = scripted_hand().log
    broken = HandLog.from_jsonl(log.to_jsonl())
    broken.actions[2].size += 1
    with pytest.raises(ValueError):
        replay(broken)

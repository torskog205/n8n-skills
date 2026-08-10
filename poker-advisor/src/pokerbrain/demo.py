"""Deal and play out a 6-max hand, printing a readable transcript.

python -m pokerbrain.demo --seed 42 --jsonl hands.jsonl
"""

from __future__ import annotations

import argparse

from pokerbrain.cards import cards_to_str
from pokerbrain.evaluator import best_five, describe
from pokerbrain.handlog import write_jsonl
from pokerbrain.runner import play_hand, random_policy
from pokerbrain.state import GameState


def transcript(state: GameState) -> str:
    positions = state.positions()
    lines = [f"hand {state.log.meta.hand_id or '(unnamed)'} - {state.num_players}-max"]
    for player in state.players:
        lines.append(
            f"  seat {player.pid} {positions[player.pid]:>6}  "
            f"{state.starting_stacks[player.pid]:>5} chips  {cards_to_str(player.hole)}"
        )

    street = None
    for record in state.log.actions:
        if record.street != street:
            street = record.street
            board = record.board or "-"
            lines.append(f"\n  -- {street} ({board})")
        detail = f" {record.size}" if record.size else ""
        lines.append(
            f"     p{record.player_id} {record.action}{detail}"
            f"   [pot {record.pot_before} -> {record.pot_before + record.size}]"
        )

    result = state.result
    assert result is not None
    lines.append("")
    for pot in result.pots:
        who = ", ".join(f"p{p}" for p in pot.eligible)
        lines.append(f"  pot {pot.amount} contested by {who}")
    if result.went_to_showdown:
        for pid, rank in sorted(result.showdown_ranks.items()):
            hole = state.players[pid].hole
            five = cards_to_str(best_five([*hole, *state.board]))
            lines.append(f"  p{pid} shows {cards_to_str(hole)}: {describe(rank)} ({five})")
    for pid, amount in sorted(result.refunds.items()):
        lines.append(f"  p{pid} gets back {amount} (uncalled)")
    for pid, amount in sorted(result.payouts.items()):
        lines.append(f"  p{pid} wins {amount}")
    lines.append(
        f"  final stacks {result.final_stacks} "
        f"(paid in {result.chips_paid_in}, seated {sum(state.starting_stacks)})"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--players", type=int, default=6)
    parser.add_argument("--stack", type=int, default=100)
    parser.add_argument("--hands", type=int, default=1)
    parser.add_argument("--jsonl", help="write the hands to this file")
    args = parser.parse_args(argv)

    logs = []
    for index in range(args.hands):
        seed = args.seed + index
        state = GameState.new_hand(
            stacks=[args.stack] * args.players,
            button=index % args.players,
            sb=1,
            bb=2,
            seed=seed,
            hand_id=f"demo-{seed}",
        )
        play_hand(state, random_policy(seed=seed))
        state.check_invariants()
        logs.append(state.log)
        print(transcript(state))
        print()

    if args.jsonl:
        write_jsonl(args.jsonl, logs)
        print(f"wrote {len(logs)} hand(s) to {args.jsonl}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

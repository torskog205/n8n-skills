"""Hand serialisation.

The atomic unit of this whole project is one action:

    (player_id, street, action, size, pot_before, stack_before, board)

A hand is an ordered list of those, wrapped in a little metadata (who sat down,
with how much, holding what) and a result. Everything downstream - the opponent
model, the replayer, the simulator's output - reads this format.

On disk it is JSONL, one JSON object per line, each tagged with ``t``:

    {"t": "meta", ...}
    {"t": "action", "player_id": 3, "street": "preflop", ...}
    ...
    {"t": "result", ...}

``size`` is the number of chips the action *added* to the pot, so
``stack_after == stack_before - size`` always holds and the pot is the running
sum of sizes minus any uncalled bet returned at the end of a street.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from pokerbrain.pots import Pot

__all__ = [
    "ActionRecord",
    "HandLog",
    "HandMeta",
    "HandResult",
    "read_jsonl",
    "replay",
    "write_jsonl",
]

ActionTuple = tuple[int, str, str, int, int, int, str]


@dataclass
class ActionRecord:
    """One row of the hand history: the tuple the whole project is built on."""

    player_id: int
    street: str
    action: str
    size: int
    pot_before: int
    stack_before: int
    board: str

    def to_tuple(self) -> ActionTuple:
        return (
            self.player_id,
            self.street,
            self.action,
            self.size,
            self.pot_before,
            self.stack_before,
            self.board,
        )

    def to_dict(self) -> dict[str, object]:
        return {"t": "action", **self.__dict__}

    @classmethod
    def from_dict(cls, data: dict) -> ActionRecord:
        return cls(**{k: v for k, v in data.items() if k != "t"})


@dataclass
class HandMeta:
    hand_id: str
    num_players: int
    button: int
    sb: int
    bb: int
    starting_stacks: list[int]
    hole_cards: list[str]
    board: str
    seed: int | None = None

    def to_dict(self) -> dict[str, object]:
        return {"t": "meta", **self.__dict__}

    @classmethod
    def from_dict(cls, data: dict) -> HandMeta:
        return cls(**{k: v for k, v in data.items() if k != "t"})


@dataclass
class HandResult:
    pots: list[Pot]
    payouts: dict[int, int]
    refunds: dict[int, int]
    final_stacks: list[int]
    went_to_showdown: bool
    showdown_ranks: dict[int, int]
    chips_paid_in: int

    def to_dict(self) -> dict[str, object]:
        return {
            "t": "result",
            "pots": [pot.as_dict() for pot in self.pots],
            "payouts": {str(k): v for k, v in self.payouts.items()},
            "refunds": {str(k): v for k, v in self.refunds.items()},
            "final_stacks": list(self.final_stacks),
            "went_to_showdown": self.went_to_showdown,
            "showdown_ranks": {str(k): v for k, v in self.showdown_ranks.items()},
            "chips_paid_in": self.chips_paid_in,
        }

    @classmethod
    def from_dict(cls, data: dict) -> HandResult:
        return cls(
            pots=[Pot(p["amount"], tuple(p["eligible"])) for p in data["pots"]],
            payouts={int(k): v for k, v in data["payouts"].items()},
            refunds={int(k): v for k, v in data["refunds"].items()},
            final_stacks=list(data["final_stacks"]),
            went_to_showdown=data["went_to_showdown"],
            showdown_ranks={int(k): v for k, v in data["showdown_ranks"].items()},
            chips_paid_in=data["chips_paid_in"],
        )


@dataclass
class HandLog:
    meta: HandMeta
    actions: list[ActionRecord] = field(default_factory=list)
    result: HandResult | None = None

    def to_tuples(self) -> list[ActionTuple]:
        """The hand as the plain 7-tuples from the build plan."""
        return [record.to_tuple() for record in self.actions]

    def to_jsonl(self) -> str:
        lines = [json.dumps(self.meta.to_dict(), sort_keys=True)]
        lines += [json.dumps(record.to_dict(), sort_keys=True) for record in self.actions]
        if self.result is not None:
            lines.append(json.dumps(self.result.to_dict(), sort_keys=True))
        return "\n".join(lines)

    @classmethod
    def from_jsonl(cls, text: str) -> HandLog:
        return cls.from_lines(line for line in text.splitlines() if line.strip())

    @classmethod
    def from_lines(cls, lines: Iterable[str]) -> HandLog:
        meta: HandMeta | None = None
        actions: list[ActionRecord] = []
        result: HandResult | None = None
        for line in lines:
            data = json.loads(line)
            kind = data.get("t")
            if kind == "meta":
                if meta is not None:
                    raise ValueError("more than one meta record in a single hand")
                meta = HandMeta.from_dict(data)
            elif kind == "action":
                actions.append(ActionRecord.from_dict(data))
            elif kind == "result":
                result = HandResult.from_dict(data)
            else:
                raise ValueError(f"unknown record type: {kind!r}")
        if meta is None:
            raise ValueError("hand log has no meta record")
        return cls(meta=meta, actions=actions, result=result)


def write_jsonl(path: str | Path, hands: Iterable[HandLog]) -> None:
    """Append-friendly writer: every hand is a block of lines, meta first."""
    with Path(path).open("w", encoding="utf-8") as handle:
        for hand in hands:
            handle.write(hand.to_jsonl())
            handle.write("\n")


def read_jsonl(path: str | Path) -> list[HandLog]:
    """Read a file of hands back. A new meta record starts a new hand."""
    hands: list[HandLog] = []
    current: list[str] = []
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            if json.loads(line).get("t") == "meta" and current:
                hands.append(HandLog.from_lines(current))
                current = []
            current.append(line)
    if current:
        hands.append(HandLog.from_lines(current))
    return hands


def replay(log: HandLog):
    """Re-run a logged hand through the engine and check it comes out the same.

    Returns the replayed :class:`~pokerbrain.state.GameState`. Raises ``ValueError``
    if the log does not reproduce itself, which makes this a strong round-trip
    test: the actions, the sizes, the pot at every step and the final result all
    have to line up.
    """
    from pokerbrain.cards import parse_cards
    from pokerbrain.state import ActionType, GameState

    meta = log.meta
    state = GameState.new_hand(
        stacks=list(meta.starting_stacks),
        button=meta.button,
        sb=meta.sb,
        bb=meta.bb,
        hole_cards=[parse_cards(h) for h in meta.hole_cards],
        board=parse_cards(meta.board) if meta.board else None,
        hand_id=meta.hand_id,
        seed=meta.seed,
    )

    blinds = {ActionType.POST_SB.value, ActionType.POST_BB.value}
    for record in log.actions:
        if record.action in blinds:
            continue  # posted automatically when the hand was created
        if state.is_complete:
            raise ValueError("log has actions after the hand ended")
        if state.to_act != record.player_id:
            raise ValueError(
                f"log expects player {record.player_id} to act, engine says {state.to_act}"
            )
        player = state.players[record.player_id]
        action = _action_from_record(record, player.street_committed)
        state.apply(action)

    if state.log.actions != log.actions:
        raise ValueError("replayed actions do not match the log")
    if log.result is not None and state.result != log.result:
        raise ValueError("replayed result does not match the log")
    return state


def _action_from_record(record: ActionRecord, street_committed: int):
    from pokerbrain.state import Action, ActionType

    match record.action:
        case ActionType.FOLD.value:
            return Action.fold()
        case ActionType.CHECK.value:
            return Action.check()
        case ActionType.CALL.value:
            return Action.call()
        case ActionType.BET.value:
            return Action.bet(street_committed + record.size)
        case ActionType.RAISE.value:
            return Action.raise_to(street_committed + record.size)
        case _:
            raise ValueError(f"cannot replay action {record.action!r}")

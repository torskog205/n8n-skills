"""Main pot and side pots.

Contributions are layered at every distinct all-in level. A player who folded
still pays into every layer they contributed to, they are just not eligible to
win it. Adjacent layers with the same eligible set are merged, which is only
cosmetic but makes hand histories readable.

The invariant these functions exist to protect: the layers always sum to the
chips paid in, and awarding them always pays out exactly that much.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass

__all__ = ["Pot", "award_pots", "build_pots"]


@dataclass(frozen=True)
class Pot:
    amount: int
    eligible: tuple[int, ...]

    def as_dict(self) -> dict[str, object]:
        return {"amount": self.amount, "eligible": list(self.eligible)}


def build_pots(contributions: Mapping[int, int], folded: Collection[int]) -> list[Pot]:
    """Split total per-player contributions into a main pot and side pots."""
    for player, amount in contributions.items():
        if amount < 0:
            raise ValueError(f"negative contribution from player {player}")

    folded = set(folded)
    levels = sorted({amount for amount in contributions.values() if amount > 0})
    pots: list[Pot] = []
    previous = 0
    for level in levels:
        step = level - previous
        contributors = [p for p, amount in contributions.items() if amount >= level]
        eligible = tuple(sorted(p for p in contributors if p not in folded))
        amount = step * len(contributors)
        if pots and pots[-1].eligible == eligible:
            pots[-1] = Pot(pots[-1].amount + amount, eligible)
        elif not eligible and pots:
            # Dead money above every live player's contribution: it can only be
            # won by the layer below, so fold it in there.
            pots[-1] = Pot(pots[-1].amount + amount, pots[-1].eligible)
        else:
            pots.append(Pot(amount, eligible))
        previous = level

    if pots and not pots[0].eligible:  # pragma: no cover - defensive
        raise ValueError("no player is eligible to win the pot")
    return pots


def award_pots(
    pots: Sequence[Pot],
    hand_ranks: Mapping[int, int],
    odd_chip_order: Sequence[int],
) -> dict[int, int]:
    """Hand each pot to its best eligible hand, splitting ties.

    ``odd_chip_order`` breaks up an indivisible remainder: chips go one at a time
    to the winners in that order, which at a real table is the first seat left of
    the button.
    """
    payouts: dict[int, int] = {}
    priority = {player: index for index, player in enumerate(odd_chip_order)}

    for pot in pots:
        if not pot.eligible:  # pragma: no cover - build_pots never emits these
            raise ValueError("cannot award a pot with no eligible players")
        if len(pot.eligible) == 1:
            winners = list(pot.eligible)
        else:
            missing = [p for p in pot.eligible if p not in hand_ranks]
            if missing:
                raise ValueError(f"no hand rank for eligible player(s) {missing}")
            best = max(hand_ranks[p] for p in pot.eligible)
            winners = [p for p in pot.eligible if hand_ranks[p] == best]

        share, remainder = divmod(pot.amount, len(winners))
        for player in winners:
            payouts[player] = payouts.get(player, 0) + share
        for player in sorted(winners, key=lambda p: priority.get(p, len(priority)))[:remainder]:
            payouts[player] += 1

    return {player: amount for player, amount in payouts.items() if amount}

"""Playing a hand out programmatically.

A *policy* is any callable that takes a :class:`~pokerbrain.state.GameState` and
returns the :class:`~pokerbrain.state.Action` for the player to act. Phase 4 will
replace these with parameterised bot archetypes; for now they exist so a hand can
be dealt and played to completion without a human in the loop.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from pokerbrain.state import Action, GameState

__all__ = ["Policy", "always_call_policy", "play_hand", "random_policy"]

Policy = Callable[[GameState], Action]


def play_hand(state: GameState, policy: Policy, max_actions: int = 1000) -> GameState:
    """Run a hand to completion, asking ``policy`` for every decision."""
    actions = 0
    while not state.is_complete:
        state.apply(policy(state))
        state.check_invariants()
        actions += 1
        if actions > max_actions:  # pragma: no cover - runaway guard
            raise RuntimeError("hand did not terminate")
    return state


def always_call_policy(state: GameState) -> Action:
    """Call anything, check when there is nothing to call. Reaches showdown."""
    legal = state.legal_actions()
    return Action.call() if legal.can_call else Action.check()


def random_policy(seed: int | None = None, aggression: float = 0.25) -> Policy:
    """A uniformly silly policy, useful for shaking out the state machine."""
    rng = random.Random(seed)

    def policy(state: GameState) -> Action:
        legal = state.legal_actions()
        if legal.can_raise and rng.random() < aggression:
            to = rng.randint(legal.min_raise_to, legal.max_raise_to)
            return Action.bet(to) if legal.is_opening_bet else Action.raise_to(to)
        if legal.can_check:
            return Action.check()
        if legal.can_call and rng.random() < 0.7:
            return Action.call()
        return Action.fold()

    return policy

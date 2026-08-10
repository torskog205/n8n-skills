"""The 6-max no-limit Hold'em state machine.

Handles blinds, positions, streets, betting rounds, all-ins and side pots for two
to six players. Every action goes through :meth:`GameState.apply`, which
validates it, moves the chips, appends a row to the hand log and works out who
acts next.

Chip accounting, in one place so it can be reasoned about:

* ``player.street_committed`` - chips put in on the current street
* ``player.total_committed`` - chips put in during the whole hand
* an uncalled bet is returned at the end of the street it was made on
* at showdown the total commitments are layered into a main pot and side pots

which gives the invariant the tests lean on: stacks plus committed chips equal
the stacks everyone sat down with, at every single point in the hand.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import IntEnum, StrEnum

from pokerbrain.cards import Deck, cards_to_str
from pokerbrain.evaluator import evaluate
from pokerbrain.handlog import ActionRecord, HandLog, HandMeta, HandResult
from pokerbrain.pots import award_pots, build_pots

__all__ = [
    "MAX_PLAYERS",
    "MIN_PLAYERS",
    "Action",
    "ActionType",
    "GameState",
    "IllegalAction",
    "LegalActions",
    "PlayerState",
    "Street",
    "position_names",
]

MIN_PLAYERS = 2
MAX_PLAYERS = 6


class Street(IntEnum):
    PREFLOP = 0
    FLOP = 1
    TURN = 2
    RIVER = 3

    @property
    def label(self) -> str:
        return self.name.lower()


#: How many board cards are face up on each street.
BOARD_SIZE = {Street.PREFLOP: 0, Street.FLOP: 3, Street.TURN: 4, Street.RIVER: 5}


class ActionType(StrEnum):
    POST_SB = "post_sb"
    POST_BB = "post_bb"
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"


class IllegalAction(ValueError):
    """Raised when an action is not available to the player to act."""


@dataclass(frozen=True)
class Action:
    """A player decision. ``to_amount`` is the player's total street commitment
    *after* a bet or raise - i.e. "raise to 12", not "raise by 12"."""

    type: ActionType
    to_amount: int = 0

    @classmethod
    def fold(cls) -> Action:
        return cls(ActionType.FOLD)

    @classmethod
    def check(cls) -> Action:
        return cls(ActionType.CHECK)

    @classmethod
    def call(cls) -> Action:
        return cls(ActionType.CALL)

    @classmethod
    def bet(cls, to_amount: int) -> Action:
        return cls(ActionType.BET, to_amount)

    @classmethod
    def raise_to(cls, to_amount: int) -> Action:
        return cls(ActionType.RAISE, to_amount)

    def __str__(self) -> str:
        if self.type in (ActionType.BET, ActionType.RAISE):
            return f"{self.type.value} to {self.to_amount}"
        return self.type.value


@dataclass(frozen=True)
class LegalActions:
    """What the player to act may do right now."""

    can_fold: bool
    can_check: bool
    can_call: bool
    can_raise: bool
    call_cost: int
    min_raise_to: int
    max_raise_to: int
    is_opening_bet: bool

    @property
    def types(self) -> list[ActionType]:
        out = []
        if self.can_fold:
            out.append(ActionType.FOLD)
        if self.can_check:
            out.append(ActionType.CHECK)
        if self.can_call:
            out.append(ActionType.CALL)
        if self.can_raise:
            out.append(ActionType.BET if self.is_opening_bet else ActionType.RAISE)
        return out


@dataclass
class PlayerState:
    pid: int
    stack: int
    hole: tuple[int, ...] = ()
    folded: bool = False
    all_in: bool = False
    street_committed: int = 0
    total_committed: int = 0
    has_acted: bool = False
    can_reopen: bool = True

    @property
    def in_hand(self) -> bool:
        return not self.folded


_POSITIONS = {
    2: ["BTN/SB", "BB"],
    3: ["BTN", "SB", "BB"],
    4: ["BTN", "SB", "BB", "UTG"],
    5: ["BTN", "SB", "BB", "UTG", "CO"],
    6: ["BTN", "SB", "BB", "UTG", "HJ", "CO"],
}


def position_names(num_players: int, button: int) -> dict[int, str]:
    """Seat -> position name, e.g. ``{0: 'BTN', 1: 'SB', ...}``."""
    if num_players not in _POSITIONS:
        raise ValueError(f"no position names for {num_players} players")
    names = _POSITIONS[num_players]
    return {(button + offset) % num_players: name for offset, name in enumerate(names)}


class GameState:
    """A single hand of no-limit Hold'em."""

    def __init__(
        self,
        players: list[PlayerState],
        button: int,
        sb: int,
        bb: int,
        deck: Deck,
        full_board: Sequence[int],
        hand_id: str = "",
        seed: int | None = None,
    ) -> None:
        self.players = players
        self.button = button
        self.sb = sb
        self.bb = bb
        self.deck = deck
        self.starting_stacks = [p.stack for p in players]
        self._full_board = list(full_board)
        self.street = Street.PREFLOP
        self.current_bet = 0
        self.last_raise_size = bb
        self.to_act: int | None = None
        self.is_complete = False
        self.result: HandResult | None = None
        self.refunds: dict[int, int] = {}
        self.log = HandLog(
            meta=HandMeta(
                hand_id=hand_id,
                num_players=len(players),
                button=button,
                sb=sb,
                bb=bb,
                starting_stacks=list(self.starting_stacks),
                hole_cards=[cards_to_str(p.hole) for p in players],
                board=cards_to_str(full_board),
                seed=seed,
            )
        )

    # ---------------------------------------------------------------- construction

    @classmethod
    def new_hand(
        cls,
        stacks: Sequence[int],
        button: int = 0,
        sb: int = 1,
        bb: int = 2,
        hole_cards: Sequence[Sequence[int]] | None = None,
        board: Sequence[int] | None = None,
        seed: int | None = None,
        deck: Deck | None = None,
        hand_id: str = "",
    ) -> GameState:
        """Seat everyone, deal, and post the blinds."""
        num_players = len(stacks)
        if not MIN_PLAYERS <= num_players <= MAX_PLAYERS:
            raise ValueError(f"need {MIN_PLAYERS} to {MAX_PLAYERS} players, got {num_players}")
        if not 0 <= button < num_players:
            raise ValueError(f"button seat out of range: {button}")
        if sb <= 0 or bb <= 0 or sb > bb:
            raise ValueError(f"bad blinds: sb={sb} bb={bb}")
        if any(stack <= 0 for stack in stacks):
            raise ValueError("every player needs a positive stack")

        deck = deck or Deck(seed=seed)
        known: list[int] = []
        if hole_cards is not None:
            if len(hole_cards) != num_players:
                raise ValueError("hole_cards must have one entry per player")
            for hand in hole_cards:
                if len(hand) != 2:
                    raise ValueError("every player gets exactly two hole cards")
                known.extend(hand)
        if board is not None:
            if len(board) != 5:
                raise ValueError("a scripted board must have exactly five cards")
            known.extend(board)
        if len(set(known)) != len(known):
            raise ValueError("scripted cards contain duplicates")
        if known:
            deck.remove(known)

        players = []
        for pid in range(num_players):
            hand = tuple(hole_cards[pid]) if hole_cards is not None else tuple(deck.deal(2))
            players.append(PlayerState(pid=pid, stack=stacks[pid], hole=hand))
        full_board = list(board) if board is not None else deck.deal(5)

        state = cls(
            players=players,
            button=button,
            sb=sb,
            bb=bb,
            deck=deck,
            full_board=full_board,
            hand_id=hand_id,
            seed=seed,
        )
        state._post_blinds()
        return state

    # ---------------------------------------------------------------- basic views

    @property
    def num_players(self) -> int:
        return len(self.players)

    @property
    def board(self) -> list[int]:
        """The board as far as it has been revealed."""
        return self._full_board[: BOARD_SIZE[self.street]]

    @property
    def pot(self) -> int:
        """Chips in the middle, including the current street's bets."""
        return sum(p.total_committed for p in self.players)

    @property
    def sb_seat(self) -> int:
        return self.button if self.num_players == 2 else (self.button + 1) % self.num_players

    @property
    def bb_seat(self) -> int:
        return (self.sb_seat + 1) % self.num_players

    def positions(self) -> dict[int, str]:
        return position_names(self.num_players, self.button)

    def active_players(self) -> list[PlayerState]:
        return [p for p in self.players if not p.folded]

    def players_with_chips(self) -> list[PlayerState]:
        return [p for p in self.players if not p.folded and not p.all_in]

    # ---------------------------------------------------------------- blinds

    def _post_blinds(self) -> None:
        self._post(self.players[self.sb_seat], self.sb, ActionType.POST_SB)
        self._post(self.players[self.bb_seat], self.bb, ActionType.POST_BB)
        # The bet to everyone else is a full big blind even if the big blind
        # could not cover it; the shortfall becomes a side pot.
        self.current_bet = max(self.bb, max(p.street_committed for p in self.players))
        self.last_raise_size = self.bb
        for player in self.players:
            player.has_acted = False
        self.to_act = self._next_actor(from_seat=self.bb_seat)
        if self.to_act is None:
            self._advance()

    def _post(self, player: PlayerState, amount: int, action_type: ActionType) -> None:
        paid = min(amount, player.stack)
        self._record(player, action_type, paid)
        self._commit(player, paid)

    # ---------------------------------------------------------------- legality

    def legal_actions(self) -> LegalActions:
        if self.to_act is None:
            raise IllegalAction("the hand is over; nobody is to act")
        player = self.players[self.to_act]
        to_call = self.current_bet - player.street_committed
        call_cost = min(to_call, player.stack)
        max_raise_to = player.street_committed + player.stack
        opponents_with_chips = [p for p in self.players_with_chips() if p is not player]

        can_raise = (
            bool(opponents_with_chips) and player.can_reopen and max_raise_to > self.current_bet
        )
        full_raise_to = self.current_bet + self.last_raise_size
        min_raise_to = min(full_raise_to, max_raise_to) if can_raise else 0

        return LegalActions(
            can_fold=True,
            can_check=to_call <= 0,
            can_call=to_call > 0,
            can_raise=can_raise,
            call_cost=max(call_cost, 0),
            min_raise_to=min_raise_to,
            max_raise_to=max_raise_to,
            is_opening_bet=self.current_bet == 0,
        )

    # ---------------------------------------------------------------- acting

    def apply(self, action: Action) -> GameState:
        """Apply an action for the player to act. Raises :class:`IllegalAction`."""
        if self.is_complete or self.to_act is None:
            raise IllegalAction("the hand is over")
        player = self.players[self.to_act]
        legal = self.legal_actions()

        match action.type:
            case ActionType.FOLD:
                player.folded = True
                size = 0
            case ActionType.CHECK:
                if not legal.can_check:
                    raise IllegalAction(f"cannot check facing a bet of {self.current_bet}")
                size = 0
            case ActionType.CALL:
                if not legal.can_call:
                    raise IllegalAction("there is nothing to call")
                size = legal.call_cost
            case ActionType.BET | ActionType.RAISE:
                size = self._validate_aggression(action, legal)
            case _:
                raise IllegalAction(f"players cannot {action.type.value}")

        self._record(player, action.type, size)
        if size:
            self._commit(player, size)
        if action.type in (ActionType.BET, ActionType.RAISE):
            self._register_aggression(player, action.to_amount)
        player.has_acted = True

        self._advance()
        return self

    def _validate_aggression(self, action: Action, legal: LegalActions) -> int:
        player = self.players[self.to_act]  # type: ignore[index]
        wanted = ActionType.BET if legal.is_opening_bet else ActionType.RAISE
        if action.type is not wanted:
            raise IllegalAction(f"cannot {action.type.value} here; the action is {wanted.value}")
        if not legal.can_raise:
            raise IllegalAction("raising is not available")
        if action.to_amount > legal.max_raise_to:
            raise IllegalAction(
                f"{action.type.value} to {action.to_amount} is more than the "
                f"{legal.max_raise_to} available"
            )
        if action.to_amount < legal.min_raise_to:
            raise IllegalAction(
                f"{action.type.value} to {action.to_amount} is below the minimum of "
                f"{legal.min_raise_to}"
            )
        return action.to_amount - player.street_committed

    def _register_aggression(self, player: PlayerState, to_amount: int) -> None:
        increment = to_amount - self.current_bet
        self.current_bet = to_amount
        others = [p for p in self.players_with_chips() if p is not player]
        if increment >= self.last_raise_size:
            self.last_raise_size = increment
            for other in others:
                other.can_reopen = True
        else:
            # An all-in for less than a full raise does not reopen the betting
            # for players who have already acted.
            for other in others:
                if other.has_acted:
                    other.can_reopen = False

    def _commit(self, player: PlayerState, amount: int) -> None:
        if amount < 0 or amount > player.stack:
            raise IllegalAction(f"cannot commit {amount} from a stack of {player.stack}")
        player.stack -= amount
        player.street_committed += amount
        player.total_committed += amount
        if player.stack == 0:
            player.all_in = True

    def _record(self, player: PlayerState, action_type: ActionType, size: int) -> None:
        self.log.actions.append(
            ActionRecord(
                player_id=player.pid,
                street=self.street.label,
                action=action_type.value,
                size=size,
                pot_before=self.pot,
                stack_before=player.stack,
                board=cards_to_str(self.board),
            )
        )

    # ---------------------------------------------------------------- flow

    def _next_actor(self, from_seat: int) -> int | None:
        for offset in range(1, self.num_players + 1):
            seat = (from_seat + offset) % self.num_players
            if self._needs_action(self.players[seat]):
                return seat
        return None

    def _needs_action(self, player: PlayerState) -> bool:
        if player.folded or player.all_in:
            return False
        return not player.has_acted or player.street_committed < self.current_bet

    def _round_over(self) -> bool:
        with_chips = self.players_with_chips()
        if not with_chips:
            return True
        if len(with_chips) == 1:
            # Nobody left to bet against: the round ends as soon as the last
            # player with chips has matched whatever is out there.
            return with_chips[0].street_committed >= self.current_bet
        return not any(self._needs_action(p) for p in with_chips)

    def _advance(self) -> None:
        if len(self.active_players()) <= 1:
            self._settle_street()
            self._finish()
            return
        if self._round_over():
            self._settle_street()
            self._next_street()
            return
        assert self.to_act is not None
        self.to_act = self._next_actor(from_seat=self.to_act)
        assert self.to_act is not None, "betting round is not over but nobody can act"

    def _settle_street(self) -> None:
        """Return an uncalled bet and clear the street's betting state."""
        commitments = sorted(
            (p.street_committed for p in self.players if p.street_committed > 0), reverse=True
        )
        if commitments:
            highest = commitments[0]
            second = commitments[1] if len(commitments) > 1 else 0
            excess = highest - second
            if excess > 0:
                (winner,) = [p for p in self.players if p.street_committed == highest]
                winner.stack += excess
                winner.street_committed -= excess
                winner.total_committed -= excess
                winner.all_in = winner.stack == 0
                self.refunds[winner.pid] = self.refunds.get(winner.pid, 0) + excess

        for player in self.players:
            player.street_committed = 0
            player.has_acted = False
            player.can_reopen = True
        self.current_bet = 0
        self.last_raise_size = self.bb

    def _next_street(self) -> None:
        while self.street is not Street.RIVER:
            self.street = Street(self.street + 1)
            if len(self.players_with_chips()) >= 2:
                self.to_act = self._next_actor(from_seat=self.button)
                if self.to_act is not None:
                    return
        self._finish()

    def _finish(self) -> None:
        contributions = {p.pid: p.total_committed for p in self.players}
        folded = {p.pid for p in self.players if p.folded}
        pots = build_pots(contributions, folded)

        active = self.active_players()
        went_to_showdown = len(active) > 1
        showdown_ranks: dict[int, int] = {}
        if went_to_showdown:
            self.street = Street.RIVER
            board = self.board
            showdown_ranks = {p.pid: evaluate([*p.hole, *board]) for p in active}

        order = [(self.button + 1 + i) % self.num_players for i in range(self.num_players)]
        payouts = award_pots(pots, showdown_ranks, odd_chip_order=order)
        for pid, amount in payouts.items():
            self.players[pid].stack += amount

        self.result = HandResult(
            pots=pots,
            payouts=payouts,
            refunds=dict(sorted(self.refunds.items())),
            final_stacks=[p.stack for p in self.players],
            went_to_showdown=went_to_showdown,
            showdown_ranks=showdown_ranks,
            chips_paid_in=sum(contributions.values()),
        )
        self.log.result = self.result
        self.to_act = None
        self.is_complete = True
        self.check_invariants()

    # ---------------------------------------------------------------- invariants

    def check_invariants(self) -> None:
        """Assert the chip accounting adds up. Cheap enough to call after every action."""
        seated = sum(self.starting_stacks)
        live = sum(p.stack for p in self.players)
        if self.is_complete:
            if live != seated:
                raise AssertionError(f"chips leaked: {live} on the table, {seated} sat down")
            assert self.result is not None
            paid = self.result.chips_paid_in
            if sum(pot.amount for pot in self.result.pots) != paid:
                raise AssertionError("pots do not balance to the chips paid in")
            if sum(self.result.payouts.values()) != paid:
                raise AssertionError("payouts do not balance to the chips paid in")
        elif live + self.pot != seated:
            raise AssertionError(
                f"chips leaked: {live} in stacks + {self.pot} committed != {seated}"
            )
        for player in self.players:
            if player.stack < 0:
                raise AssertionError(f"player {player.pid} has a negative stack")
            if player.stack == 0 and not player.folded and not player.all_in:
                raise AssertionError(f"player {player.pid} is broke but not marked all-in")

    # ---------------------------------------------------------------- display

    def describe(self) -> str:  # pragma: no cover - debugging aid
        positions = self.positions()
        rows = [
            f"  seat {p.pid} ({positions[p.pid]:>6}) {p.stack:>6} "
            f"{'folded' if p.folded else 'all-in' if p.all_in else '      '} "
            f"{cards_to_str(p.hole)}"
            for p in self.players
        ]
        board = cards_to_str(self.board) or "-"
        return "\n".join([f"{self.street.label}: board {board}, pot {self.pot}", *rows])

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (
            f"GameState(street={self.street.label}, pot={self.pot}, "
            f"to_act={self.to_act}, complete={self.is_complete})"
        )

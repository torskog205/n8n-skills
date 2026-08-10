# CLAUDE.md — Poker AI Advisor (`pokerbrain`)

Guidance for Claude Code when working in `poker-advisor/`. The source of truth
for the project as a whole is the build plan the user supplied; this file is the
condensed working copy plus current status.

**Update this file at the end of every session.**

---

## Hard scope rule

**This project never interacts with a poker client.**

- No screen capture, no OCR, no process hooks, no injection, no automation of
  any client.
- No real-money play, and no assistance with it.
- Every hand the system sees comes from our own simulator or from public
  hand-history files.

This is not a preference to be traded off against convenience later. If a task
seems to require reading a live table, the answer is to simulate it instead. Any
change that would introduce a dependency on a running poker client is out of
scope — say so rather than building it.

## Project purpose

A Texas Hold'em analysis system built offline: an engine, an equity calculator,
a Bayesian opponent model and a decision engine, evaluated against bots whose
true parameters we know. The point of building it this way is that ground truth
is available — when the opponent model estimates a nit's VPIP at 14%, we can
measure the error, because we set it to 12%.

Design premise carried over from the plan: player psychology is assumed similar
regardless of stakes, so priors are seeded from published population statistics
and public hand histories. Phase 5 measures the realised population anyway —
not to test the premise, but because a model that cannot report its own prior
cannot be debugged.

Python 3.11+ throughout. Rust only if profiling demands it, and realistically
only for the evaluator and the Monte Carlo inner loop.

## The 8-phase roadmap

| Phase | What | State |
|-------|------|-------|
| 1 | **Hand engine** — cards, evaluator, 6-max state machine, JSONL hand log | **done** |
| 2 | **Equity engine** — exact enumeration where cheap, Monte Carlo elsewhere, with common random numbers and stratified board sampling; range vs range with card removal | not started |
| 3 | **Ranges** — 1326-element weight vector, `"22+, ATs+, KQo"` notation parsing, 13×13 grid rendering, `range_after(range, action, model)` narrowing | not started |
| 4 | **Simulator and bot archetypes** — Nit / TAG / LAG / Station / Maniac / Random, each an explicit parameterised strategy; millions of hands in the Phase 1 JSONL format with a hidden `true_archetype` field | not started |
| 5 | **Opponent model** — Beta-distributed per-stat estimation, shrinkage to a population prior, archetype mixture posterior, exponential decay plus changepoint detection for regime change, showdown/muck/fold evidence tiers, sizing and timing reads, a per-player QRE rationality parameter λ | not started |
| 6 | **Decision engine** — the CFR ladder (Kuhn → Leduc → abstracted NLHE → depth-limited solving), an exploitative best-response layer, and a confidence-weighted blend of the two | not started |
| 7 | **Advisor interface** — live range grids, EV for every action not just the best one, opponent profile cards, an explanation layer, a hand replayer showing the model's beliefs | not started |
| 8 | **Validation** — bot-vs-bot in bb/100 with confidence intervals and common random numbers, GTO/exploit/blend ablations, convergence curves, exploitability against a best-response bot | not started |

Sequencing: 1–3 are strictly sequential, 4 unblocks everything, 5 and 6 can run
in parallel.

**Do not start a later phase without being asked.** Each phase is a deliverable.

## Current status

Phase 1 is complete. Everything in `src/pokerbrain/` is Phase 1 work:

| Module | What it holds |
|--------|---------------|
| `cards.py` | card indices, parsing/printing, 52-bit masks, `Deck` |
| `evaluator/naive.py` | the obvious-by-construction evaluator |
| `evaluator/canonical.py` | the 7462-class rank space |
| `evaluator/tables.py` | flush table and rank perfect-hash table |
| `evaluator/fast.py` | the lookup-table evaluator |
| `pots.py` | `build_pots` / `award_pots` |
| `state.py` | the 6-max NLHE state machine |
| `handlog.py` | the action tuple, JSONL, `replay()` |
| `runner.py` | `play_hand(state, policy)` and trivial policies |
| `demo.py` | `python -m pokerbrain.demo` |

283 fast tests plus 3 slow ones, all green. See "What Phase 2 needs" below.

## Key design decisions

**Cards are bits in a 52-bit integer.** A card is `rank * 4 + suit` (rank 0 =
deuce, suit 0 = clubs); a *set* of cards is an `int` with one bit per card. Union
is `|`, "do these two ranges conflict" is `&`, card removal is `& ~mask`. This is
what keeps Phase 2's card removal and Phase 3's range algebra from turning into a
thousand list comprehensions. The encoding deliberately matches `phevaluator`'s,
so cross-validation passes card indices straight through.

**One canonical rank space, higher is better.** Both evaluators return
`1..7462`, so ranks compare directly and `our_rank + phevaluator_rank == 7463`.
The space is built by enumerating one representative of each class and
evaluating it *with the naive evaluator* — the fast tables are derived from the
slow, obviously-correct code, not the other way round.

**The naive evaluator is kept, not deleted.** It is the reference the fast one is
tested against, and it is where the ranking rules are legible. `best_five()` uses
it for display.

**The hand-log tuple is the atomic unit.**
`(player_id, street, action, size, pot_before, stack_before, board)`, serialised
as JSONL. `size` is chips *added* by the action, so
`stack_after == stack_before - size` always holds. Every downstream module —
opponent model, replayer, simulator output — reads this format and nothing else.
A hand is a `meta` line, N `action` lines and a `result` line.

**Ranges will be a 1326-element float vector** (Phase 3), one weight per starting
combo, values 0–1. A distribution, not a set — this is the decision that lets the
Phase 5 opponent model be Bayesian rather than heuristic. Nothing in Phase 1
should make that harder.

**Chip accounting has one invariant, checked everywhere.** Stacks plus committed
chips equal the stacks everyone sat down with, at every point in the hand.
`GameState.check_invariants()` asserts it and the random-hand tests call it after
every single action.

**Uncalled bets are returned at the end of the street**, before pots are layered,
matching the convention real hand histories use ("uncalled bet returned, then
collected from pot"). This is why folding around to the big blind pays them 2,
not 3, in a 1/2 game.

**A short all-in does not reopen the betting** for players who have already
acted; they may call the extra or fold. Players yet to act keep full rights.

## Conventions

- `src` layout, package `pokerbrain`, editable install into `.venv`.
- Test-first for anything to do with hand ranking or pot arithmetic. That is
  where the bugs live and where they are cheapest to catch.
- Tests marked `slow` are deselected by default (`pytest -m slow` runs them).
  Keep the default suite under a couple of seconds.
- Ruff for lint and format, line length 100.
- Prefer a tested invariant over a tested example when both are available.

## Commands

```bash
cd poker-advisor
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"

.venv/bin/python -m pytest              # fast suite (~2s)
.venv/bin/python -m pytest -m slow      # exhaustive cross-validation (~30s)
.venv/bin/ruff check src tests
.venv/bin/ruff format src tests

.venv/bin/python -m pokerbrain.demo --seed 42 --hands 3 --jsonl hands.jsonl
```

`POKERBRAIN_XVAL_HANDS` overrides the sample size in the cross-validation tests.

## Repository placement

This project lives in the `poker-advisor/` subdirectory of a repository whose
root holds an unrelated project (`n8n-skills`). That was done so nothing at the
root had to be overwritten. Moving it to its own repository is a `git mv` plus a
path change in CI, and nothing in the code assumes its location.

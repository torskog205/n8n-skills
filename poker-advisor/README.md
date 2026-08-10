# pokerbrain — Poker AI Advisor

A Texas Hold'em analysis system built entirely offline. Phase 1 of an eight-phase
plan: the hand engine everything else imports.

**Scope rule: this project never interacts with a poker client.** No screen
capture, no OCR, no process hooks, no real-money play. Every hand it sees comes
from the simulator in this repository or from a public hand-history file.

## What is here

- **Cards** as bits in a 52-bit integer. Union is `|`, conflict is `&`, card
  removal is `& ~mask`.
- **Two hand evaluators.** A naive one written to be obviously correct, and a
  lookup-table one that is ~50× faster and cross-validated against it, against
  the textbook hand frequencies, and against `phevaluator` on a million random
  seven-card hands.
- **A 6-max no-limit state machine** — blinds, positions, streets, betting
  rounds, all-ins, side pots.
- **JSONL hand serialisation** built on the tuple
  `(player_id, street, action, size, pot_before, stack_before, board)`, with a
  replayer that re-runs a log through the engine and checks it reproduces itself.

## Install

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Use

```python
from pokerbrain.cards import parse_cards
from pokerbrain.evaluator import evaluate, describe
from pokerbrain.runner import play_hand, random_policy
from pokerbrain.state import GameState

describe(evaluate(parse_cards("AsKs9s4s2sKdKh")))
# 'Flush, Ace high'

state = GameState.new_hand(stacks=[100] * 6, button=0, sb=1, bb=2, seed=42)
play_hand(state, random_policy(seed=7))
state.result.payouts
print(state.log.to_jsonl())
```

Or deal one out and watch it:

```bash
.venv/bin/python -m pokerbrain.demo --seed 42
```

## Tests

```bash
.venv/bin/python -m pytest           # 283 tests, ~2s
.venv/bin/python -m pytest -m slow   # exhaustive cross-validation, ~30s
```

The slow suite checks the fast evaluator against the naive one on all 2,598,960
five-card hands, confirms the five-card category frequencies (1,302,540 high
cards, 40 straight flushes, and so on), and cross-checks a million random
seven-card hands against `phevaluator`.

## License

MIT.

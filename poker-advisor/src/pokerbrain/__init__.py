"""pokerbrain - a Texas Hold'em engine for offline analysis.

Scope rule: this package never interacts with a poker client. No screen capture,
no OCR, no process hooks, no real-money play. Every hand it sees comes from the
simulator in this repository or from a public hand-history file.
"""

from __future__ import annotations

__version__ = "0.1.0"

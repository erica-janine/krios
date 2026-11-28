"""The four routing lanes from Module 6.

Every check result goes to one lane. The lane is chosen by the cost of the
error, and the choice is a typed value the run log can store.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Lane(str, Enum):
    """Where a check result is routed."""

    PASS_AND_LOG = "pass_and_log"
    FLAG = "flag"
    HOLD_FOR_REVIEW = "hold_for_review"
    BLOCK_OR_STOP = "block_or_stop"


class DecisionOutcome(str, Enum):
    """What the controller does with a claim or a run after a check."""

    CONTINUE = "continue"
    ESCALATE = "escalate"
    STOP = "stop"
    HOLD = "hold"


@dataclass(frozen=True)
class GuardrailDecision:
    """One recorded check result. ``summary`` is for the run log, not a draft."""

    lane: Lane
    checkpoint: str
    summary: str
    reason_code: str | None = None
    made_by: str = "code"

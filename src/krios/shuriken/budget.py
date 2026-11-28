"""Per-run cost and wall-clock meter.

The controller wraps every agent's model client. Before each call the meter
checks the run's estimated spend and active time against ``[budget]``. Once
either reaches its ceiling the call is refused with :class:`BudgetExceeded`.
The controller catches it, saves state, and opens a budget card. It never
reaches the researcher as a traceback.

Cost is an estimate: reported input and output tokens times the per-model
prices in ``[models.*]``. A live reply that reports no usage is estimated at
one token per three characters, which overstates typical English text. A
model with no configured price is charged the conservative fallback below.
A mock reply that reports no usage costs nothing.

Calls already running in parallel when the ceiling is crossed (extraction
runs up to ``extraction.max_concurrency`` at once) still finish, so the final
spend can pass the ceiling by those few calls.
"""

from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from krios.llm import LLMResponse
from krios.policy import BudgetPolicy, ModelSpec

# Halt codes. These label why a run stopped at a budget card. They are not
# source reason codes and do not enter the evidence store.
COST_CEILING = "COST_CEILING"
WALL_CLOCK = "WALL_CLOCK"
STEP_CAP = "STEP_CAP"
CALL_CEILING = "CALL_CEILING"
# A follow-up round reached the approved envelope's spend cap. The controller
# turns this into the envelope spend hold, not a budget card.
ENVELOPE_BUDGET = "ENVELOPE_BUDGET"

# Conservative fallback prices (USD per million tokens) for a model with no
# configured price. They sit above every price configured on 2026-11-25.
FALLBACK_INPUT_USD_PER_MTOK = 15.0
FALLBACK_OUTPUT_USD_PER_MTOK = 75.0

_CHARS_PER_TOKEN = 3


class BudgetExceeded(Exception):
    """A per-run ceiling was reached. ``message`` is for the researcher."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def estimate_tokens(text: str | None) -> int:
    """Rough token count for text with no reported usage. Errs high."""
    if not text:
        return 0
    return math.ceil(len(text) / _CHARS_PER_TOKEN)


def priced_usage(
    spec: ModelSpec, response: LLMResponse, *, prompt: str, system: str | None
) -> tuple[int, int, float, bool]:
    """Return input tokens, output tokens, cost, and whether usage was estimated.

    A mock reply that reports no usage costs nothing and contributes no tokens.
    A live reply missing either count is estimated at one token per three
    characters. The cost uses the spec's prices, or the fallback rates.
    """
    reported = response.input_tokens is not None or response.output_tokens is not None
    if response.provider == "mock" and not reported:
        return 0, 0, 0.0, False
    estimated = response.input_tokens is None or response.output_tokens is None
    input_tokens = response.input_tokens
    if input_tokens is None:
        input_tokens = estimate_tokens(prompt) + estimate_tokens(system)
    output_tokens = response.output_tokens
    if output_tokens is None:
        output_tokens = estimate_tokens(response.text)
    return input_tokens, output_tokens, call_cost_usd(spec, input_tokens, output_tokens), estimated


def call_cost_usd(spec: ModelSpec, input_tokens: int, output_tokens: int) -> float:
    """Price one call at the spec's rates, or the fallback where none is set."""
    input_rate = spec.input_usd_per_mtok if spec.input_usd_per_mtok is not None else FALLBACK_INPUT_USD_PER_MTOK
    output_rate = (
        spec.output_usd_per_mtok if spec.output_usd_per_mtok is not None else FALLBACK_OUTPUT_USD_PER_MTOK
    )
    return (input_tokens * input_rate + output_tokens * output_rate) / 1_000_000


@dataclass
class RunMeter:
    """Accumulated spend and active time for one run directory.

    ``grants`` multiplies both ceilings. A researcher's resume on a budget
    card adds one grant. ``monotonic`` is injectable so tests can move time.
    """

    budget: BudgetPolicy | None = None
    monotonic: Callable[[], float] = time.monotonic
    cost_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_calls: int = 0
    active_seconds: float = 0.0
    grants: int = 1
    # Absolute spend at which a follow-up round must stop. Set only while a
    # follow-up round runs; never saved, so a restart cannot inherit it.
    envelope_ceiling_usd: float | None = field(default=None, repr=False)
    _started: float | None = field(default=None, repr=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def begin(self) -> None:
        """Start timing an active segment (one CLI command's work)."""
        self._started = self.monotonic()

    def end(self) -> None:
        """Stop timing and add the segment to ``active_seconds``."""
        if self._started is not None:
            self.active_seconds += max(0.0, self.monotonic() - self._started)
            self._started = None

    def elapsed(self) -> float:
        """Active seconds so far, including the open segment."""
        running = 0.0
        if self._started is not None:
            running = max(0.0, self.monotonic() - self._started)
        return self.active_seconds + running

    def cost_ceiling(self) -> float | None:
        if self.budget is None or self.budget.per_run_cost_ceiling_usd is None:
            return None
        return self.budget.per_run_cost_ceiling_usd * self.grants

    def clock_ceiling(self) -> float | None:
        if self.budget is None or self.budget.wall_clock_seconds is None:
            return None
        return float(self.budget.wall_clock_seconds * self.grants)

    def exceeded(self) -> BudgetExceeded | None:
        """Return the first ceiling reached, or None."""
        ceiling = self.cost_ceiling()
        if ceiling is not None and self.cost_usd >= ceiling:
            step = self.budget.per_run_cost_ceiling_usd if self.budget else ceiling
            return BudgetExceeded(
                COST_CEILING,
                f"The run reached its cost ceiling of ${ceiling:.2f} "
                f"(estimated spend ${self.cost_usd:.2f}). The state is saved. "
                f"Choose resume to allow another ${step:.2f}, or end.",
            )
        window = self.envelope_ceiling_usd
        if window is not None and self.cost_usd >= window:
            return BudgetExceeded(
                ENVELOPE_BUDGET,
                f"The follow-up envelope spend cap was reached (estimated spend ${self.cost_usd:.2f}). "
                "No further follow-up call was started.",
            )
        limit = self.clock_ceiling()
        if limit is not None and self.elapsed() >= limit:
            step_seconds = self.budget.wall_clock_seconds if self.budget else limit
            return BudgetExceeded(
                WALL_CLOCK,
                f"The run reached its time limit of {int(limit)} seconds of active work. "
                f"The state is saved. Choose resume to allow another {step_seconds} seconds, or end.",
            )
        return None

    def check(self) -> None:
        """Raise :class:`BudgetExceeded` when a ceiling has been reached."""
        over = self.exceeded()
        if over is not None:
            raise over

    def record(self, spec: ModelSpec, response: LLMResponse, *, prompt: str, system: str | None) -> float:
        """Add one call's estimated cost. Return that cost."""
        input_tokens, output_tokens, cost, estimated = priced_usage(
            spec, response, prompt=prompt, system=system
        )
        if response.provider == "mock" and response.input_tokens is None and response.output_tokens is None:
            return 0.0
        with self._lock:
            self.input_tokens += input_tokens
            self.output_tokens += output_tokens
            self.cost_usd += cost
            if estimated:
                self.estimated_calls += 1
        return cost

    def to_dict(self) -> dict[str, object]:
        """Closed segments only. The open segment is added in ``end``.

        Saving state before a model call must not sample the clock. A test
        clock moves on every read, and a sample here would count as active
        time the run did not spend.
        """
        return {
            "cost_usd": round(self.cost_usd, 6),
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "estimated_calls": self.estimated_calls,
            "active_seconds": round(self.active_seconds, 3),
            "grants": self.grants,
        }

    def restore(self, raw: object) -> None:
        if not isinstance(raw, dict):
            return
        self.cost_usd = float(raw.get("cost_usd", 0.0))
        self.input_tokens = int(raw.get("input_tokens", 0))
        self.output_tokens = int(raw.get("output_tokens", 0))
        self.estimated_calls = int(raw.get("estimated_calls", 0))
        self.active_seconds = float(raw.get("active_seconds", 0.0))
        self.grants = max(1, int(raw.get("grants", 1)))

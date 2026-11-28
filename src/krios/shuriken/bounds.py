"""Capped loops that do not call a model.

Follow-up search stops after the policy's round cap. Draft review stops after
the revision cap. A run that hits a step, token, cost, or wall-clock ceiling
without a High claim escalates. It does not stop with a finding.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from krios.governance.engine import GovernanceEngine
from krios.governance.grades import GradeResult
from krios.guardrails.lanes import DecisionOutcome, Lane
from krios.policy import Policy


@dataclass(frozen=True)
class FollowUpResult:
    """Continue-loop result. ``carries_finding`` is false unless the grade is High."""

    rounds: int
    queries: tuple[str, ...]
    grade: GradeResult
    outcome: DecisionOutcome


@dataclass(frozen=True)
class DraftReviewResult:
    """Draft-review result. ``revisions`` never exceeds the policy cap."""

    revisions: int
    critic_calls: int
    outcome: DecisionOutcome


def run_follow_up(
    engine: GovernanceEngine,
    claim_id: str,
    fetch: Callable[[str, int], None],
    policy: Policy | None = None,
) -> FollowUpResult:
    """Run targeted follow-up rounds until the claim is High or the cap is hit.

    ``fetch`` is the injected retriever. It may admit more sources. It is not
    called once the grade is already High, and it is not called past the cap.
    """
    rules = (policy or engine.policy).loops
    queries: list[str] = []
    rounds = 0
    while rounds < rules.max_follow_up_rounds:
        current = engine.grade_claim(claim_id)
        if current.sufficient:
            return FollowUpResult(rounds, tuple(queries), current, DecisionOutcome.STOP)
        rounds += 1
        claim = engine.store.get_claim(claim_id)
        if claim is None:
            raise KeyError(claim_id)
        query = f"follow-up: {claim.text}"
        queries.append(query)
        engine.emit(
            "follow_up",
            query=query,
            round=rounds,
            claim_id=claim_id,
            lane=Lane.FLAG.value,
            outcome=DecisionOutcome.CONTINUE.value,
        )
        fetch(query, rounds)
    final = engine.grade_claim(claim_id)
    if final.sufficient:
        return FollowUpResult(rounds, tuple(queries), final, DecisionOutcome.STOP)
    return FollowUpResult(rounds, tuple(queries), final, DecisionOutcome.ESCALATE)


def review_draft(
    accepts: Callable[[int], bool],
    policy: Policy,
    *,
    emit: Callable[..., None] | None = None,
) -> DraftReviewResult:
    """Review a draft. ``accepts(revision)`` is the injected critic.

    The original draft is revision 0. Each rejection produces one revision,
    and the loop stops after ``max_draft_revisions`` rejections past that.
    """
    revisions = 0
    calls = 0
    while True:
        calls += 1
        if accepts(revisions):
            if emit is not None:
                emit("draft_review", outcome=DecisionOutcome.CONTINUE.value, revisions=revisions)
            return DraftReviewResult(revisions, calls, DecisionOutcome.CONTINUE)
        if revisions >= policy.loops.max_draft_revisions:
            if emit is not None:
                emit("draft_review", outcome=DecisionOutcome.ESCALATE.value, revisions=revisions)
            return DraftReviewResult(revisions, calls, DecisionOutcome.ESCALATE)
        revisions += 1


def judge_budget(
    *,
    sufficient: bool,
    steps: int,
    max_steps: int,
    policy: Policy,
    tokens: int = 0,
    cost_usd: float = 0.0,
    elapsed_seconds: float = 0.0,
) -> DecisionOutcome:
    """Escalate when a ceiling is hit before the claim is sufficient.

    A sufficient claim stops. An insufficient claim never stops just because
    the budget ran out.
    """
    if sufficient:
        return DecisionOutcome.STOP
    ceiling = policy.budget
    hit = steps >= max_steps
    if ceiling.per_run_token_ceiling is not None and tokens >= ceiling.per_run_token_ceiling:
        hit = True
    if ceiling.per_run_cost_ceiling_usd is not None and cost_usd >= ceiling.per_run_cost_ceiling_usd:
        hit = True
    if ceiling.wall_clock_seconds is not None and elapsed_seconds >= ceiling.wall_clock_seconds:
        hit = True
    if hit:
        return DecisionOutcome.ESCALATE
    return DecisionOutcome.CONTINUE

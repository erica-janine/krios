"""Bounded plan search. Pure code: the proposer and the critic are injected.

Depth is 2 and the beam is 2. The Researcher proposes three candidates and the
best two are refined once, which is also the cap of nine plans. A node that
fails the stage-1 checks is pruned before any critic call. The score is 80
percent code and 20 percent critic. A plan that drops part of the question
has its code score scaled by ``coverage_factor`` before that mix, so a
complete plan outranks a partial one. Below 0.40 is pruned. At or above 0.70
can be frozen. The frozen plan is held until the human researcher approves it.
No sub-query runs before that approval.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Protocol

from krios.governance.errors import GovernanceError
from krios.guardrails.lanes import DecisionOutcome, Lane
from krios.policy import Policy
from krios.run_log import RunLog


@dataclass(frozen=True)
class PlanNode:
    """One candidate plan. ``code_score`` is the stage-1 metric, from 0 to 1."""

    id: str
    queries: tuple[str, ...]
    code_score: float
    parent_id: str | None = None
    depth: int = 0
    duplicate_only: bool = False
    over_budget: bool = False
    scope: str = "public scholarly sources"
    elements: tuple[str, ...] = ()
    # 1.0 covers every part of the question. The search scales ``code_score``.
    coverage_ratio: float = 1.0
    uncovered_parts: tuple[str, ...] = ()


@dataclass(frozen=True)
class CriticRating:
    """A critic score. Empty ``excerpt_ids`` means the rating is discarded."""

    relevance: float
    excerpt_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScoredPlan:
    """A plan after stage 1 and, when stage 1 passed, the composite score."""

    node: PlanNode
    score: float
    pruned: bool
    reason: str
    critic_used: bool
    fallback: bool
    order: int


@dataclass(frozen=True)
class FrozenPlan:
    """The selected plan. ``approved`` stays false until a person approves it."""

    plan_id: str
    queries: tuple[str, ...]
    scope: str
    score: float
    version: int
    approved: bool
    depth: int
    change_reason: str = ""
    uncovered_question_parts: tuple[str, ...] = ()


@dataclass(frozen=True)
class PlanSearchResult:
    """Caps, scores, and either a frozen plan or an escalation."""

    plans_considered: tuple[PlanNode, ...]
    api_calls: int
    pruned: tuple[ScoredPlan, ...]
    accepted: tuple[ScoredPlan, ...]
    scored: tuple[ScoredPlan, ...]
    frozen: FrozenPlan | None
    outcome: DecisionOutcome
    elapsed_seconds: float
    max_depth: int


class PlanProposer(Protocol):
    """Stand-in for the Researcher. Tests pass a fake. No network calls."""

    def propose(self, parent: PlanNode | None, count: int, depth: int) -> Sequence[PlanNode]:
        """Return up to ``count`` candidates at ``depth``."""


class PlanCritic(Protocol):
    """Stand-in for the Critic. Tests pass a fake."""

    def score_plan(self, node: PlanNode) -> CriticRating:
        """Score one plan that already passed stage 1."""


class ElapsedClock(Protocol):
    """Seconds since the search started."""

    def elapsed(self) -> float:
        """Seconds elapsed."""


class WallElapsed:
    """Monotonic elapsed time for a real run."""

    def __init__(self) -> None:
        self._start = time.monotonic()

    def elapsed(self) -> float:
        return time.monotonic() - self._start


class ManualElapsed:
    """A clock tests advance by hand so the time cap does not sleep."""

    def __init__(self) -> None:
        self.seconds = 0.0

    def elapsed(self) -> float:
        return self.seconds

    def advance(self, seconds: float) -> None:
        self.seconds += seconds


def composite_score(code_score: float, critic_relevance: float, policy: Policy) -> float:
    """80/20 score. The critic term cannot exceed the critic weight."""
    rules = policy.plan_search
    return rules.code_weight * _clamp(code_score) + rules.critic_weight * _clamp(critic_relevance)


def coverage_factor(ratio: float) -> float:
    """Scale a code score when a plan drops part of the question.

    Full coverage leaves the score unchanged. A dropped part pulls the factor
    toward one half, so a complete plan still ranks above a partial one and a
    partial plan can still clear the acceptance line.
    """
    return 0.5 + 0.5 * _clamp(ratio)


def score_node(node: PlanNode, rating: CriticRating, policy: Policy) -> tuple[float, bool, bool]:
    """Composite score after the coverage penalty."""
    adjusted = _clamp(node.code_score) * coverage_factor(node.coverage_ratio)
    return _combine(adjusted, rating, policy)


def search_plans(
    proposer: PlanProposer,
    critic: PlanCritic,
    policy: Policy,
    *,
    elapsed: ElapsedClock | None = None,
    run_log: RunLog | None = None,
) -> PlanSearchResult:
    """Search until a cap, then freeze the best accepted plan or escalate."""
    clock = elapsed or WallElapsed()
    rules = policy.plan_search
    calls = 0
    considered: list[PlanNode] = []
    pruned: list[ScoredPlan] = []
    accepted: list[ScoredPlan] = []
    scored: list[ScoredPlan] = []
    order = 0
    parents: list[PlanNode | None] = [None]

    def capped() -> bool:
        return len(considered) >= rules.max_plans or calls >= rules.max_calls or clock.elapsed() >= rules.max_seconds

    for depth in range(1, rules.depth + 1):
        if capped():
            break
        survivors: list[ScoredPlan] = []
        for parent in parents:
            if capped():
                break
            slots = min(rules.branching_factor, rules.max_plans - len(considered))
            if slots <= 0 or calls >= rules.max_calls or clock.elapsed() >= rules.max_seconds:
                break
            calls += 1
            batch = list(proposer.propose(parent, slots, depth))[:slots]
            for raw in batch:
                if len(considered) >= rules.max_plans or clock.elapsed() >= rules.max_seconds:
                    break
                node = replace(
                    raw,
                    queries=tuple(raw.queries),
                    depth=depth,
                    parent_id=None if parent is None else parent.id,
                )
                considered.append(node)
                order += 1
                stage1_failed = node.duplicate_only or node.over_budget or not node.queries
                if stage1_failed:
                    item = ScoredPlan(node, 0.0, True, "stage1", False, False, order)
                    pruned.append(item)
                    scored.append(item)
                    continue
                if calls >= rules.max_calls:
                    item = ScoredPlan(node, 0.0, True, "call_cap", False, False, order)
                    pruned.append(item)
                    scored.append(item)
                    break
                calls += 1
                rating = critic.score_plan(node)
                score, used, fallback = score_node(node, rating, policy)
                if fallback and run_log is not None:
                    run_log.record(
                        "critic_rating_discarded",
                        actor="code",
                        plan_id=node.id,
                        lane=Lane.FLAG.value,
                    )
                reason = "scored"
                item = ScoredPlan(node, score, score < rules.prune_below, reason, used, fallback, order)
                scored.append(item)
                if item.pruned:
                    pruned.append(item)
                    continue
                survivors.append(item)
                if score >= rules.accept_at:
                    accepted.append(item)
        if not survivors:
            break
        survivors.sort(key=lambda item: (-item.score, item.order))
        parents = [item.node for item in survivors[: rules.beam]]

    frozen: FrozenPlan | None = None
    if accepted:
        best = sorted(accepted, key=lambda item: (-item.score, item.node.depth, item.order))[0]
        frozen = FrozenPlan(
            plan_id=best.node.id,
            queries=best.node.queries,
            scope=best.node.scope,
            score=best.score,
            version=1,
            approved=False,
            depth=best.node.depth,
            uncovered_question_parts=best.node.uncovered_parts,
        )
        outcome = DecisionOutcome.HOLD
    else:
        outcome = DecisionOutcome.ESCALATE
    if run_log is not None:
        run_log.record(
            "plan_search",
            actor="code",
            outcome=outcome.value,
            plans=len(considered),
            api_calls=calls,
            lane=Lane.HOLD_FOR_REVIEW.value if frozen else Lane.FLAG.value,
        )
    max_depth = max((node.depth for node in considered), default=0)
    return PlanSearchResult(
        plans_considered=tuple(considered),
        api_calls=calls,
        pruned=tuple(pruned),
        accepted=tuple(accepted),
        scored=tuple(scored),
        frozen=frozen,
        outcome=outcome,
        elapsed_seconds=clock.elapsed(),
        max_depth=max_depth,
    )


def approve_plan(plan: FrozenPlan, *, made_by: str) -> FrozenPlan:
    """Approve a frozen plan. Only the human researcher can do this."""
    if made_by != "human":
        raise GovernanceError("Only the human researcher can approve a frozen plan")
    return replace(plan, approved=True)


def revise_plan(
    plan: FrozenPlan,
    *,
    reason: str,
    scope: str | None = None,
    queries: tuple[str, ...] | None = None,
) -> FrozenPlan:
    """A scope or query change is a new version and clears approval."""
    if not reason.strip():
        raise GovernanceError("A plan change requires a reason")
    new_scope = plan.scope if scope is None else scope
    new_queries = plan.queries if queries is None else tuple(queries)
    if new_scope == plan.scope and new_queries == plan.queries:
        return plan
    return replace(
        plan,
        scope=new_scope,
        queries=new_queries,
        version=plan.version + 1,
        approved=False,
        change_reason=reason,
    )


def assert_subqueries_allowed(plan: FrozenPlan) -> None:
    """Refuse to run sub-queries against a plan the researcher has not approved."""
    if not plan.approved:
        raise GovernanceError("No sub-query runs until the frozen plan is approved")


def _combine(code_score: float, rating: CriticRating, policy: Policy) -> tuple[float, bool, bool]:
    excerpts = tuple(rating.excerpt_ids)
    if not excerpts:
        # Drop the critic term and re-normalize to the code score.
        return _clamp(code_score), False, True
    return composite_score(code_score, rating.relevance, policy), True, False


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))

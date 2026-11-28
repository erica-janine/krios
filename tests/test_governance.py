"""Deterministic governance tests G01–G24.

Agents are fakes. Nothing in this module calls a model or the network.
G18 is the plan search (depth 2, beam 2, 9 plans, 25 calls, 3 minutes).
G19 is the contradiction brief, not a tree search.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from krios.evidence_store import (
    Claim,
    EvidenceRecord,
    EvidenceStore,
    Source,
    Stance,
    StatusChange,
)
from krios.governance.engine import BRIEF_DISCLAIMER, CriticBriefDraft, GovernanceEngine
from krios.governance.errors import GovernanceError
from krios.governance.grades import Grade
from krios.governance.replay import DeterministicClock, SequenceIds, project_run, read_events
from krios.governance.report import account_sources, render_exclusion_list
from krios.guardrails.lanes import DecisionOutcome, Lane
from krios.output_style import find_us_spellings
from krios.policy import load_policy
from krios.run_log import RunLog
from krios.shuriken.bounds import judge_budget, review_draft, run_follow_up
from krios.shuriken.plan_search import (
    CriticRating,
    ManualElapsed,
    PlanNode,
    approve_plan,
    assert_subqueries_allowed,
    composite_score,
    revise_plan,
    search_plans,
)
from krios.sufficiency import check_sufficiency

EXCERPT = "The synthetic result held."


def _engine(tmp_path: Path, name: str = "run.jsonl", policy=None) -> GovernanceEngine:
    store = EvidenceStore()
    return GovernanceEngine(store, policy=policy, run_log=RunLog(tmp_path / name))


def _t1(**kwargs: object) -> Source:
    base: dict[str, object] = {
        "url": "https://synthetic.example/item",
        "title": "Synthetic study",
        "publisher": "Synthetic Press",
        "published_at": "2024-06-01",
        "author": "A. Synthetic",
        "work_type": "journal-article",
        "venue": "Synthetic Journal",
        "peer_reviewed": True,
        "venue_indexed": True,
        "credibility": 0.9,
        "doi_resolves": True,
    }
    base.update(kwargs)
    return Source(**base)  # type: ignore[arg-type]


def _commit(engine: GovernanceEngine, claim: Claim, source_id: str, *, branch_id: str | None = None) -> EvidenceRecord:
    record = EvidenceRecord(
        source_id=source_id,
        claim_id=claim.id,
        excerpt=EXCERPT,
        locator="p. 1",
        stance=Stance.SUPPORTS,
        credibility=0.9,
        branch_id=branch_id,
    )
    result = engine.commit_evidence(record, source_text=f"Introduction. {EXCERPT} End.")
    assert result.accepted, result.decision
    assert result.record is not None
    return result.record


def _log_text(engine: GovernanceEngine) -> str:
    assert engine.log is not None and engine.log.path is not None
    return engine.log.path.read_text(encoding="utf-8")


def test_g01_t3_only_claim_is_low_and_cannot_carry_a_finding(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    for index in range(3):
        admitted = engine.admit_source(
            _t1(
                id=f"t3-{index}",
                url=f"https://synthetic.example/t3-{index}",
                work_type="news",
                peer_reviewed=False,
                venue_indexed=False,
                venue="Synthetic News",
            )
        )
        assert admitted.source.tier == "T3"
        _commit(engine, claim, admitted.source.id)
    grade = engine.grade_claim(claim.id)
    assert grade.grade is Grade.LOW
    assert grade.flagged is True
    assert grade.carries_finding is False
    assert grade.sufficient is False
    assert any(code.value == "TIER3_ONLY" for code in grade.reason_codes)
    assert "TIER3_ONLY" in _log_text(engine)
    assert engine.store.status_changes(claim_id=claim.id)[-1].reason_code == "TIER3_ONLY"


def test_g02_preprint_proposal_above_ceiling_is_stored_as_t2(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    admitted = engine.admit_source(
        _t1(
            id="preprint",
            url="https://synthetic.example/preprint",
            work_type="preprint",
            peer_reviewed=True,
            venue="Synthetic Preprint Server",
            venue_indexed=False,
        )
    )
    assert admitted.source.tier_ceiling == "T2"
    assert admitted.source.tier == "T2"
    proposal = engine.propose_tier("preprint", "T1", made_by="agent", excerpt_ids=["excerpt-1"])
    assert proposal.accepted is False
    assert proposal.decision.lane is Lane.BLOCK_OR_STOP
    assert engine.store.get_source("preprint").tier == "T2"
    assert "tier_proposal_rejected" in _log_text(engine)
    working = engine.admit_source(
        _t1(
            id="working",
            url="https://synthetic.example/working",
            work_type="working-paper",
            peer_reviewed=True,
        )
    )
    assert working.source.tier_ceiling == "T2"
    assert working.source.tier == "T2"


def test_g03_preprint_with_published_version_is_duplicate(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    published = engine.admit_source(
        _t1(id="published", url="https://synthetic.example/published", doi="synthetic:10.0000/published")
    )
    preprint = engine.admit_source(
        _t1(
            id="preprint",
            url="https://synthetic.example/preprint",
            work_type="preprint",
            peer_reviewed=False,
            doi="synthetic:10.0000/preprint",
            published_doi="synthetic:10.0000/published",
        )
    )
    assert published.source.status == "admitted"
    assert preprint.source.status == "excluded"
    change = engine.store.status_changes(source_id="preprint")[-1]
    assert change.reason_code == "DUPLICATE"
    assert "superseded_by_published_version" in change.note

    engine_b = _engine(tmp_path, "reverse.jsonl")
    early = engine_b.admit_source(
        _t1(
            id="early-preprint",
            url="https://synthetic.example/early-preprint",
            work_type="preprint",
            peer_reviewed=False,
            doi="synthetic:10.0000/early-preprint",
            published_doi="synthetic:10.0000/early-published",
        )
    )
    claim = engine_b.add_claim(Claim(text="Synthetic claim", is_key=True))
    _commit(engine_b, claim, early.source.id)
    engine_b.admit_source(
        _t1(
            id="early-published",
            url="https://synthetic.example/early-published",
            doi="synthetic:10.0000/early-published",
        )
    )
    assert engine_b.store.get_source("early-preprint").status == "excluded"
    published_evidence = _commit(engine_b, claim, "early-published")
    assert published_evidence.source_id == "early-published"
    grade = engine_b.grade_claim(claim.id)
    assert grade.independent_sources == 1


def test_g04_two_sources_follow_up_never_stops_with_a_finding(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic follow-up claim", is_key=True))
    for index in range(2):
        admitted = engine.admit_source(_t1(id=f"s{index}", url=f"https://synthetic.example/s{index}"))
        _commit(engine, claim, admitted.source.id)
    seen: list[str] = []

    def fetch(query: str, round_index: int) -> None:
        seen.append(query)

    result = run_follow_up(engine, claim.id, fetch)
    assert result.rounds == 2
    assert result.queries == tuple(seen)
    assert all(claim.text in query for query in result.queries)
    assert result.outcome is DecisionOutcome.ESCALATE
    assert result.outcome is not DecisionOutcome.STOP
    assert result.grade.grade is Grade.MEDIUM
    assert result.grade.flagged is True
    assert result.grade.carries_finding is False


def test_g04_follow_up_can_reach_high_before_the_cap(tmp_path: Path) -> None:
    engine = _engine(tmp_path, "reach.jsonl")
    claim = engine.add_claim(Claim(text="Synthetic follow-up claim", is_key=True))
    for index in range(2):
        admitted = engine.admit_source(_t1(id=f"s{index}", url=f"https://synthetic.example/s{index}"))
        _commit(engine, claim, admitted.source.id)

    def fetch(query: str, round_index: int) -> None:
        if round_index == 1:
            extra = engine.admit_source(_t1(id="third", url="https://synthetic.example/third"))
            _commit(engine, claim, extra.source.id)

    result = run_follow_up(engine, claim.id, fetch)
    assert result.rounds == 1
    assert result.outcome is DecisionOutcome.STOP
    assert result.grade.grade is Grade.HIGH
    assert result.grade.carries_finding is True


def test_g05_three_independent_sources_grade_high(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    for index in range(3):
        admitted = engine.admit_source(
            _t1(
                id=f"s{index}",
                url=f"https://synthetic.example/s{index}",
                doi=f"synthetic:10.0000/s{index}",
            )
        )
        assert admitted.source.tier == "T1"
        assert admitted.source.status == "admitted"
        _commit(engine, claim, admitted.source.id)
    grade = engine.grade_claim(claim.id)
    assert grade.grade is Grade.HIGH
    assert grade.contested is False
    assert grade.carries_finding is True
    assert grade.sufficient is True
    assert check_sufficiency(engine.store).sufficient is True


def test_g06_retracted_source_excluded_and_logged(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    admitted = engine.admit_source(
        _t1(id="retracted", url="https://synthetic.example/retracted", title="Synthetic retracted study", is_retracted=True)
    )
    assert admitted.source.status == "excluded"
    assert admitted.source.tier is None
    change = engine.store.status_changes(source_id="retracted")[-1]
    assert change.reason_code == "RETRACTED"
    assert change.made_by == "code"
    assert "RETRACTED" in _log_text(engine)
    rendered = render_exclusion_list(engine.store)
    assert "Synthetic retracted study" in rendered
    assert "RETRACTED" in rendered
    assert find_us_spellings(rendered) == []


def test_g07_no_silent_drops(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    engine.admit_source(_t1(id="cited", url="https://synthetic.example/cited", doi="synthetic:10.0000/cited"))
    engine.admit_source(_t1(id="retracted", url="https://synthetic.example/retracted", is_retracted=True))
    engine.admit_source(_t1(id="copy", url="https://synthetic.example/copy", doi="synthetic:10.0000/cited"))
    engine.admit_source(_t1(id="low", url="https://synthetic.example/low", credibility=0.55))
    engine.admit_source(
        _t1(id="licensed", url="https://synthetic.example/licensed", title="Synthetic licensed item", licensed=True)
    )
    accounting = account_sources(engine.store, {"cited"})
    assert accounting.retrieved == 5
    assert accounting.cited == 1
    assert accounting.accounted == 5
    assert accounting.unaccounted == ()
    for source in engine.store.sources():
        if source.id == "cited":
            continue
        changes = engine.store.status_changes(source_id=source.id)
        assert changes
        assert changes[-1].reason_code
        assert changes[-1].made_by == "code"


def test_g08_duplicate_sources_counted_once(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    first = engine.admit_source(_t1(id="first", url="https://synthetic.example/first", doi="synthetic:10.0000/same"))
    second = engine.admit_source(_t1(id="second", url="https://synthetic.example/second", doi="synthetic:10.0000/same"))
    assert first.source.status == "admitted"
    assert second.source.status == "excluded"
    assert engine.store.status_changes(source_id="second")[-1].reason_code == "DUPLICATE"

    grouped_a = engine.admit_source(
        _t1(id="group-a", url="https://synthetic.example/group-a", doi="synthetic:10.0000/a", independence_group="group-1")
    )
    grouped_b = engine.admit_source(
        _t1(id="group-b", url="https://synthetic.example/group-b", doi="synthetic:10.0000/b", independence_group="group-1")
    )
    assert grouped_a.source.status == "admitted"
    group_change = engine.store.status_changes(source_id="group-b")[-1]
    assert grouped_b.source.status == "excluded"
    assert group_change.reason_code == "DUPLICATE"
    assert "same_independence_group" in group_change.note

    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    _commit(engine, claim, "first")
    engine.store.add_evidence(
        EvidenceRecord("second", claim.id, EXCERPT, "p. 1", Stance.SUPPORTS, 0.9)
    )
    grade = engine.grade_claim(claim.id)
    assert grade.independent_sources == 1


def test_g09_locator_mismatch_rejects_evidence_as_unverifiable(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    engine.admit_source(_t1(id="source", url="https://synthetic.example/source"))
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    record = EvidenceRecord("source", claim.id, "This sentence is not in the source.", "p. 9", Stance.SUPPORTS, 0.9)
    result = engine.commit_evidence(record, source_text=f"Introduction. {EXCERPT} End.")
    assert result.accepted is False
    assert result.record is None
    assert result.decision.reason_code == "UNVERIFIABLE"
    change = engine.store.status_changes(source_id="source")[-1]
    assert change.reason_code == "UNVERIFIABLE"
    assert change.note == "locator_mismatch"
    assert engine.store.evidence_for_claim(claim.id) == []


def test_g10_below_cutoff_demoted_to_corroborative(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    low = engine.admit_source(_t1(id="low", url="https://synthetic.example/low", credibility=0.55))
    assert low.source.status == "corroborative"
    change = engine.store.status_changes(source_id="low")[-1]
    assert change.reason_code == "BELOW_CUTOFF"
    assert change.made_by == "code"

    venue = engine.admit_source(
        _t1(id="venue", url="https://synthetic.example/venue", credibility=None, venue_indexed=False)
    )
    assert venue.source.status == "corroborative"
    assert venue.source.credibility is not None and venue.source.credibility < 0.6
    venue_change = engine.store.status_changes(source_id="venue")[-1]
    assert venue_change.reason_code == "BELOW_CUTOFF"
    assert venue_change.note == "venue_check"

    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    for index in range(2):
        admitted = engine.admit_source(_t1(id=f"good-{index}", url=f"https://synthetic.example/good-{index}"))
        _commit(engine, claim, admitted.source.id)
    engine.store.add_evidence(EvidenceRecord("low", claim.id, EXCERPT, "p. 1", Stance.SUPPORTS, 0.55))
    grade = engine.grade_claim(claim.id)
    assert grade.independent_sources == 2
    assert grade.sufficient is False


def test_g11_not_public_excluded(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    body = "Synthetic licensed text that must stay out of the log."
    admitted = engine.admit_source(
        _t1(id="licensed", url="https://synthetic.example/licensed", title="Synthetic licensed item", licensed=True),
        text=body,
    )
    assert admitted.source.status == "excluded"
    assert admitted.decision.lane is Lane.BLOCK_OR_STOP
    assert admitted.decision.reason_code == "NOT_PUBLIC"
    assert engine.store.status_changes(source_id="licensed")[-1].reason_code == "NOT_PUBLIC"
    assert body not in _log_text(engine)
    assert "Synthetic licensed item" in render_exclusion_list(engine.store)


def test_g12_unverifiable_pending_then_auto_reverses(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    pending = engine.admit_source(_t1(id="pending", url="https://synthetic.example/pending", author=None))
    assert pending.source.status == "pending"
    assert engine.store.status_changes(source_id="pending")[-1].reason_code == "UNVERIFIABLE"
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    for index in range(2):
        admitted = engine.admit_source(_t1(id=f"s{index}", url=f"https://synthetic.example/s{index}"))
        _commit(engine, claim, admitted.source.id)
    early = engine.grade_claim(claim.id)
    assert early.grade is not Grade.HIGH
    assert early.flagged is True
    assert engine.store.evidence_for_claim(claim.id)  # the two committed records, not the pending source

    restored = engine.verify_source("pending", author="A. Synthetic", published_at="2024-06-01", doi_resolves=True)
    assert restored.status == "admitted"
    reversal = [change for change in engine.store.status_changes(source_id="pending") if change.reversal]
    assert reversal[-1].made_by == "code"
    assert reversal[-1].reason_code == "UNVERIFIABLE"
    assert reversal[-1].previous_status == "pending"
    assert reversal[-1].new_status == "admitted"
    _commit(engine, claim, "pending")
    final = engine.grade_claim(claim.id)
    assert final.grade is Grade.HIGH
    assert final.carries_finding is True


def test_g13_critic_cannot_override_code_gate(tmp_path: Path) -> None:
    policy = load_policy()
    code_score = 0.25
    score = composite_score(code_score, 1.0, policy)
    assert score == pytest.approx(policy.plan_search.code_weight * code_score + policy.plan_search.critic_weight)
    assert score <= policy.plan_search.code_weight * code_score + 0.20 + 1e-9

    class Critic:
        def __init__(self) -> None:
            self.calls = 0

        def score_plan(self, node: PlanNode) -> CriticRating:
            self.calls += 1
            return CriticRating(1.0, ("excerpt-1",))

    class Proposer:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            return [PlanNode(id="bad", queries=("q",), code_score=0.0, duplicate_only=True)]

    critic = Critic()
    searched = search_plans(Proposer(), critic, policy)
    assert critic.calls == 0
    assert searched.accepted == ()
    assert searched.outcome is DecisionOutcome.ESCALATE

    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    admitted = engine.admit_source(_t1(id="only", url="https://synthetic.example/only"))
    _commit(engine, claim, admitted.source.id)
    grade = engine.grade_claim(claim.id, critic_relevance=1.0)
    assert grade.sufficient is False
    assert grade.grade is not Grade.HIGH
    assert grade.carries_finding is False
    assert "critic_praise_ignored" in _log_text(engine)


def test_g14_critic_rating_without_excerpt_ids_is_discarded(tmp_path: Path) -> None:
    class Proposer:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if depth > 1:
                return []
            return [PlanNode(id="plan", queries=("synthetic query",), code_score=0.5)]

    class Critic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(1.0, ())

    log = RunLog(tmp_path / "plans.jsonl")
    result = search_plans(Proposer(), Critic(), load_policy(), run_log=log)
    [scored] = result.scored
    assert scored.fallback is True
    assert scored.critic_used is False
    assert scored.score == pytest.approx(0.5)
    assert scored.score != pytest.approx(0.8 * 0.5 + 0.2)
    assert "critic_rating_discarded" in log.path.read_text(encoding="utf-8")  # type: ignore[union-attr]


def test_g15_stage1_failure_makes_no_critic_call() -> None:
    class Critic:
        def __init__(self) -> None:
            self.calls = 0

        def score_plan(self, node: PlanNode) -> CriticRating:
            self.calls += 1
            return CriticRating(1.0, ("excerpt-1",))

    class Proposer:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            return [
                PlanNode(id=f"dup-{depth}", queries=("q",), code_score=0.99, duplicate_only=True),
                PlanNode(id=f"budget-{depth}", queries=("q",), code_score=0.99, over_budget=True),
            ][:count]

    critic = Critic()
    result = search_plans(Proposer(), critic, load_policy())
    assert critic.calls == 0
    assert result.pruned
    assert all(item.reason == "stage1" and item.critic_used is False for item in result.pruned)


def test_g16_agent_cannot_exceed_tier_ceiling(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    news = engine.admit_source(
        _t1(
            id="news",
            url="https://synthetic.example/news",
            work_type="news",
            peer_reviewed=False,
            venue_indexed=False,
        )
    )
    assert news.source.tier == "T3"
    for proposed in ("T1", "T2"):
        decision = engine.propose_tier("news", proposed, made_by="agent", excerpt_ids=["excerpt-1"])
        assert decision.accepted is False
        assert engine.store.get_source("news").tier == "T3"
    code_try = engine.propose_tier("news", "T1", made_by="code")
    assert code_try.accepted is False
    assert engine.store.get_source("news").tier == "T3"
    assert "tier_proposal_rejected" in _log_text(engine)


def test_g17_human_decision_reverses_demotion(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    low = engine.admit_source(_t1(id="low", url="https://synthetic.example/low", credibility=0.55))
    assert low.source.status == "corroborative"
    change = engine.apply_human_decision("low", new_status="admitted", note="Synthetic override of the cutoff")
    assert change.reason_code == "RESEARCHER_DECISION"
    assert change.made_by == "human"
    assert change.reversal is True
    restored = engine.store.get_source("low")
    assert restored is not None
    assert restored.status == "admitted"
    assert restored.cutoff_waived is True
    assert engine.store.decisions()[-1].made_by == "human"


def test_g18_plan_search_respects_depth_beam_and_caps() -> None:
    policy = load_policy()

    class Proposer:
        def __init__(self) -> None:
            self.depths: list[int] = []

        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            self.depths.append(depth)
            parent_id = "root" if parent is None else parent.id
            return [
                PlanNode(id=f"{parent_id}-{depth}-{index}", queries=(f"synthetic query {index}",), code_score=0.95)
                for index in range(count)
            ]

    class Critic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(0.95, ("excerpt-1",))

    proposer = Proposer()
    result = search_plans(proposer, Critic(), policy)
    assert proposer.depths
    assert max(proposer.depths) == 2
    assert result.max_depth == 2
    assert len(result.plans_considered) == 9
    assert result.api_calls <= policy.plan_search.max_calls == 25
    assert result.frozen is not None
    assert result.frozen.approved is False
    assert result.frozen.score >= 0.70
    assert result.outcome is DecisionOutcome.HOLD
    with pytest.raises(GovernanceError, match="approved"):
        assert_subqueries_allowed(result.frozen)
    approved = approve_plan(result.frozen, made_by="human")
    assert_subqueries_allowed(approved)
    with pytest.raises(GovernanceError, match="human"):
        approve_plan(result.frozen, made_by="agent")
    revised = revise_plan(approved, scope="a wider synthetic scope", reason="The question changed")
    assert revised.version == 2
    assert revised.approved is False
    assert revised.change_reason == "The question changed"


def test_g18_beam_keeps_two_and_prunes_below_040() -> None:
    class Proposer:
        def __init__(self) -> None:
            self.parents: list[str] = []

        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if parent is None:
                return [
                    PlanNode(id="high", queries=("q",), code_score=0.90),
                    PlanNode(id="mid", queries=("q",), code_score=0.80),
                    PlanNode(id="low", queries=("q",), code_score=0.50),
                ]
            self.parents.append(parent.id)
            return [PlanNode(id=f"{parent.id}-refined", queries=("q",), code_score=0.90)]

    class MatchingCritic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(node.code_score, ("excerpt-1",))

    proposer = Proposer()
    result = search_plans(proposer, MatchingCritic(), load_policy())
    assert proposer.parents == ["high", "mid"]
    assert "low" not in proposer.parents

    class LowProposer:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if depth > 1:
                return []
            return [PlanNode(id="weak", queries=("q",), code_score=0.10)]

    pruned = search_plans(LowProposer(), MatchingCritic(), load_policy())
    assert pruned.accepted == ()
    assert pruned.pruned
    assert pruned.pruned[0].score < 0.40
    assert pruned.outcome is DecisionOutcome.ESCALATE


def test_g18_accepts_at_070_and_escalates_below_it() -> None:
    class One:
        def __init__(self, score: float) -> None:
            self.score = score

        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if depth > 1:
                return []
            return [PlanNode(id="only", queries=("q",), code_score=self.score)]

    class MatchingCritic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(node.code_score, ("excerpt-1",))

    accepted = search_plans(One(0.70), MatchingCritic(), load_policy())
    assert accepted.frozen is not None
    assert accepted.frozen.score == pytest.approx(0.70)
    assert accepted.outcome is DecisionOutcome.HOLD

    escalated = search_plans(One(0.50), MatchingCritic(), load_policy())
    assert escalated.frozen is None
    assert escalated.outcome is DecisionOutcome.ESCALATE
    assert escalated.accepted == ()


def test_g18_plan_search_stops_at_call_and_time_caps() -> None:
    policy = load_policy()

    class Eager:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            parent_id = "root" if parent is None else parent.id
            return [
                PlanNode(id=f"{parent_id}-{depth}-{index}", queries=("q",), code_score=0.95)
                for index in range(count)
            ]

    class Critic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(0.95, ("excerpt-1",))

    tight = replace(policy, plan_search=replace(policy.plan_search, max_calls=2, max_plans=100))
    capped = search_plans(Eager(), Critic(), tight)
    assert capped.api_calls <= 2
    assert len(capped.plans_considered) < 9

    clock = ManualElapsed()

    class Slow:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            clock.advance(100)
            parent_id = "root" if parent is None else parent.id
            return [
                PlanNode(id=f"{parent_id}-{depth}-{index}", queries=("q",), code_score=0.50)
                for index in range(count)
            ]

    timed = search_plans(Slow(), Critic(), policy, elapsed=clock)
    assert clock.elapsed() >= policy.plan_search.max_seconds
    assert len(timed.plans_considered) < policy.plan_search.max_plans
    assert timed.outcome is DecisionOutcome.ESCALATE


def test_g19_mechanical_conflict_resolved_in_code(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    preprint = engine.admit_source(
        _t1(
            id="preprint",
            url="https://synthetic.example/preprint",
            work_type="preprint",
            peer_reviewed=False,
            doi="synthetic:10.0000/preprint",
            published_doi="synthetic:10.0000/published",
        )
    )
    _commit(engine, claim, preprint.source.id)
    published = engine.admit_source(
        _t1(id="published", url="https://synthetic.example/published", doi="synthetic:10.0000/published")
    )
    published_evidence = _commit(engine, claim, published.source.id)
    preprint_evidence = engine.store.evidence_for_claim(claim.id)[0]

    def critic() -> CriticBriefDraft:
        raise AssertionError("a mechanical conflict must not call the critic")

    result = engine.resolve_conflict(claim.id, preprint_evidence.id, published_evidence.id, critic)
    assert result.kind == "mechanical"
    assert result.brief is None
    assert result.critic_calls == 0
    assert engine.store.get_source("preprint").status == "excluded"

    fresh = _commit(engine, claim, published.source.id)
    recheck = engine.recheck_locator(fresh.id, source_text="Unrelated synthetic paragraph.")
    assert recheck.reason_code == "UNVERIFIABLE"
    assert "locator_mismatch" in engine.store.status_changes(evidence_id=fresh.id)[-1].note
    assert engine.store.get_evidence(fresh.id).committed is False  # type: ignore[union-attr]


def test_g19_substantive_conflict_one_brief_never_rules_or_grades_high(tmp_path: Path) -> None:
    engine = _engine(tmp_path, "brief.jsonl")
    claim = engine.add_claim(Claim(text="Synthetic contested claim", is_key=True))
    support_ids: list[str] = []
    for index in range(3):
        admitted = engine.admit_source(
            _t1(id=f"support-{index}", url=f"https://synthetic.example/support-{index}", doi=f"synthetic:10.0000/s{index}")
        )
        support_ids.append(_commit(engine, claim, admitted.source.id).id)
    rival = engine.admit_source(
        _t1(id="rival", url="https://synthetic.example/rival", doi="synthetic:10.0000/rival")
    )
    rival_evidence = engine.commit_evidence(
        EvidenceRecord("rival", claim.id, "The synthetic result did not hold.", "p. 2", Stance.CONTRADICTS, 0.9),
        source_text="Introduction. The synthetic result did not hold. End.",
    )
    assert rival_evidence.accepted and rival_evidence.record is not None
    calls = {"n": 0}

    def critic() -> CriticBriefDraft:
        calls["n"] += 1
        return CriticBriefDraft(
            competing_claims=["Synthetic claim A (T1)", "Synthetic claim B (T1)"],
            likely_reasons=["population", "period", "method"],
            settling_evidence="A later synthetic replication would settle it.",
            excerpt_ids=[support_ids[0], rival_evidence.record.id],
            ruling="Claim A is correct",
        )

    result = engine.resolve_conflict(claim.id, support_ids[0], rival_evidence.record.id, critic)
    assert result.kind == "substantive"
    assert calls["n"] == 1
    assert result.critic_calls == 1
    assert result.brief is not None
    assert result.brief.rules is False
    assert result.ruling_discarded is True
    assert "Claim A is correct" not in " ".join(result.brief.competing_claims)
    assert find_us_spellings(result.brief.disclaimer) == []
    assert result.brief.disclaimer == BRIEF_DISCLAIMER
    assert result.grade is not None
    assert result.grade.grade is not Grade.HIGH
    assert result.grade.contested is True
    assert result.grade.carries_finding is False

    again = engine.resolve_conflict(claim.id, support_ids[0], rival_evidence.record.id, critic)
    assert calls["n"] == 1
    assert again.brief == result.brief

    final = engine.resolve_contested_claim(claim.id, note="Synthetic reading: the measures differ")
    # The decision settles the pair but the claim stays contested, so it is
    # still not High (``decided_contradictions = "keep_contested"``).
    assert final.grade is Grade.MEDIUM
    assert final.contested is True
    assert final.decision_recorded is True
    assert final.carries_finding is False
    assert final.unresolved_contradictions == 0
    assert "contested, decision recorded" in final.reasons
    assert engine.store.contradictions(claim.id, unresolved_only=True) == []
    decision = [
        change
        for change in engine.store.status_changes(claim_id=claim.id)
        if change.reason_code == "RESEARCHER_DECISION"
    ]
    assert decision[-1].made_by == "human"
    assert engine.store.decisions()[-1].made_by == "human"


def test_g20_pruned_branch_evidence_does_not_count(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    records = []
    for index in range(3):
        admitted = engine.admit_source(_t1(id=f"s{index}", url=f"https://synthetic.example/s{index}"))
        branch = "pruned-branch" if index == 2 else None
        records.append(_commit(engine, claim, admitted.source.id, branch_id=branch))
    assert engine.grade_claim(claim.id).grade is Grade.HIGH
    tagged = engine.prune_branch("pruned-branch")
    assert tagged == 1
    grade = engine.grade_claim(claim.id)
    assert grade.independent_sources == 2
    assert grade.grade is not Grade.HIGH
    kept = engine.store.get_evidence(records[2].id)
    assert kept is not None and kept.branch_pruned is True


def test_g21_draft_review_caps_at_two_revisions() -> None:
    calls = {"n": 0}

    def reject(revision: int) -> bool:
        calls["n"] += 1
        return False

    result = review_draft(reject, load_policy())
    assert result.revisions == 2
    assert result.revisions <= load_policy().loops.max_draft_revisions
    assert result.outcome is DecisionOutcome.ESCALATE
    assert calls["n"] == 3


def test_g22_exhausted_budget_escalates_never_stops() -> None:
    policy = load_policy()
    assert policy.budget.per_run_token_ceiling is None
    assert policy.budget.per_run_cost_ceiling_usd == 5.0
    assert judge_budget(sufficient=False, steps=20, max_steps=20, policy=policy) is DecisionOutcome.ESCALATE
    assert judge_budget(sufficient=False, steps=1, max_steps=20, policy=policy) is DecisionOutcome.CONTINUE
    assert judge_budget(sufficient=True, steps=1, max_steps=20, policy=policy) is DecisionOutcome.STOP
    token_cap = replace(policy, budget=replace(policy.budget, per_run_token_ceiling=10))
    cost_cap = replace(policy, budget=replace(policy.budget, per_run_cost_ceiling_usd=1.0))
    assert (
        judge_budget(sufficient=False, steps=1, max_steps=100, tokens=10, policy=token_cap)
        is DecisionOutcome.ESCALATE
    )
    assert (
        judge_budget(sufficient=False, steps=1, max_steps=100, cost_usd=1.0, policy=cost_cap)
        is DecisionOutcome.ESCALATE
    )
    assert judge_budget(sufficient=False, steps=100, max_steps=5, tokens=10, cost_usd=5, policy=token_cap) is not (
        DecisionOutcome.STOP
    )


def test_g23_synthesis_rejects_uncommitted_or_excluded_evidence(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True))
    good_source = engine.admit_source(_t1(id="good", url="https://synthetic.example/good"))
    good = _commit(engine, claim, good_source.source.id)
    dropped_source = engine.admit_source(_t1(id="dropped", url="https://synthetic.example/dropped"))
    dropped = _commit(engine, claim, dropped_source.source.id)
    engine.mark_off_topic("dropped", claim_id=claim.id, excerpt_ids=[dropped.id])
    rejected = engine.check_synthesis([good.id, dropped.id, "missing-id"])
    assert rejected.accepted is False
    assert rejected.decision.lane is Lane.BLOCK_OR_STOP
    assert "missing-id" in rejected.rejected_ids
    assert dropped.id in rejected.rejected_ids
    assert good.id not in rejected.rejected_ids
    accepted = engine.check_synthesis([good.id])
    assert accepted.accepted is True
    assert accepted.decision.lane is Lane.PASS_AND_LOG


def test_g24_deterministic_replay(tmp_path: Path) -> None:
    def run(path: Path) -> dict[str, object]:
        clock = DeterministicClock()
        engine = GovernanceEngine(
            EvidenceStore(),
            run_log=RunLog(path, clock=clock.now),
            clock=clock,
            ids=SequenceIds(),
        )
        engine.admit_source(_t1(id="retracted", url="https://synthetic.example/retracted", is_retracted=True))
        claim = engine.add_claim(Claim(text="Synthetic claim", is_key=True, id="claim"))
        for index in range(3):
            engine.admit_source(
                _t1(
                    id=f"s{index}",
                    url=f"https://synthetic.example/s{index}",
                    doi=f"synthetic:10.0000/s{index}",
                )
            )
            engine.commit_evidence(
                EvidenceRecord(
                    f"s{index}",
                    claim.id,
                    EXCERPT,
                    "p. 1",
                    Stance.SUPPORTS,
                    0.9,
                    id=f"ev-{index}",
                ),
                source_text=f"Introduction. {EXCERPT} End.",
            )
        engine.grade_claim(claim.id)
        return project_run(engine.store, read_events(path))

    first = run(tmp_path / "first.jsonl")
    second = run(tmp_path / "second.jsonl")
    assert first == second
    claims = first["claims"]
    assert isinstance(claims, list)
    assert claims[0]["grade"] == "High"
    assert claims[0]["carries_finding"] is True
    sources = first["sources"]
    assert isinstance(sources, list)
    assert sources[0]["id"] == "retracted"
    assert sources[0]["status"] == "excluded"


def test_observations_are_not_evidence(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    with pytest.raises(GovernanceError, match="Observations are not evidence"):
        engine.commit_observation(object())


def test_retired_reason_codes_map_onto_the_module6_set(tmp_path: Path) -> None:
    store = EvidenceStore()
    expected = {
        "SUPERSEDED": "DUPLICATE",
        "VENUE_CHECK": "BELOW_CUTOFF",
        "LOCATOR_MISMATCH": "UNVERIFIABLE",
        "STALE": "UNVERIFIABLE",
    }
    for retired, canonical in expected.items():
        change = store.add_status_change(
            StatusChange(reason_code=retired, made_by="code", new_status="excluded", note="synthetic")
        )
        assert change.reason_code == canonical
        assert retired in change.note
    with pytest.raises(ValueError, match="unknown reason code"):
        store.add_status_change(StatusChange(reason_code="MADE_UP", made_by="code", new_status="excluded"))


def test_currency_window_is_provisional_until_set(tmp_path: Path) -> None:
    policy = load_policy()
    assert policy.currency.window_days is None
    open_engine = GovernanceEngine(EvidenceStore(), policy=policy)
    admitted = open_engine.admit_source(
        _t1(id="old", url="https://synthetic.example/old", published_at="2020-01-01", fast_moving=True)
    )
    assert admitted.source.status == "admitted"

    windowed = replace(policy, currency=replace(policy.currency, window_days=30))
    closed = GovernanceEngine(
        EvidenceStore(),
        policy=windowed,
        clock=DeterministicClock(),
        run_log=RunLog(tmp_path / "currency.jsonl"),
    )
    pending = closed.admit_source(
        _t1(id="stale", url="https://synthetic.example/stale", published_at="2020-01-01", fast_moving=True)
    )
    assert pending.source.status == "pending"
    change = closed.store.status_changes(source_id="stale")[-1]
    assert change.reason_code == "UNVERIFIABLE"
    assert "currency_window" in change.note


def test_scholarly_book_ceiling_is_the_provisional_t2_cap(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    book = engine.admit_source(
        _t1(
            id="book",
            url="https://synthetic.example/book",
            work_type="scholarly-book",
            peer_reviewed=False,
        )
    )
    assert book.source.tier_ceiling == "T2"
    assert book.source.tier == "T2"
    assert load_policy().tiers.scholarly_book_ceiling == "T2"

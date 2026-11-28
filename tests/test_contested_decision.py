"""A recorded decision on a genuine contradiction keeps the claim contested.

`record_decision` used to clear the contest, so the report's Findings read
"Contested: no" although the researcher had asked to keep the claim
contested. All data is synthetic. No live calls.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from krios.evidence_store import Claim, Decision, EvidenceRecord, EvidenceStore, Source, Stance
from krios.governance.engine import CriticBriefDraft, GovernanceEngine
from krios.governance.grades import Grade, decision_kept_contested
from krios.policy import load_policy
from krios.run_log import RunLog
from krios.shuriken.report_html import _chips_for
from krios.shuriken.report_view import _decisions, contested_label

EXCERPT = "The synthetic result held across the sample."


def _source(sid: str) -> Source:
    return Source(
        url=f"https://synthetic.example/{sid}",
        title="Synthetic study",
        publisher="Synthetic Press",
        published_at="2024-06-01",
        author="A. Synthetic",
        work_type="journal-article",
        venue="Synthetic Journal",
        peer_reviewed=True,
        venue_indexed=True,
        credibility=0.9,
        doi_resolves=True,
        doi=f"synthetic:10.0000/{sid}",
        id=sid,
    )


def _engine(tmp_path: Path, policy=None) -> GovernanceEngine:
    return GovernanceEngine(EvidenceStore(), policy=policy, run_log=RunLog(tmp_path / "run.jsonl"))


def _contested_claim(engine: GovernanceEngine) -> tuple[Claim, list[str], str]:
    claim = engine.add_claim(Claim(text="Synthetic contested claim", is_key=True))
    supports: list[str] = []
    for index in range(3):
        admitted = engine.admit_source(_source(f"support-{index}"))
        result = engine.commit_evidence(
            EvidenceRecord(admitted.source.id, claim.id, EXCERPT, "p. 1", Stance.SUPPORTS, 0.9),
            source_text=f"Introduction. {EXCERPT} End.",
        )
        assert result.accepted and result.record is not None
        supports.append(result.record.id)
    engine.admit_source(_source("rival"))
    rival = engine.commit_evidence(
        EvidenceRecord("rival", claim.id, "The synthetic result did not hold.", "p. 2", Stance.CONTRADICTS, 0.9),
        source_text="Introduction. The synthetic result did not hold. End.",
    )
    assert rival.accepted and rival.record is not None
    return claim, supports, rival.record.id


def _brief(left: str, right: str, calls: dict[str, int]):
    def critic() -> CriticBriefDraft:
        calls["n"] += 1
        return CriticBriefDraft(
            competing_claims=["Synthetic position A", "Synthetic position B"],
            likely_reasons=["outcome measure"],
            settling_evidence="A synthetic study using both measures would settle it.",
            excerpt_ids=[left, right],
        )

    return critic


def test_decision_keeps_claim_contested_and_below_high(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim, supports, rival = _contested_claim(engine)
    calls = {"n": 0}
    engine.resolve_conflict(claim.id, supports[0], rival, _brief(supports[0], rival, calls))
    assert engine.grade_claim(claim.id).decision_recorded is False

    result = engine.resolve_contested_claim(claim.id, note="Synthetic: the outcome measures differ")
    assert result.contested is True
    assert result.decision_recorded is True
    assert result.grade is Grade.MEDIUM
    assert result.carries_finding is False
    assert result.flagged is True
    assert decision_kept_contested(engine.store, claim.id)
    stored = engine.store.get_claim(claim.id)
    assert stored is not None and stored.contested is True and stored.grade == "Medium"
    # The pair is settled, so it is not waiting on a card.
    assert engine.store.contradictions(claim.id, unresolved_only=True) == []

    # The same pair does not reopen: no second brief and no unresolved row.
    again = engine.resolve_conflict(claim.id, supports[0], rival, _brief(supports[0], rival, calls))
    assert calls["n"] == 1
    assert engine.store.contradictions(claim.id, unresolved_only=True) == []
    assert again.grade is None or again.grade.grade is not Grade.HIGH

    # Deciding again writes nothing new and stays contested.
    decisions_before = len(engine.store.decisions())
    repeat = engine.resolve_contested_claim(claim.id, note="Synthetic: the outcome measures differ")
    assert len(engine.store.decisions()) == decisions_before
    assert repeat.contested is True and repeat.grade is not Grade.HIGH


def test_clear_policy_restores_the_earlier_behavior(tmp_path: Path) -> None:
    base = load_policy()
    policy = replace(base, loops=replace(base.loops, decided_contradictions="clear"))
    engine = _engine(tmp_path, policy=policy)
    claim, supports, rival = _contested_claim(engine)
    engine.resolve_conflict(claim.id, supports[0], rival, _brief(supports[0], rival, {"n": 0}))
    result = engine.resolve_contested_claim(claim.id, note="Synthetic: the outcome measures differ")
    assert result.contested is False
    assert result.decision_recorded is False
    assert result.grade is Grade.HIGH
    assert not decision_kept_contested(engine.store, claim.id)


def test_policy_default_is_keep_contested() -> None:
    assert load_policy().loops.decided_contradictions == "keep_contested"


def test_contested_label_and_chip_name_the_recorded_decision() -> None:
    assert contested_label(False, False) == "no"
    assert contested_label(True, False) == "yes"
    assert contested_label(True, True) == "yes, decision recorded"
    chips = _chips_for("Medium", True, True, True)
    assert "Contested · decision recorded" in chips
    assert "Not contested" not in chips
    assert "Contested</span>" in _chips_for("Low", True, True)


def test_identical_decision_lines_are_listed_once() -> None:
    store = EvidenceStore()
    claim = store.add_claim(Claim(text="Synthetic claim", is_key=True))
    note = "Accept flagged: the synthetic evidence is thin"
    store.add_decision(Decision(description=note, made_by="human", rationale=note, claim_id=claim.id))
    store.add_decision(Decision(description=note, made_by="human", rationale=f"  {note} ", claim_id=claim.id))
    store.add_decision(Decision(description=note, made_by="human", rationale=note, claim_id=None))
    store.add_decision(Decision(description="Another note", made_by="human", rationale="Another note", claim_id=claim.id))
    store.add_decision(Decision(description=note, made_by="agent", rationale=note, claim_id=claim.id))
    listed = [(item.rationale, item.claim_id) for item in _decisions(store)]
    assert listed == [(note, claim.id), (note, None), ("Another note", claim.id)]
    # The store keeps every row.
    assert len(store.decisions()) == 5

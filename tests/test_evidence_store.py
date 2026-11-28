from __future__ import annotations

import sqlite3

import pytest

from krios.evidence_store import (
    Claim,
    Contradiction,
    Decision,
    EvidenceRecord,
    EvidenceStore,
    SearchLog,
    Source,
    Stance,
)


def test_round_trip_evidence(store: EvidenceStore) -> None:
    src = store.add_source(Source(url="https://example.org/a", title="A", credibility=0.8))
    claim = store.add_claim(Claim(text="X causes Y", is_key=True))
    ev = store.add_evidence(
        EvidenceRecord(
            source_id=src.id,
            claim_id=claim.id,
            excerpt="X was shown to cause Y.",
            locator="p. 4, para 2",
            stance=Stance.SUPPORTS,
            credibility=0.8,
        )
    )
    [got] = store.evidence_for_claim(claim.id)
    assert got == ev
    assert got.stance is Stance.SUPPORTS
    assert store.get_source(src.id) == src
    assert store.claims(key_only=True) == [claim]


def test_evidence_requires_existing_source_and_claim(store: EvidenceStore) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        store.add_evidence(
            EvidenceRecord(
                source_id="missing", claim_id="missing", excerpt="e", locator="l",
                stance=Stance.NEUTRAL, credibility=0.5,
            )
        )


def test_evidence_validation(store: EvidenceStore) -> None:
    src = store.add_source(Source(url="u"))
    claim = store.add_claim(Claim(text="c"))
    with pytest.raises(ValueError):
        store.add_evidence(EvidenceRecord(src.id, claim.id, "e", "l", Stance.SUPPORTS, 1.5))
    with pytest.raises(ValueError):
        store.add_evidence(EvidenceRecord(src.id, claim.id, "  ", "l", Stance.SUPPORTS, 0.5))


def test_contradiction_lifecycle(store: EvidenceStore) -> None:
    s1 = store.add_source(Source(url="u1"))
    s2 = store.add_source(Source(url="u2"))
    claim = store.add_claim(Claim(text="c", is_key=True))
    e1 = store.add_evidence(EvidenceRecord(s1.id, claim.id, "yes", "l1", Stance.SUPPORTS, 0.9))
    e2 = store.add_evidence(EvidenceRecord(s2.id, claim.id, "no", "l2", Stance.CONTRADICTS, 0.9))
    c = store.add_contradiction(Contradiction(claim.id, e1.id, e2.id, "conflict"))
    assert [x.id for x in store.contradictions(claim.id, unresolved_only=True)] == [c.id]
    store.resolve_contradiction(c.id, "human: e2 uses outdated data")
    assert store.contradictions(claim.id, unresolved_only=True) == []
    [resolved] = store.contradictions(claim.id)
    assert resolved.resolved is True
    with pytest.raises(KeyError):
        store.resolve_contradiction("nope", "x")


def test_search_log_and_decisions(store: EvidenceStore) -> None:
    store.log_search(SearchLog(query="x causes y", tool="web", result_count=3))
    assert store.has_searched("x causes y")
    assert not store.has_searched("other")
    store.add_decision(Decision(description="exclude blog posts", made_by="human"))
    [d] = store.decisions()
    assert d.made_by == "human"

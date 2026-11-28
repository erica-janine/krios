from __future__ import annotations

from krios.evidence_store import (
    Claim,
    Contradiction,
    EvidenceRecord,
    EvidenceStore,
    Source,
    Stance,
)
from krios.sufficiency import SufficiencyConfig, check_sufficiency


def _support(store: EvidenceStore, claim: Claim, source: Source, cred: float = 0.8) -> EvidenceRecord:
    return store.add_evidence(
        EvidenceRecord(source.id, claim.id, "supporting text", "sec 1", Stance.SUPPORTS, cred)
    )


def test_no_key_claims_is_not_sufficient(store: EvidenceStore) -> None:
    assert check_sufficiency(store).sufficient is False


def test_two_independent_credible_sources_is_not_sufficient(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    _support(store, claim, store.add_source(Source(url="a", credibility=0.9)))
    _support(store, claim, store.add_source(Source(url="b", credibility=0.9)))
    report = check_sufficiency(store)
    assert not report.sufficient
    assert report.assessments[0].independent_sources == 2
    assert report.assessments[0].carries_finding is False


def test_three_independent_credible_sources_is_sufficient(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    for url in ("a", "b", "c"):
        _support(store, claim, store.add_source(Source(url=url, credibility=0.9)))
    report = check_sufficiency(store)
    assert report.sufficient
    assert report.assessments[0].independent_sources == 3
    assert report.assessments[0].grade == "High"
    assert report.assessments[0].carries_finding is True


def test_one_source_is_insufficient(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    _support(store, claim, store.add_source(Source(url="a")))
    report = check_sufficiency(store)
    assert not report.sufficient
    assert "need 3" in report.insufficient[0].reasons[0]


def test_non_independent_sources_count_once(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    for url in ("a", "b", "c"):
        _support(store, claim, store.add_source(Source(url=url, independence_group="wire-1")))
    report = check_sufficiency(store)
    assert not report.sufficient
    assert report.assessments[0].independent_sources == 1


def test_low_credibility_excluded(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    _support(store, claim, store.add_source(Source(url="a")), cred=0.9)
    _support(store, claim, store.add_source(Source(url="b")), cred=0.9)
    _support(store, claim, store.add_source(Source(url="c")), cred=0.3)
    assert not check_sufficiency(store).sufficient
    assert check_sufficiency(store, SufficiencyConfig(min_credibility=0.2)).sufficient


def test_unresolved_contradiction_blocks_until_resolved(store: EvidenceStore) -> None:
    claim = store.add_claim(Claim(text="c", is_key=True))
    e1 = _support(store, claim, store.add_source(Source(url="a")))
    _support(store, claim, store.add_source(Source(url="b")))
    _support(store, claim, store.add_source(Source(url="b2")))
    s3 = store.add_source(Source(url="c"))
    e3 = store.add_evidence(EvidenceRecord(s3.id, claim.id, "no", "p1", Stance.CONTRADICTS, 0.8))
    con = store.add_contradiction(Contradiction(claim.id, e1.id, e3.id))
    report = check_sufficiency(store)
    assert not report.sufficient
    assert report.insufficient[0].unresolved_contradictions == 1
    store.resolve_contradiction(con.id, "human reviewed")
    assert check_sufficiency(store).sufficient

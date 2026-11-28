"""Fixes for governance defects found by the golden-set runs (Nov 2026).

Each test names the bug it covers. All data is synthetic.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from krios.evidence_store import Claim, EvidenceRecord, EvidenceStore, Source, Stance, StatusChange
from krios.governance.engine import GovernanceEngine
from krios.governance.grades import Grade
from krios.governance.replay import DeterministicClock, SequenceIds
from krios.policy import load_policy
from krios.providers.mock import MockLLM
from krios.run_log import RunLog
from krios.shuriken.agents.extractor import ExtractorEvaluator, same_claim
from krios.shuriken.budget import ENVELOPE_BUDGET, BudgetExceeded, RunMeter
from krios.shuriken.controller import Phase, open_session
from krios.shuriken.coverage import DIRECT_ANSWER_CARD_SENTENCE, assess_direct_answer
from krios.shuriken.envelope import DETAIL_SPEND_HOLD, envelope_spend, envelope_status_lines
from krios.shuriken.report import non_cited_sources
from krios.shuriken.report_html import _excluded_row
from krios.shuriken.report_view import ExcludedView, _excluded_markdown, biblio_from_source
from krios.shuriken.retrieval.fixtures import load_fixture_adapters
from tests.test_p3 import (
    CLAIM,
    CONTRA,
    EXCERPT,
    QUERY,
    QUESTION,
    _extract,
    _follow,
    _keep,
    _open,
    _pack,
    _plan,
    _row,
    _score,
)
from tests.test_recovery import FOLLOW, _conflict_session

# -- shared ---------------------------------------------------------------------


def _engine(tmp_path: Path | None = None) -> GovernanceEngine:
    log = RunLog(tmp_path / "events.jsonl") if tmp_path is not None else None
    return GovernanceEngine(EvidenceStore(), run_log=log, clock=DeterministicClock(), ids=SequenceIds())


def _journal(source_id: str, **extra: object) -> Source:
    base: dict[str, object] = {
        "id": source_id,
        "url": f"https://synthetic.example/{source_id}",
        "title": f"Synthetic study {source_id}",
        "author": "A. Synthetic",
        "published_at": "2024-06-01",
        "work_type": "journal-article",
        "venue": "Synthetic Journal",
        "peer_reviewed": True,
        "venue_indexed": True,
        "doi": f"synthetic:10.0000/{source_id}",
        "doi_resolves": True,
    }
    base.update(extra)
    return Source(**base)  # type: ignore[arg-type]


def _commit(engine: GovernanceEngine, source_id: str, claim_id: str, stance: Stance = Stance.SUPPORTS) -> str:
    record = EvidenceRecord(
        source_id=source_id,
        claim_id=claim_id,
        excerpt=EXCERPT,
        locator="p. 2",
        stance=stance,
        credibility=1.0,
        id=engine.ids(),
    )
    result = engine.commit_evidence(record, source_text=f"Intro. {EXCERPT} End.")
    assert result.accepted and result.record is not None
    return result.record.id


def _events(session) -> list[dict[str, object]]:
    assert session.engine.log is not None and session.engine.log.path is not None
    text = session.engine.log.path.read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


# -- bug 1: tier overwrite ------------------------------------------------------


def test_per_excerpt_proposals_keep_the_best_tier_earned(tmp_path: Path) -> None:
    """Three sources were proposed T2 on the direct claim and T3 on the side
    claim, ended at T3, and the direct claim graded Low (TIER3_ONLY)."""
    engine = _engine(tmp_path)
    direct = engine.add_claim(Claim(text="Spacing improves recall.", is_key=True, id="direct"))
    side = engine.add_claim(Claim(text="The spacing benefit varies with lag.", is_key=True, id="side"))
    for sid in ("tier-a", "tier-b", "tier-c"):
        engine.admit_source(_journal(sid))
        first = _commit(engine, sid, direct.id)
        engine.propose_tier(sid, "T2", made_by="agent", excerpt_ids=[first], keep_best=True)
        second = _commit(engine, sid, side.id, Stance.NEUTRAL)
        decision = engine.propose_tier(sid, "T3", made_by="agent", excerpt_ids=[second], keep_best=True)
        assert decision.accepted and decision.tier == "T2"
        stored = engine.store.get_source(sid)
        assert stored is not None and stored.tier == "T2" and stored.tier_earned == "T2"
    assert engine.grade_claim(direct.id).grade is Grade.HIGH
    log = (tmp_path / "events.jsonl").read_text(encoding="utf-8")
    assert "tier_kept_best" in log


def test_first_proposal_replaces_the_starting_tier_and_the_critic_still_demotes() -> None:
    engine = _engine()
    engine.add_claim(Claim(text="c", is_key=True, id="c"))
    engine.admit_source(_journal("s1"))
    assert engine.store.get_source("s1").tier == "T1"  # type: ignore[union-attr]
    ev = _commit(engine, "s1", "c")
    # The metadata ceiling start (T1) is not "earned"; the first proposal sets the tier.
    assert engine.propose_tier("s1", "T2", made_by="agent", excerpt_ids=[ev], keep_best=True).tier == "T2"
    # A Critic tier challenge is a deliberate re-rating and still lowers it.
    assert engine.propose_tier("s1", "T3", made_by="agent", excerpt_ids=[ev]).tier == "T3"
    assert engine.store.get_source("s1").tier_earned == "T3"  # type: ignore[union-attr]
    # The ceiling still caps a per-excerpt proposal.
    engine.admit_source(_journal("p1", work_type="preprint", peer_reviewed=False))
    ev2 = _commit(engine, "p1", "c")
    assert engine.propose_tier("p1", "T1", made_by="agent", excerpt_ids=[ev2], keep_best=True).accepted is False


def test_extractor_proposes_with_keep_best(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    claim_a = engine.add_claim(Claim(text="Claim A holds.", is_key=True, id="a"))
    claim_b = engine.add_claim(Claim(text="Claim B holds.", is_key=True, id="b"))
    source = engine.admit_source(_journal("s1")).source
    text = f"Intro. {EXCERPT} End."
    for claim, tier in ((claim_a, "T2"), (claim_b, "T3")):
        reply = json.dumps(_extract(claim=claim.text, tier=tier))
        ExtractorEvaluator(engine, MockLLM(by_source={"s1": reply}), concurrency=1).extract(claim, [(source, text)])
    assert engine.store.get_source("s1").tier == "T2"  # type: ignore[union-attr]


def test_old_store_files_gain_the_tier_earned_column(tmp_path: Path) -> None:
    import sqlite3

    path = tmp_path / "old.sqlite"
    store = EvidenceStore(path)
    store.close()
    conn = sqlite3.connect(path)
    conn.execute("ALTER TABLE sources DROP COLUMN tier_earned")
    conn.commit()
    conn.close()
    reopened = EvidenceStore(path)
    reopened.add_source(_journal("s1"))
    assert reopened.get_source("s1").tier_earned is None  # type: ignore[union-attr]
    reopened.close()


# -- bug 2: independence count readout --------------------------------------------


def test_insufficient_card_says_what_the_gate_counted(tmp_path: Path) -> None:
    """A card listed 32 excerpts from 7 T2 sources, but only 2 supported
    the claim (2 contradicted, 3 were neutral). The gate was right; the card
    read as if 7 counted. The card now orders supports first and says so."""
    session, _adapters, _client = _pack(
        tmp_path, {"plan:depth=1:parent=root": {"plans": [_plan()]}, "critic:plan": _score()}, name="card"
    )
    engine = session.engine
    claim = engine.add_claim(Claim(text=CLAIM, is_key=True, id="claim-x"))
    stances = [Stance.SUPPORTS, Stance.SUPPORTS, Stance.CONTRADICTS, Stance.CONTRADICTS, Stance.NEUTRAL]
    for index, stance in enumerate(stances):
        sid = f"t2-{index}"
        engine.admit_source(_journal(sid))
        ev = _commit(engine, sid, claim.id, stance)
        engine.propose_tier(sid, "T2", made_by="agent", excerpt_ids=[ev], keep_best=True)
    grade = engine.grade_claim(claim.id)
    assert grade.independent_sources == 2 and grade.grade is Grade.MEDIUM
    session._mark_insufficient(grade)
    card = _open(session, "insufficient_evidence")
    assert "2 independent supporting T1 or T2 source group(s) of 3 needed" in card.uncertainty
    assert "2 contradicting and 1 neutral source(s)" in card.uncertainty
    first_two = [engine.store.get_evidence(item).stance for item in card.evidence_ids[:2]]  # type: ignore[union-attr]
    assert first_two == [Stance.SUPPORTS, Stance.SUPPORTS]


# -- bugs 3 and 4: synthesis accounting -------------------------------------------


def test_unextracted_source_is_held_and_the_draft_reconciles(tmp_path: Path) -> None:
    """An admitted T1 source had every extractor reply rejected
    as claim_mismatch, sat admitted with no reason code, and every draft
    failed ``unaccounted_sources``. Code now holds it before drafting."""
    from tests.test_p4 import _accept_review, _counts, _draft, _start, _tasks

    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    rows.append(_row("s4", QUERY, EXCERPT))
    tasks = _tasks(
        **{"synthesize:revision=0": _draft(), "critic:draft": _accept_review()},
        **{f"critic:tier:s{index}": _keep() for index in range(1, 5)},
    )
    sources = {f"s{index}": _extract() for index in range(1, 4)}
    sources["s4"] = _extract(claim="A wholly different claim about something else.")
    session, _adapters, _client = _start(tmp_path, tasks, sources, rows, "unextracted")
    store = session.engine.store
    assert session.phase is Phase.REPORTED
    source = store.get_source("s4")
    assert source is not None and source.status == "pending"
    change = store.status_changes(source_id="s4")[-1]
    assert change.reason_code == "UNVERIFIABLE" and change.note == "no_committed_excerpt"
    names = [event["event"] for event in _events(session)]
    assert "draft_rejected" not in names
    accounting = [event for event in _events(session) if event["event"] == "synthesis_accounting"]
    assert accounting and accounting[0]["held_source_ids"] == ["s4"]
    report = (session.run_dir / "report.md").read_text(encoding="utf-8")
    retrieved, cited_n, excluded, unaccounted = _counts(report)
    assert unaccounted == 0 and retrieved == cited_n + excluded
    assert "UNVERIFIABLE (no_committed_excerpt)" in report


def test_same_claim_folds_spelling_and_typography_but_not_wording() -> None:
    claim = "Automation bias reduces how often people override AI recommendations, as organized studies show."
    assert same_claim("automation bias reduces how often people override AI recommendations, as organised studies show", claim)
    assert same_claim("Automation bias reduces how often people override AI recommendations,  as organized studies show.", claim)
    assert not same_claim("Automation bias increases how often people override AI recommendations.", claim)


# -- bug 5: envelope boundary ($1.82 against $1.50) ----------------------------------


def test_meter_refuses_calls_past_the_envelope_window() -> None:
    meter = RunMeter()
    meter.cost_usd = 1.0
    meter.envelope_ceiling_usd = 1.5
    meter.check()
    meter.cost_usd = 1.5
    try:
        meter.check()
    except BudgetExceeded as exc:
        assert exc.code == ENVELOPE_BUDGET
    else:  # pragma: no cover - the assertion is the point
        raise AssertionError("the envelope window did not stop the call")
    meter.envelope_ceiling_usd = None
    meter.check()


def test_envelope_readout_counts_follow_up_rounds_only() -> None:
    envelope = {"budget_usd": 1.5, "follow_up_cost_usd": 1.0, "follow_up_spent_usd": 0.9}
    # Synthesis after the rounds pushed the run to $3.26; the envelope stays at $0.90.
    assert envelope_spend(envelope, cost_usd=3.26) == 0.9
    assert "envelope_spend_usd: 0.9000/1.5000" in envelope_status_lines(envelope, cost_usd=3.26)
    envelope["follow_up_window_start_usd"] = 3.0
    assert round(envelope_spend(envelope, cost_usd=3.2), 4) == 1.1
    legacy = {"budget_usd": 1.5, "follow_up_cost_usd": 1.0}
    assert envelope_spend(legacy, cost_usd=2.5) == 1.5


def test_follow_up_round_stops_at_the_envelope_boundary(tmp_path: Path) -> None:
    rows = [_row("s1", QUERY, EXCERPT), _row("s2", QUERY, EXCERPT)]
    follow_ids = [f"f{index}" for index in range(1, 6)]
    rows.extend(_row(sid, "synthetic follow up one", EXCERPT) for sid in follow_ids)
    tasks: dict[str, object] = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        "follow-up:round=1": _follow("synthetic follow up one"),
        **{f"critic:tier:{sid}": _keep() for sid in ["s1", "s2", *follow_ids]},
    }
    sources = {sid: _extract() for sid in ["s1", "s2", *follow_ids]}
    scripts = tmp_path / "scripts.json"
    fixtures = tmp_path / "fixtures.json"
    scripts.write_text(json.dumps({"tasks": tasks, "sources": sources}), encoding="utf-8")
    fixtures.write_text(json.dumps({"openalex": rows}), encoding="utf-8")
    client = MockLLM(
        by_task={key: json.dumps(value) for key, value in tasks.items()},
        by_source={key: json.dumps(value) for key, value in sources.items()},
        usage=(1000, 1000),
    )
    policy = load_policy()
    policy = replace(policy, extraction=replace(policy.extraction, max_concurrency=1))
    session = open_session(
        tmp_path / "run",
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        adapters=load_fixture_adapters(fixtures),
        policy=policy,
        fixtures_path=str(fixtures),
        scripts_path=str(scripts),
    )
    session.start(QUESTION)
    budget = 0.06
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=budget)
    names = [event["event"] for event in _events(session)]
    assert "envelope_boundary_stop" in names
    assert "budget_escalated" not in names
    spent = envelope_spend(session.envelope, cost_usd=session.meter.cost_usd)
    # At most one in-flight call past the cap (concurrency 1), not a whole round.
    assert budget <= spent < budget + 0.02
    card = _open(session, "insufficient_evidence")
    assert DETAIL_SPEND_HOLD in card.uncertainty
    # Paid-for extractions from the cut-off round are kept; only unread sources are held.
    with_evidence = {record.source_id for record in session.engine.store.evidence()}
    read = [sid for sid in follow_ids if sid in with_evidence]
    unread = [sid for sid in follow_ids if sid not in with_evidence]
    assert read and unread
    for sid in read:
        assert session.engine.store.get_source(sid).status == "admitted"
    held = [session.engine.store.get_source(sid) for sid in unread]
    assert all(item is not None and item.status == "pending" for item in held)
    notes = {session.engine.store.status_changes(source_id=sid)[-1].note for sid in unread}
    assert notes == {"not_extracted_envelope_budget"}


# -- bug 6: settled contradictions (three rounds of cards) ------------------------


def test_new_pair_on_a_decided_claim_is_attached_as_a_qualifier(tmp_path: Path) -> None:
    session, _client = _conflict_session(tmp_path, "qualify", follow_rows=[_row("s5", FOLLOW, CONTRA)])
    session.start(QUESTION)
    session.approve("Scope is right")
    first = _open(session, "genuine_contradiction")
    session.decide(first.id, "record_decision", "The two results describe different periods")
    # No second brief and no second card: s5 is no stronger than the settled s4.
    assert session.critic.brief_calls == 1
    assert not [card for card in session.cards if card.trigger == "genuine_contradiction" and card.status == "open"]
    rows = session.engine.store.contradictions(first.claim_id)
    qualifiers = [row for row in rows if row.description == "qualifier under a recorded decision"]
    assert len(qualifiers) == 1 and qualifiers[0].resolved
    assert "The two results describe different periods" in qualifiers[0].resolution_note
    assert session.engine.store.get_evidence(qualifiers[0].evidence_b_id).source_id == "s5"  # type: ignore[union-attr]
    assert "contradiction_qualified" in [event["event"] for event in _events(session)]


def test_materially_new_pairs_are_batched_into_one_card(tmp_path: Path) -> None:
    """s4 (the settled contradictor) is a preprint capped at T2. s5 and s6 are
    T1 journal articles, so they outrank it and are materially new. They ride
    on one card, and one decision resolves both."""
    session, _client = _conflict_session(
        tmp_path,
        "batch",
        follow_rows=[_row("s5", FOLLOW, CONTRA), _row("s6", FOLLOW, CONTRA)],
    )
    # Make the first contradictor a preprint (T2 ceiling).
    fixtures = Path(session.fixtures_path)
    data = json.loads(fixtures.read_text(encoding="utf-8"))
    for row in data["openalex"]:
        if row["source"]["id"] == "s4":
            row["source"]["work_type"] = "preprint"
            row["source"]["peer_reviewed"] = False
    fixtures.write_text(json.dumps(data), encoding="utf-8")
    session.adapters = load_fixture_adapters(fixtures)
    session.start(QUESTION)
    session.approve("Scope is right")
    first = _open(session, "genuine_contradiction")
    assert session.engine.store.get_source("s4").tier == "T2"  # type: ignore[union-attr]
    session.decide(first.id, "record_decision", "Different periods")
    second = _open(session, "genuine_contradiction")
    assert second.id != first.id
    contradictors = {
        session.engine.store.get_evidence(item).source_id  # type: ignore[union-attr]
        for item in second.evidence_ids
        if session.engine.store.get_evidence(item).stance is Stance.CONTRADICTS  # type: ignore[union-attr]
    }
    assert contradictors == {"s5", "s6"}
    assert "materially new" in second.uncertainty
    assert session.critic.brief_calls == 2
    session.decide(second.id, "record_decision", "A stronger study, recorded as a real conflict")
    assert not session.engine.store.contradictions(second.claim_id, unresolved_only=True)
    assert not [card for card in session.cards if card.trigger == "genuine_contradiction" and card.status == "open"]


# -- bug 7: duplicate notes in the report ----------------------------------------


def test_duplicate_exclusions_show_their_notes() -> None:
    store = EvidenceStore()
    store.add_source(_journal("dup-a-pre", status="excluded"))
    store.add_status_change(
        StatusChange(
            reason_code="DUPLICATE",
            made_by="code",
            new_status="excluded",
            source_id="dup-a-pre",
            note="superseded_by_published_version:dup-a",
        )
    )
    [line] = non_cited_sources(store, set())
    assert line.note == "superseded_by_published_version:dup-a"
    source = store.get_source("dup-a-pre")
    assert source is not None
    view = ExcludedView(
        source_id=line.source_id,
        title=line.title,
        status=line.status,
        reason_code="DUPLICATE",
        biblio=biblio_from_source(source),
        note=line.note,
    )
    assert "DUPLICATE (superseded_by_published_version:dup-a)" in _excluded_markdown(view)
    assert "superseded_by_published_version:dup-a" in _excluded_row(view)
    store.close()


# -- bug 8: plan breadth (all four first-version plans) -------------------------------


def test_direct_answer_check_flags_side_branch_plans() -> None:
    automation_question = "Does automation bias reduce how often people override AI recommendations?"
    assert not assess_direct_answer(
        automation_question,
        [
            "The effect of automation bias on override frequency is conditional: algorithm aversion "
            "and accountability can increase overriding, so the direction depends on context."
        ],
    ).answered
    assert assess_direct_answer(
        automation_question,
        [
            "Direct answer: primary empirical studies indicate that automation bias reduces how often "
            "people override AI recommendations, including when those recommendations are wrong.",
            "Secondary claim: the size of the reduction is moderated by accountability.",
        ],
    ).answered
    confidence_question = (
        "Does reinforcement learning from human feedback (RLHF) make the token-probability confidence "
        "of large language models less well calibrated?"
    )
    mechanism = (
        "Biases in the reward signal towards high-confidence answers are a mechanism by which RLHF "
        "makes token-probability confidence less well calibrated."
    )
    direct = (
        "Primary empirical studies comparing base models with their RLHF-tuned counterparts show that "
        "RLHF tends to make token-probability confidence less well calibrated, although the size of the "
        "effect varies by model and task."
    )
    assert not assess_direct_answer(confidence_question, [mechanism]).answered
    assert assess_direct_answer(confidence_question, [mechanism, direct]).answered
    spacing_question = "Does spaced flashcard practice improve delayed recall in adult learners?"
    assert not assess_direct_answer(
        spacing_question,
        [
            "The benefit of spaced flashcard practice for adult delayed recall depends on the ratio of "
            "spacing gap to retention interval."
        ],
    ).answered


def test_plan_card_flags_a_plan_with_no_direct_answer(tmp_path: Path) -> None:
    side = _plan(claim="The effect of a synthetic practice on recall depends on the dose and the schedule.")
    session, _adapters, _client = _pack(
        tmp_path, {"plan:depth=1:parent=root": {"plans": [side]}, "critic:plan": _score()}, name="side"
    )
    session.start(QUESTION)
    card = _open(session, "plan_approval")
    assert DIRECT_ANSWER_CARD_SENTENCE.strip() in card.uncertainty
    assert "direct_answer" in [event.get("check") for event in _events(session)]

    good, _adapters, _client = _pack(
        tmp_path, {"plan:depth=1:parent=root": {"plans": [_plan()]}, "critic:plan": _score()}, name="good"
    )
    good.start(QUESTION)
    assert "direct_answer_missing" not in _open(good, "plan_approval").uncertainty

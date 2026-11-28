"""Recovery for the live-005 failures.

Contradiction cards are not reopened for a pair the researcher already
decided. Decide is idempotent. A provider error saves state and can be
retried. A source with no text is NO_TEXT, not OFF_TOPIC. A work with no
DOI can be resolved by title and year, or by an arXiv, ACL, or OpenAlex id.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from krios.cli import main
from krios.evidence_store import Claim, EvidenceStore, Source
from krios.governance.engine import GovernanceEngine
from krios.governance.replay import read_events
from krios.http import HttpError, HttpResponse, MapTransport
from krios.providers.errors import is_provider_failure
from krios.providers.mock import MockLLM
from krios.shuriken.controller import open_session
from krios.shuriken.retrieval.resolve import (
    ResolvedWork,
    fetch_crossref_abstract,
    fetch_openalex_abstract,
    lookup_crossref,
    lookup_openalex,
)
from tests.test_p3 import (
    CONTRA,
    EXCERPT,
    QUERY,
    QUESTION,
    _events,
    _extract,
    _follow,
    _keep,
    _open,
    _pack,
    _plan,
    _row,
    _score,
)

PARROTS = "On the Dangers of Stochastic Parrots"
HELM = "Holistic Evaluation of Language Models"
FOLLOW = "synthetic follow up one"


def test_provider_failure_is_not_a_rejected_output() -> None:
    assert is_provider_failure(HttpError("credit balance too low", status=400, detail="credit balance too low"))
    assert is_provider_failure("HttpError")
    assert is_provider_failure("LLMConfigError: Anthropic request failed with status 400")
    assert not is_provider_failure("ExtractorSchemaError: missing excerpt")
    assert not is_provider_failure("mock provider has no scripted response for this prompt")


def test_malformed_output_stays_rejected_and_a_provider_error_is_retryable(tmp_path: Path) -> None:
    from krios.governance.replay import DeterministicClock, SequenceIds
    from krios.run_log import RunLog
    from krios.shuriken.agents.extractor import ExtractorEvaluator

    engine = GovernanceEngine(
        EvidenceStore(),
        run_log=RunLog(tmp_path / "extract.jsonl"),
        clock=DeterministicClock(),
        ids=SequenceIds(),
    )
    claim = engine.add_claim(Claim(text="A synthetic practice improves recall.", is_key=True, id="claim"))
    source = engine.admit_source(
        Source(
            id="s1",
            url="https://synthetic.example/s1",
            title="Synthetic study s1",
            author="A. Synthetic",
            published_at="2024-06-01",
            work_type="journal-article",
            venue="Synthetic Journal",
            peer_reviewed=True,
            venue_indexed=True,
            doi="synthetic:10.0000/s1",
            doi_resolves=True,
        )
    ).source
    text = f"Introduction. {EXCERPT} End of the synthetic source."

    class Boom(MockLLM):
        def complete(self, prompt: str, **kwargs: object) -> object:
            raise HttpError(
                "POST api.anthropic.com failed with status 400: credit balance too low",
                status=400,
                detail="credit balance too low",
            )

    [failed] = ExtractorEvaluator(engine, Boom(), concurrency=1).extract(claim, [(source, text)])
    assert failed.accepted is False
    assert failed.reason == "provider_error"
    log = (tmp_path / "extract.jsonl").read_text(encoding="utf-8")
    assert "extractor_call_failed" in log
    assert "extractor_output_rejected" not in log

    extra = json.loads(_dump(_extract()))
    extra["grade"] = "High"
    [rejected] = ExtractorEvaluator(engine, MockLLM(by_source={"s1": json.dumps(extra)}), concurrency=1).extract(
        claim, [(source, text)]
    )
    assert rejected.reason == "malformed"
    assert "extractor_output_rejected" in (tmp_path / "extract.jsonl").read_text(encoding="utf-8")


def test_resolved_pair_is_not_reopened_and_a_new_source_is(tmp_path: Path) -> None:
    quiet, client = _conflict_session(tmp_path, "quiet", follow_rows=[_row("s3", FOLLOW, EXCERPT)])
    quiet.start(QUESTION)
    quiet.approve("Scope is right")
    card = _open(quiet, "genuine_contradiction")
    prompts = [str(call["prompt"]) for call in client.calls if "Task: critic:brief" in str(call["prompt"])]
    assert prompts
    assert EXCERPT in prompts[0]
    assert CONTRA in prompts[0]
    assert "Title: Synthetic study s1" in prompts[0]
    assert "Title: Synthetic study s4" in prompts[0]
    assert "Excerpt:" in prompts[0]
    assert quiet.critic.brief_calls == 1
    decisions = len(quiet.engine.store.decisions())
    events = _events(quiet).count("researcher_decision")
    quiet.decide(card.id, "record_decision", "The two results describe different periods")
    assert quiet.critic.brief_calls == 1
    assert _open_count(quiet, "genuine_contradiction") == 0
    assert quiet.phase.value == "ready_for_synthesis"
    quiet.decide(card.id, "record_decision", "Say it again")
    assert "already resolved" in quiet.notice
    assert len(quiet.engine.store.decisions()) == decisions + 1
    assert _events(quiet).count("researcher_decision") == events + 1

    fresh, _fresh_client = _conflict_session(tmp_path, "fresh", follow_rows=[_row("s5", FOLLOW, CONTRA)])
    # The pre-fix behavior, one card per new pair, is still available as policy.
    fresh.policy = replace(fresh.policy, loops=replace(fresh.policy.loops, settled_contradictions="card"))
    fresh.start(QUESTION)
    fresh.approve("Scope is right")
    first = _open(fresh, "genuine_contradiction")
    fresh.decide(first.id, "record_decision", "The two results describe different periods")
    assert fresh.critic.brief_calls == 2
    reopened = _open(fresh, "genuine_contradiction")
    assert reopened.id != first.id
    assert reopened.prior_decision == "The two results describe different periods"
    assert "earlier decision" in reopened.uncertainty
    assert reopened.brief is not None
    assert reopened.brief.get("prior_decision") == "The two results describe different periods"
    assert "s5" in {fresh.engine.store.get_evidence(item).source_id for item in reopened.evidence_ids}  # type: ignore[union-attr]


def test_llm_error_saves_state_and_resume_stops_at_a_blocking_card(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    session, client = _conflict_session(tmp_path, "crash", follow_rows=[])

    class BoomTier(MockLLM):
        def complete(self, prompt: str, **kwargs: object):
            if "Task: critic:tier:" in prompt.split("<untrusted_data>", 1)[0]:
                raise HttpError("credit balance too low", status=400, detail="credit balance too low")
            return super().complete(prompt, **kwargs)

    session.critic.client.inner = BoomTier(by_task=client.by_task, by_source=client.by_source)  # type: ignore[attr-defined]
    session.start(QUESTION)
    with pytest.raises(HttpError):
        session.approve("Scope is right")
    raw = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    assert raw["question"] == QUESTION
    assert raw["id_counter"] == session.id_source.issued
    assert raw["id_counter"] > 0
    highest = _max_id(session.run_dir)
    assert raw["id_counter"] >= highest

    held, held_client = _conflict_session(tmp_path, "held", follow_rows=[])
    held.start(QUESTION)
    held.approve("Scope is right")
    assert _open(held, "genuine_contradiction")
    calls = len(held_client.calls)
    view_notice = held.resume().notice
    assert "decide" in view_notice
    assert _open(held, "genuine_contradiction")
    assert len(held_client.calls) == calls
    assert main(["resume", "--run-dir", str(held.run_dir)]) == 0
    printed = capsys.readouterr().out
    assert "notice:" in printed
    assert "decide" in printed


def test_resume_reconciles_a_resolved_card_and_the_id_counter(tmp_path: Path) -> None:
    session, _client = _conflict_session(tmp_path, "reconcile", follow_rows=[])
    session.start(QUESTION)
    session.approve("Scope is right")
    card = _open(session, "genuine_contradiction")
    session.decide(card.id, "record_decision", "The two results describe different periods")
    issued = session.id_source.issued
    decisions = len(session.engine.store.decisions())
    raw = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    raw["id_counter"] = 1
    raw["phase"] = "hold"
    for item in raw["cards"]:
        if item["id"] == card.id:
            item["status"] = "open"
            item["choice"] = None
            item["reason"] = None
    (session.run_dir / "state.json").write_text(json.dumps(raw), encoding="utf-8")
    session.engine.store.close()
    reloaded = open_session(
        session.run_dir,
        researcher_client=MockLLM(),
        critic_client=MockLLM(),
        extractor_client=MockLLM(),
        adapters=[],
        policy=session.policy,
        fixtures_path=session.fixtures_path,
        scripts_path=session.scripts_path,
    )
    assert reloaded.id_source.issued == 1
    reloaded.resume()
    assert reloaded.id_source.issued >= issued
    restored = next(item for item in reloaded.cards if item.id == card.id)
    assert restored.status == "resolved"
    assert restored.reason == "The two results describe different periods"
    assert len(reloaded.engine.store.decisions()) == decisions
    assert _open_count(reloaded, "genuine_contradiction") == 0


def test_reextract_retries_a_provider_error_inside_the_budget(tmp_path: Path) -> None:
    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
    }
    sources = {f"s{index}": _extract() for index in range(1, 4)}
    client = _Flaky(_tasks(tasks), _tasks(sources))
    session, _adapters, _same = _pack(tmp_path, tasks, sources, rows, name="flaky")
    session.extractor.client.inner = client  # type: ignore[attr-defined]
    session.researcher.client.inner = client  # type: ignore[attr-defined]
    session.critic.client.inner = client  # type: ignore[attr-defined]
    session.synthesizer.client.inner = client  # type: ignore[attr-defined]
    session.start(QUESTION)
    session.approve("Scope is right")
    assert session.retryable_pairs
    assert session.engine.store.evidence() == []
    assert "extractor_call_failed" in _events(session)
    client.fail_sources = False
    session.reextract()
    assert session.engine.store.evidence()
    assert not session.retryable_pairs
    again = len(client.calls)
    session.meter.cost_usd = 5.0
    session.retryable_pairs.add("claim\ts1")
    session.extracted.discard("s1")
    claim_id = session.plan["claim_ids"][0]  # type: ignore[index]
    session.extracted_pairs.discard(f"{claim_id}\ts1")
    session.reextract()
    assert len(client.calls) == again
    assert "budget" in session.notice


def test_missing_text_is_held_as_no_text_unless_an_abstract_is_fetched(tmp_path: Path) -> None:
    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    blank = _row("blank", QUERY, "", title="Synthetic study of recall practice")
    blank["text"] = ""
    rows.append(blank)
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
    }
    sources = {f"s{index}": _extract() for index in range(1, 4)}
    session, _adapters, client = _pack(tmp_path, tasks, sources, rows, name="notext")
    session.start(QUESTION)
    session.approve("Scope is right")
    stored = session.engine.store.get_source("blank")
    assert stored is not None
    assert stored.status == "pending"
    change = session.engine.store.status_changes(source_id="blank")[-1]
    assert change.reason_code == "NO_TEXT"
    assert change.reason_code != "OFF_TOPIC"
    assert "Source-Id: blank" not in "\n".join(str(call["prompt"]) for call in client.calls)
    assert session.engine.store.claims()[0].grade == "High"

    fetched, _fetched_adapters, fetched_client = _pack(
        tmp_path, tasks, {**sources, "blank": _extract()}, rows, name="abstract"
    )
    fetched.abstract_fetcher = lambda source: (
        f"A synthetic practice improves recall. {EXCERPT}" if source.id == "blank" else ""
    )
    fetched.start(QUESTION)
    fetched.approve("Scope is right")
    kept = fetched.engine.store.get_source("blank")
    assert kept is not None
    assert kept.status == "admitted"
    assert any(record.source_id == "blank" for record in fetched.engine.store.evidence())
    assert "abstract_fetched" in _events(fetched)
    assert "Source-Id: blank" in "\n".join(str(call["prompt"]) for call in fetched_client.calls)


def test_title_lookup_and_alternate_ids_clear_an_unverifiable_work(tmp_path: Path) -> None:
    engine = GovernanceEngine(EvidenceStore(), run_log=None)
    unresolved = engine.admit_source(
        _known(
            "missing",
            title="A synthetic paper with no resolvable doi",
            doi="10.0000/missing",
            doi_resolves=False,
        )
    )
    assert unresolved.source.status == "pending"
    assert "doi" in engine.store.status_changes(source_id="missing")[-1].note

    openalex = engine.admit_source(
        _known(
            "oa",
            title="A synthetic paper identified by its openalex id",
            doi="10.0000/openalex-gap",
            doi_resolves=False,
            work_id="https://openalex.org/W3160853185",
        )
    )
    assert openalex.source.status == "admitted"

    arxiv = engine.admit_source(
        _known(
            "helm",
            title="A synthetic paper identified by its arxiv id",
            url="https://arxiv.org/abs/2211.09110",
            doi="10.0000/arxiv-gap",
            doi_resolves=False,
        )
    )
    assert arxiv.source.status == "admitted"

    anthology = engine.admit_source(
        _known(
            "acl",
            title="A synthetic anthology paper about recall",
            url="https://aclanthology.org/2021.acl-long.1",
            doi="10.0000/acl-gap",
            doi_resolves=False,
        )
    )
    assert anthology.source.status == "admitted"

    resolver = GovernanceEngine(EvidenceStore(), run_log=None)
    pending = resolver.admit_source(
        _known("parrots", title=PARROTS, author=None, doi=None, doi_resolves=None, published_at="2021-03-01")
    )
    assert pending.source.status == "pending"
    restored = resolver.apply_work_resolution(
        "parrots",
        doi="10.1145/3442188.3445922",
        openalex_id="https://openalex.org/W3160853185",
        author="Emily M. Bender; Timnit Gebru",
        published_at="2021-03-01",
    )
    assert restored.status == "admitted"
    assert restored.doi == "10.1145/3442188.3445922"
    again = resolver.apply_work_resolution(
        "parrots",
        doi="10.1145/3442188.3445922",
        author="Emily M. Bender; Timnit Gebru",
        published_at="2021-03-01",
    )
    assert again.status == "admitted"
    assert resolver.store.decisions() == []

    openalex_hit = lookup_openalex(PARROTS, 2021, _openalex_transport(), mailto="you@example.com")
    assert openalex_hit is not None
    assert openalex_hit.doi == "10.1145/3442188.3445922"
    assert openalex_hit.openalex_id == "https://openalex.org/W3160853185"
    assert openalex_hit.author is not None and "Bender" in openalex_hit.author
    abstract = fetch_openalex_abstract(
        Source(url="https://openalex.org/W3160853185", title=PARROTS, work_id="https://openalex.org/W3160853185"),
        _openalex_transport(),
        mailto="you@example.com",
    )
    assert abstract == "Language models can be too big"

    crossref_hit = lookup_crossref(HELM, 2022, _crossref_transport())
    assert crossref_hit is not None
    assert crossref_hit.arxiv_id == "2211.09110"
    assert crossref_hit.author is not None and "Liang" in crossref_hit.author
    crossref_text = fetch_crossref_abstract(
        Source(url="https://arxiv.org/abs/2211.09110", title=HELM, doi="10.48550/arxiv.2211.09110"),
        _crossref_transport(),
    )
    assert "evaluated across scenarios" in crossref_text

    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    parrots = _row("parrots", QUERY, "", title=PARROTS, author=None, doi=None, published_at="2021-03-01")
    parrots["text"] = ""
    parrots["source"]["doi_resolves"] = None
    rows.append(parrots)
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
        "critic:tier:parrots": _keep(),
    }
    sources = {f"s{index}": _extract() for index in range(1, 4)}
    sources["parrots"] = _extract()
    session, _adapters, _client = _pack(tmp_path, tasks, sources, rows, name="parrots")

    def resolve(source: Source) -> ResolvedWork | None:
        if source.title == PARROTS:
            return ResolvedWork(
                doi="10.1145/3442188.3445922",
                openalex_id="https://openalex.org/W3160853185",
                author="Emily M. Bender",
                published_at="2021-03-01",
                abstract=f"A synthetic practice improves recall. {EXCERPT}",
            )
        return None

    session.work_resolver = resolve
    session.start(QUESTION)
    session.approve("Scope is right")
    stored = session.engine.store.get_source("parrots")
    assert stored is not None
    assert stored.status == "admitted"
    assert stored.doi == "10.1145/3442188.3445922"
    assert "identifier_resolved" in _events(session)


def _conflict_session(tmp_path: Path, name: str, *, follow_rows: list[dict[str, object]]):
    rows = [_row("s1", QUERY, EXCERPT), _row("s2", QUERY, EXCERPT), _row("s4", QUERY, CONTRA)]
    rows.extend(follow_rows)
    source_ids = ["s1", "s2", "s4", *[str(row["source"]["id"]) for row in follow_rows]]  # type: ignore[index]
    tasks: dict[str, object] = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        "follow-up:round=1": _follow(FOLLOW),
        "critic:brief": {
            "competing_claims": ["The synthetic result held.", "The synthetic result did not hold."],
            "likely_reasons": ["The studies use different periods."],
            "settling_evidence": "A later synthetic study that uses one shared period would settle it.",
            "excerpt_ids": ["brief-left", "brief-right"],
        },
        **{f"critic:tier:{sid}": _keep() for sid in source_ids},
    }
    sources = {sid: _extract() for sid in source_ids}
    sources["s4"] = _extract(excerpt=CONTRA, stance="contradicts")
    for row in follow_rows:
        sid = str(row["source"]["id"])  # type: ignore[index]
        if CONTRA in str(row["text"]):
            sources[sid] = _extract(excerpt=CONTRA, stance="contradicts")
    session, _adapters, client = _pack(tmp_path, tasks, sources, rows, name=name)
    return session, client


def _known(source_id: str, **extra: object) -> Source:
    base: dict[str, object] = {
        "id": source_id,
        "url": f"https://synthetic.example/{source_id}",
        "title": PARROTS,
        "author": "A. Synthetic",
        "published_at": "2021-03-01",
        "work_type": "journal-article",
        "venue": "Synthetic Journal",
        "peer_reviewed": True,
        "venue_indexed": True,
        "doi_resolves": False,
    }
    base.update(extra)
    return Source(**base)  # type: ignore[arg-type]


def _openalex_transport() -> MapTransport:
    work = {
        "id": "https://openalex.org/W3160853185",
        "display_name": PARROTS,
        "publication_year": 2021,
        "publication_date": "2021-03-01",
        "doi": "https://doi.org/10.1145/3442188.3445922",
        "authorships": [
            {"author": {"display_name": "Emily M. Bender"}},
            {"author": {"display_name": "Timnit Gebru"}},
        ],
        "abstract_inverted_index": {"Language": [0], "models": [1], "can": [2], "be": [3], "too": [4], "big": [5]},
        "primary_location": {"landing_page_url": "https://dl.acm.org/doi/10.1145/3442188.3445922"},
    }
    body = json.dumps({"results": [work]}).encode("utf-8")
    one = json.dumps(work).encode("utf-8")
    return MapTransport(
        {
            "/works": HttpResponse(200, body),
            "/works/W3160853185": HttpResponse(200, one),
        }
    )


def _crossref_transport() -> MapTransport:
    item = {
        "title": [HELM],
        "DOI": "10.48550/arxiv.2211.09110",
        "URL": "https://arxiv.org/abs/2211.09110",
        "author": [{"given": "Percy", "family": "Liang"}],
        "issued": {"date-parts": [[2022, 11, 16]]},
        "abstract": "<jats:p>Language models can be evaluated across scenarios.</jats:p>",
    }
    listing = json.dumps({"message": {"items": [item]}}).encode("utf-8")
    one = json.dumps({"message": item}).encode("utf-8")
    return MapTransport(
        {
            "/works": HttpResponse(200, listing),
            "/works/10.48550/arxiv.2211.09110": HttpResponse(200, one),
        }
    )


def _open_count(session, trigger: str) -> int:
    return sum(1 for card in session.cards if card.trigger == trigger and card.status == "open")


def _max_id(run_dir: Path) -> int:
    best = 0
    for event in read_events(run_dir / "events.jsonl"):
        best = max(best, _walk_ids(event))
    return best


def _walk_ids(value: object) -> int:
    best = 0
    if isinstance(value, str) and value.startswith("id-") and value[3:].isdigit():
        return int(value[3:])
    if isinstance(value, dict):
        for item in value.values():
            best = max(best, _walk_ids(item))
    elif isinstance(value, list):
        for item in value:
            best = max(best, _walk_ids(item))
    return best


def _dump(value: object) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value)


def _tasks(payload: dict[str, object]) -> dict[str, str]:
    return {key: _dump(value) for key, value in payload.items()}


class _Flaky(MockLLM):
    def __init__(self, by_task: dict[str, str], by_source: dict[str, str]) -> None:
        super().__init__(by_task=by_task, by_source=by_source)
        self.fail_sources = True

    def complete(self, prompt: str, **kwargs: object):
        header = prompt.split("<untrusted_data>", 1)[0]
        if self.fail_sources and "Source-Id:" in header:
            raise HttpError(
                "POST api.anthropic.com failed with status 400: credit balance too low",
                status=400,
                detail="credit balance too low",
            )
        return super().complete(prompt, **kwargs)

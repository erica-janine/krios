"""Retrieval adapters, normalization, and P1 dedupe. No live network."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from krios.evidence_store import EvidenceStore, Source
from krios.governance.engine import GovernanceEngine
from krios.governance.reasons import ReasonCode
from krios.http import HttpResponse, MapTransport, NetworkDisabled
from krios.run_log import RunLog
from krios.shuriken.retrieval.dedupe import MultiAdapterSearch, dedupe_works
from krios.shuriken.retrieval.errors import RetrievalError
from krios.governance.identity import canonical_work_key, titles_match
from krios.policy import load_policy
from krios.shuriken.retrieval.normalize import normalize_doi
from krios.shuriken.retrieval.live import openalex_from_env, zotero_from_env
from krios.shuriken.retrieval.openalex import OpenAlexAdapter, normalize_openalex_work, openalex_mailto
from krios.shuriken.retrieval.relevance import on_topic, queries_near_duplicate, zotero_terms
from krios.shuriken.retrieval.types import RetrievedWork
from krios.shuriken.retrieval.zotero import (
    ZoteroAdapter,
    normalize_zotero_item,
    zotero_credentials,
    zotero_library_type,
)

FIXTURES = Path(__file__).parent / "fixtures"
MAILTO = "synthetic@example.invalid"
ZOTERO_KEY = "test-zotero-key"
LIBRARY_ID = "9999999"


def _routes() -> dict[str, HttpResponse]:
    return {
        "/works": HttpResponse(200, (FIXTURES / "openalex_search.json").read_bytes()),
        f"/users/{LIBRARY_ID}/items": HttpResponse(200, (FIXTURES / "zotero_items.json").read_bytes()),
    }


def test_openalex_normalizes_a_journal_article() -> None:
    transport = MapTransport(_routes())
    works = OpenAlexAdapter(transport, mailto=MAILTO).search("synthetic override")
    alpha = next(work for work in works if work.source.doi == "10.5555/synthetic.krios.alpha")
    source = alpha.source
    assert source.title == "Synthetic study of a fictional override rate"
    assert source.author == "A. Synthetic; B. Example"
    assert source.published_at == "2024-03-01"
    assert source.venue == "Journal of Synthetic Evidence"
    assert source.work_type == "journal-article"
    assert source.peer_reviewed is True
    assert source.venue_indexed is True
    assert source.is_retracted is False
    assert source.url == "https://example.invalid/synthetic-alpha"
    assert source.work_id == "https://openalex.org/W9000000001"
    assert source.doi_resolves is True
    assert source.citekey is None
    assert alpha.text == "Synthetic cohorts showed no change"
    assert alpha.adapter == "openalex"


def test_openalex_preprint_and_retraction_flags() -> None:
    payload = json.loads((FIXTURES / "openalex_search.json").read_text(encoding="utf-8"))
    by_doi = {normalize_openalex_work(item).source.doi: normalize_openalex_work(item).source for item in payload["results"]}
    preprint = by_doi["10.5555/synthetic.krios.beta"]
    assert preprint.work_type == "preprint"
    assert preprint.peer_reviewed is False
    assert preprint.published_doi == "10.5555/synthetic.krios.beta-published"
    retracted = by_doi["10.5555/synthetic.krios.gamma"]
    assert retracted.is_retracted is True


def test_openalex_polite_pool_mailto_is_configurable() -> None:
    transport = MapTransport(_routes())
    OpenAlexAdapter(transport, mailto=MAILTO).search("synthetic")
    call = transport.calls[0]
    assert parse_qs(urlsplit(call.url).query)["mailto"] == [MAILTO]
    assert MAILTO in call.headers["user-agent"]
    assert "ZOTERO" not in call.url
    with pytest.raises(RetrievalError, match="mailto"):
        openalex_mailto()


def test_openalex_mailto_can_come_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENALEX_MAILTO", MAILTO)
    assert openalex_mailto() == MAILTO


def test_doi_normalization_strips_resolver_prefix_and_case() -> None:
    assert normalize_doi("HTTPS://DOI.ORG/10.5555/Synthetic.Krios.Alpha") == "10.5555/synthetic.krios.alpha"
    assert normalize_doi("doi:10.5555/Synthetic.Krios.Alpha") == "10.5555/synthetic.krios.alpha"
    assert normalize_doi("synthetic:10.0000/same") == "synthetic:10.0000/same"


def test_zotero_normalizes_citekey_and_keeps_the_key_out_of_the_url() -> None:
    transport = MapTransport(_routes())
    works = ZoteroAdapter(transport, api_key=ZOTERO_KEY, library_id=LIBRARY_ID).search("synthetic")
    by_key = {work.source.work_id: work for work in works}
    assert "zotero:SYNTHNOTE" not in by_key
    alpha = by_key["zotero:SYNTHALPHA"].source
    assert alpha.doi == "10.5555/synthetic.krios.alpha"
    assert alpha.citekey == "Synthetic2024Override"
    assert alpha.author == "A. Synthetic; B. Example"
    assert alpha.work_type == "journal-article"
    assert alpha.peer_reviewed is None
    assert alpha.venue == "Journal of Synthetic Evidence"
    notebook = by_key["zotero:SYNTHONLY"].source
    assert notebook.citekey == "Synthetic2024Notebook"
    assert notebook.doi is None
    assert notebook.work_type == "blog"
    assert notebook.published_at == "2024"
    retracted = by_key["zotero:SYNTHRETRACT"].source
    assert retracted.is_retracted is True
    assert retracted.doi == "10.5555/synthetic.krios.gamma"
    call = transport.calls[0]
    assert call.headers["Zotero-API-Key"] == ZOTERO_KEY
    assert call.headers["Zotero-API-Version"] == "3"
    assert ZOTERO_KEY not in call.url
    assert f"/users/{LIBRARY_ID}/items" in call.url
    assert call.params["q"] == "synthetic"
    assert call.params["qmode"] == "everything"


def test_zotero_credentials_come_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ZOTERO_API_KEY", raising=False)
    monkeypatch.delenv("ZOTERO_LIBRARY_ID", raising=False)
    with pytest.raises(RetrievalError, match="ZOTERO_API_KEY"):
        zotero_credentials()
    monkeypatch.setenv("ZOTERO_API_KEY", ZOTERO_KEY)
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", LIBRARY_ID)
    assert zotero_credentials() == (ZOTERO_KEY, LIBRARY_ID)


def test_dedupe_merges_openalex_and_zotero_on_doi() -> None:
    transport = MapTransport(_routes())
    found = MultiAdapterSearch(
        [
            OpenAlexAdapter(transport, mailto=MAILTO),
            ZoteroAdapter(transport, api_key=ZOTERO_KEY, library_id=LIBRARY_ID),
        ]
    ).search("synthetic")
    alphas = [work for work in found if work.source.doi == "10.5555/synthetic.krios.alpha"]
    assert len(alphas) == 1
    merged = alphas[0].source
    assert merged.citekey == "Synthetic2024Override"
    assert merged.peer_reviewed is True
    assert merged.work_id == "https://openalex.org/W9000000001"
    assert merged.is_retracted is False
    gammas = [work for work in found if work.source.doi == "10.5555/synthetic.krios.gamma"]
    assert len(gammas) == 1
    assert gammas[0].source.is_retracted is True
    assert any(work.source.citekey == "Synthetic2024Notebook" for work in found)


def test_dedupe_collapses_a_preprint_onto_its_published_doi() -> None:
    published = RetrievedWork(
        source=Source(
            id="published",
            url="https://example.invalid/published",
            title="Synthetic published version",
            doi="10.5555/synthetic.krios.beta-published",
            work_type="journal-article",
            peer_reviewed=True,
            author="C. Synthetic",
            published_at="2024-06-01",
        ),
        text="Published text.",
        adapter="openalex",
    )
    preprint = RetrievedWork(
        source=Source(
            id="preprint",
            url="https://example.invalid/preprint",
            title="Synthetic preprint",
            doi="10.5555/synthetic.krios.beta",
            published_doi="10.5555/synthetic.krios.beta-published",
            work_type="preprint",
            peer_reviewed=False,
            citekey="Synthetic2023Draft",
        ),
        text="A much longer synthetic preprint body that should be kept for chunking.",
        adapter="openalex",
    )
    [merged] = dedupe_works([preprint, published])
    assert merged.source.doi == "10.5555/synthetic.krios.beta-published"
    assert merged.source.work_type == "journal-article"
    assert merged.source.peer_reviewed is True
    assert merged.source.citekey == "Synthetic2023Draft"
    assert "longer synthetic preprint" in merged.text


def test_dedupe_collapses_an_independence_group() -> None:
    first = RetrievedWork(
        source=Source(
            id="group-a",
            url="https://example.invalid/a",
            doi="10.5555/synthetic.krios.group-a",
            independence_group="synthetic-group",
            title="Synthetic group A",
        ),
        adapter="openalex",
    )
    second = RetrievedWork(
        source=Source(
            id="group-b",
            url="https://example.invalid/b",
            doi="10.5555/synthetic.krios.group-b",
            independence_group="synthetic-group",
            title="Synthetic group B",
            citekey="SyntheticGroupB",
        ),
        adapter="zotero",
    )
    [merged] = dedupe_works([first, second])
    assert merged.source.citekey == "SyntheticGroupB"
    assert merged.source.independence_group == "synthetic-group"


def test_admitting_both_copies_uses_the_p1_duplicate_rule(tmp_path: Path) -> None:
    transport = MapTransport(_routes())
    works = OpenAlexAdapter(transport, mailto=MAILTO).search("synthetic")
    alpha = next(work.source for work in works if work.source.doi == "10.5555/synthetic.krios.alpha")
    zotero = normalize_zotero_item(
        json.loads((FIXTURES / "zotero_items.json").read_text(encoding="utf-8"))[0],
        library_id=LIBRARY_ID,
    )
    assert zotero is not None
    engine = GovernanceEngine(EvidenceStore(), run_log=RunLog(tmp_path / "run.jsonl"))
    first = engine.admit_source(alpha)
    second = engine.admit_source(zotero.source)
    assert first.source.status == "admitted"
    assert second.source.status == "excluded"
    change = engine.store.status_changes(source_id=second.source.id)[-1]
    assert change.reason_code == ReasonCode.DUPLICATE.value
    assert "same_doi" in change.note


def test_live_factories_refuse_the_network_in_tests(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENALEX_MAILTO", MAILTO)
    monkeypatch.setenv("ZOTERO_API_KEY", ZOTERO_KEY)
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", LIBRARY_ID)
    monkeypatch.delenv("ZOTERO_LIBRARY_TYPE", raising=False)
    with pytest.raises(NetworkDisabled):
        openalex_from_env().search("synthetic")
    with pytest.raises(NetworkDisabled):
        zotero_from_env().search("synthetic")


_SCOPE = (
    "Public scholarly sources on human overreliance on AI and language models, "
    "and on calibration and uncertainty communication as evaluation and mitigation tools."
)


def _openalex_work(**overrides: object) -> dict[str, object]:
    work: dict[str, object] = {
        "id": "https://openalex.org/W4285429195",
        "doi": "https://doi.org/10.48550/arxiv.2207.05221",
        "display_name": "Language Models (Mostly) Know What They Know",
        "publication_year": 2022,
        "publication_date": "2022-07-11",
        "type": "preprint",
        "is_retracted": False,
        "authorships": [{"author": {"display_name": "S. Kadavath"}}],
        "primary_location": {
            "landing_page_url": "https://arxiv.org/abs/2207.05221",
            "version": "submittedVersion",
            "source": {"display_name": "arXiv", "type": "repository"},
        },
    }
    work.update(overrides)
    return work


def test_openalex_conference_paper_is_peer_reviewed() -> None:
    work = normalize_openalex_work(
        {
            "id": "https://openalex.org/W1",
            "doi": "https://doi.org/10.18653/v1/2023.emnlp-main.330",
            "display_name": "Just Ask for Calibration",
            "publication_date": "2023-01-01",
            "type": "conference-paper",
            "authorships": [{"author": {"display_name": "K. Tian"}}],
            "primary_location": {
                "version": "publishedVersion",
                "source": {"display_name": "EMNLP", "type": "conference"},
            },
        }
    )
    assert work.source.work_type == "conference-paper"
    assert work.source.peer_reviewed is True
    assert work.source.venue_indexed is True


def test_openalex_arxiv_is_indexed_and_an_unknown_repository_is_not_a_failed_check() -> None:
    arxiv = normalize_openalex_work(_openalex_work()).source
    assert arxiv.work_type == "preprint"
    assert arxiv.peer_reviewed is False
    assert arxiv.venue_indexed is True
    unknown = normalize_openalex_work(
        _openalex_work(
            primary_location={
                "version": "submittedVersion",
                "source": {"display_name": "Synthetic Preprint Server", "type": "repository"},
            }
        )
    ).source
    assert unknown.venue_indexed is None


def test_arxiv_preprint_clears_the_cutoff_at_t2_and_a_conference_paper_at_t1(tmp_path: Path) -> None:
    policy = load_policy()
    engine = GovernanceEngine(EvidenceStore(), run_log=RunLog(tmp_path / "run.jsonl"))
    arxiv = engine.admit_source(normalize_openalex_work(_openalex_work()).source)
    assert arxiv.source.status == "admitted"
    assert arxiv.source.tier == "T2"
    assert arxiv.source.tier_ceiling == "T2"
    assert arxiv.source.credibility is not None
    assert arxiv.source.credibility >= policy.credibility.cutoff
    assert arxiv.decision.reason_code is None
    conference = engine.admit_source(
        normalize_openalex_work(
            {
                "id": "https://openalex.org/W2",
                "doi": "https://doi.org/10.18653/v1/2023.emnlp-main.330",
                "display_name": "Just Ask for Calibration",
                "publication_date": "2023-01-01",
                "type": "conference-paper",
                "authorships": [{"author": {"display_name": "K. Tian"}}],
                "primary_location": {
                    "version": "publishedVersion",
                    "source": {"display_name": "EMNLP", "type": "conference"},
                },
            }
        ).source
    )
    assert conference.source.status == "admitted"
    assert conference.source.tier == "T1"
    assert conference.source.credibility is not None
    assert conference.source.credibility >= policy.credibility.cutoff


def test_relevance_keeps_an_on_topic_preprint_and_drops_the_sea_level_paper() -> None:
    kadavath_title = "Language Models (Mostly) Know What They Know"
    kadavath_text = (
        "We study whether language models can evaluate their own claims. "
        "Larger models are well-calibrated on multiple choice questions."
    )
    sea_title = "Communicating future sea-level rise uncertainty and ambiguity to assessment users"
    assert on_topic(kadavath_title, kadavath_text, _SCOPE) is True
    assert on_topic(sea_title, "", _SCOPE) is False
    assert on_topic("Synthetic study", "The synthetic result held.", "public scholarly sources") is True


def test_dedupe_matches_a_normalized_title_a_work_id_and_an_arxiv_id() -> None:
    assert titles_match(
        "Language Models (Mostly) Know What They Know",
        "Language Models Know What They Know",
    )
    assert titles_match(
        "Just Ask for Calibration",
        "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores",
    )
    assert not titles_match(
        "A survey of confidence estimation: verbalized scores",
        "A survey of confidence estimation: token probabilities",
    )
    assert not titles_match("", "")
    assert not titles_match("Note", "Note")
    assert canonical_work_key("https://openalex.org/W4285429195") == canonical_work_key("W4285429195")
    long_title = "Language Models (Mostly) Know What They Know"
    first = RetrievedWork(
        source=Source(
            id="copy-a",
            url="https://arxiv.org/abs/2207.05221",
            title=long_title,
            doi=None,
        ),
        adapter="openalex",
    )
    second = RetrievedWork(
        source=Source(
            id="copy-b",
            url="https://example.invalid/other",
            title="Language Models Know What They Know",
            doi="10.48550/arxiv.2207.05221",
            work_id="W4285429195",
        ),
        adapter="openalex",
    )
    [merged] = dedupe_works([first, second])
    assert merged.source.doi == "10.48550/arxiv.2207.05221"
    bare = RetrievedWork(
        source=Source(id="bare", url="https://example.invalid/bare", title="Note", doi="10.5555/synthetic.krios.note"),
        adapter="openalex",
    )
    other = RetrievedWork(
        source=Source(id="other", url="https://example.invalid/other-note", title="Note", doi="10.5555/synthetic.krios.other"),
        adapter="openalex",
    )
    assert len(dedupe_works([bare, other])) == 2


def test_near_duplicate_queries_collapse_rephrasings_and_keep_a_different_query() -> None:
    first = "calibration of large language model confidence expected calibration error"
    second = "calibration of large language model confidence estimates expected calibration error"
    third = "calibration of confidence in large language models expected calibration error"
    other = "cognitive forcing functions reduce overreliance on AI"
    assert queries_near_duplicate(first, second)
    assert queries_near_duplicate(first, third)
    assert not queries_near_duplicate(first, other)


def test_zotero_searches_each_term_and_merges_recorded_items() -> None:
    recorded = json.loads((FIXTURES / "zotero_term_search.json").read_text(encoding="utf-8"))

    class TermTransport:
        def __init__(self) -> None:
            self.calls: list[dict[str, str]] = []

        def request(
            self,
            method: str,
            url: str,
            *,
            headers: dict[str, str],
            params: dict[str, str] | None = None,
            body: bytes | None = None,
        ) -> HttpResponse:
            query = dict(params or {})
            self.calls.append({"url": url, "q": query.get("q", ""), "qmode": query.get("qmode", ""), **headers})
            term = query.get("q", "")
            payload = recorded.get(term, [])
            return HttpResponse(200, json.dumps(payload).encode("utf-8"))

    phrase = "overreliance calibration trust"
    transport = TermTransport()
    works = ZoteroAdapter(transport, api_key=ZOTERO_KEY, library_id=LIBRARY_ID).search(phrase)
    sent = [call["q"] for call in transport.calls]
    assert phrase not in sent
    assert sent == zotero_terms(phrase)
    assert all(call["qmode"] == "everything" for call in transport.calls)
    assert all(f"/users/{LIBRARY_ID}/items" in call["url"] for call in transport.calls)
    assert all(ZOTERO_KEY not in call["url"] for call in transport.calls)
    assert [work.source.work_id for work in works] == ["zotero:TRUST01", "zotero:CALIB01"]
    assert "zotero:TRUSTNOTE" not in {work.source.work_id for work in works}

    language = TermTransport()
    found = ZoteroAdapter(language, api_key=ZOTERO_KEY, library_id=LIBRARY_ID).search("language models")
    assert {work.source.title for work in found} == {
        "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?",
        "Holistic Evaluation of Language Models",
    }


def test_zotero_group_library_uses_the_groups_path(monkeypatch: pytest.MonkeyPatch) -> None:
    routes = _routes()
    routes[f"/groups/{LIBRARY_ID}/items"] = routes[f"/users/{LIBRARY_ID}/items"]
    transport = MapTransport(routes)
    ZoteroAdapter(
        transport,
        api_key=ZOTERO_KEY,
        library_id=LIBRARY_ID,
        library_type="group",
    ).search("synthetic")
    assert f"/groups/{LIBRARY_ID}/items" in transport.calls[0].url
    assert "/users/" not in transport.calls[0].url
    monkeypatch.setenv("ZOTERO_LIBRARY_TYPE", "group")
    assert zotero_library_type() == "group"
    monkeypatch.setenv("ZOTERO_LIBRARY_TYPE", "nope")
    with pytest.raises(RetrievalError, match="ZOTERO_LIBRARY_TYPE"):
        zotero_library_type()


def test_citekey_round_trips_through_the_store() -> None:
    store = EvidenceStore()
    stored = store.add_source(
        Source(url="https://example.invalid/cite", title="Synthetic", citekey="Synthetic2024Override")
    )
    assert store.get_source(stored.id) is not None
    assert store.get_source(stored.id).citekey == "Synthetic2024Override"  # type: ignore[union-attr]
    store.close()

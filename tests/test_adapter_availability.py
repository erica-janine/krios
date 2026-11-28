"""Adapter availability, skipped queries, and the OpenAlex polite-pool address.

Scripts and fixtures are synthetic. No test calls a model or the network.
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

import pytest

import krios.cli as cli
from krios.cli import main, render_status
from krios.evidence_store import EvidenceStore
from krios.governance.errors import GovernanceError
from krios.output_style import find_us_spellings
from krios.policy import PolicyError, load_policy, policy_from_mapping
from krios.providers.mock import MockLLM
from krios.shuriken.agents.researcher import code_score_for
from krios.shuriken.agents.schemas import ResearchPlanDraft, SynthesisDraft
from krios.shuriken.controller import open_session, replay_run
from krios.shuriken.report import render_report, run_identifier, skipped_query_limitations
from krios.shuriken.retrieval.errors import RetrievalError
from krios.shuriken.retrieval.fixtures import FixtureAdapter, load_fixture_adapters
from krios.shuriken.retrieval.live import load_live_adapters
from krios.shuriken.retrieval.openalex import OpenAlexAdapter, openalex_mailto
from krios.shuriken.retrieval.types import AdapterFailure
from test_p3 import QUERY, QUESTION, _plan, _score

ROOT = Path(__file__).resolve().parents[1]


def _events(path: Path) -> list[dict[str, object]]:
    file = path / "events.jsonl"
    if not file.is_file():
        return []
    return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line.strip()]


def _tasks() -> dict[str, object]:
    return {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "plan:depth=2:parent=plan-1": {"plans": [_plan("plan-1b", query="synthetic recall practice refined")]},
        "critic:plan": _score(),
    }


def _client() -> MockLLM:
    return MockLLM(by_task={key: json.dumps(value) for key, value in _tasks().items()})


def _policy(*, missing_adapter: str = "block", mailto: str = ""):
    raw = tomllib.loads((ROOT / "config" / "policy.toml").read_text(encoding="utf-8"))
    raw["retrieval"]["missing_adapter"] = missing_adapter
    raw["retrieval"]["openalex_mailto"] = mailto
    raw["loops"]["max_follow_up_rounds"] = 0
    return policy_from_mapping(raw)


def _clear_retrieval_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENALEX_MAILTO", raising=False)
    monkeypatch.delenv("ZOTERO_API_KEY", raising=False)
    monkeypatch.delenv("ZOTERO_LIBRARY_ID", raising=False)


def test_mailto_precedence_is_flag_then_environment_then_policy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENALEX_MAILTO", raising=False)
    with pytest.raises(RetrievalError, match="mailto"):
        openalex_mailto()
    assert openalex_mailto(policy_value="policy@example.com") == "policy@example.com"
    monkeypatch.setenv("OPENALEX_MAILTO", "env@example.com")
    assert openalex_mailto(policy_value="policy@example.com") == "env@example.com"
    assert openalex_mailto("cli@example.com", policy_value="policy@example.com") == "cli@example.com"
    monkeypatch.setenv("OPENALEX_MAILTO", "not-an-email")
    with pytest.raises(RetrievalError, match="email address"):
        openalex_mailto()


def test_live_loader_records_an_openalex_failure_and_keeps_zotero(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_retrieval_env(monkeypatch)
    monkeypatch.setenv("ZOTERO_API_KEY", "synthetic-zotero-key")
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", "9999999")
    found, failures = load_live_adapters()
    assert [adapter.name for adapter in found] == ["zotero"]
    assert len(failures) == 1
    assert failures[0].name == "openalex"
    assert "mailto" in failures[0].reason
    assert "@" not in failures[0].reason


def test_shipped_policy_blocks_and_the_example_address_is_a_placeholder() -> None:
    policy = load_policy()
    assert policy.retrieval.openalex_mailto == ""
    assert policy.retrieval.missing_adapter == "block"
    shipped = (ROOT / "config" / "policy.toml").read_text(encoding="utf-8")
    example = (ROOT / "config" / "openalex.example.toml").read_text(encoding="utf-8")
    assert 'openalex_mailto = ""' in shipped
    assert "you@example.com" not in shipped
    assert 'openalex_mailto = "you@example.com"' in example
    raw = tomllib.loads(shipped)
    raw["retrieval"]["openalex_mailto"] = "not-an-email"
    with pytest.raises(PolicyError, match="openalex_mailto"):
        policy_from_mapping(raw)
    raw = tomllib.loads(shipped)
    raw["retrieval"]["missing_adapter"] = "ignore"
    with pytest.raises(PolicyError, match="missing_adapter"):
        policy_from_mapping(raw)
    raw = tomllib.loads(shipped)
    raw["retrieval"]["openalex_mailto"] = "you@example.com"
    raw["retrieval"]["missing_adapter"] = "warn"
    loaded = policy_from_mapping(raw)
    assert loaded.retrieval.openalex_mailto == "you@example.com"
    assert loaded.retrieval.missing_adapter == "warn"


def test_a_plan_aimed_at_an_unloaded_adapter_scores_lower() -> None:
    draft = ResearchPlanDraft.model_validate(_plan())
    both = code_score_for(draft, available=("openalex", "zotero"))
    zotero_only = code_score_for(draft, available=("zotero",))
    assert both == pytest.approx(1.0)
    assert zotero_only == pytest.approx(0.8)


def test_unconfigured_openalex_is_logged_and_blocks_approval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _clear_retrieval_env(monkeypatch)
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setenv("ZOTERO_API_KEY", "synthetic-zotero-key")
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", "9999999")
    client = _client()
    monkeypatch.setattr(cli, "_role_clients", lambda policy, scripts: (client, client, client, client))
    scripts = tmp_path / "scripts.json"
    scripts.write_text(json.dumps({"tasks": _tasks(), "sources": {}}), encoding="utf-8")
    run_dir = tmp_path / "run"
    code = main(["run", "--question", QUESTION, "--run-dir", str(run_dir), "--scripts", str(scripts)])
    captured = capsys.readouterr()
    assert code == 0
    assert "not configured" in captured.out
    assert "Approval is blocked" in captured.out
    systems = [str(call["system"]) for call in client.calls if "You propose research plans" in str(call["system"])]
    assert systems
    assert "Adapter is zotero. No other adapter is configured." in systems[0]
    events = _events(run_dir)
    unavailable = [event for event in events if event["event"] == "adapter_unavailable"]
    assert len(unavailable) == 1
    assert unavailable[0]["adapter"] == "openalex"
    assert "mailto" in str(unavailable[0]["reason"])
    assert "@" not in str(unavailable[0]["reason"])
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["plan"]["approved"] is False
    assert state["unavailable_adapters"]["openalex"]
    status = render_status(run_dir)
    assert "unavailable_adapters:" in status
    assert "openalex:" in status
    approve = main(["approve-plan", "--run-dir", str(run_dir), "--reason", "Scope is right"])
    err = capsys.readouterr().err
    assert approve == 2
    assert "cannot be approved" in err
    saved = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert saved["plan"]["approved"] is False
    assert saved["completed_queries"] == []
    found, failures = load_live_adapters()
    assert replay_run(
        run_dir,
        tmp_path / "replay",
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        synthesizer_client=client,
        adapters=found,
        adapter_failures=failures,
    )


def test_mailto_flag_and_policy_value_load_openalex(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _clear_retrieval_env(monkeypatch)
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setenv("ZOTERO_API_KEY", "synthetic-zotero-key")
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", "9999999")
    client = _client()
    monkeypatch.setattr(cli, "_role_clients", lambda policy, scripts: (client, client, client, client))
    scripts = tmp_path / "scripts.json"
    scripts.write_text(json.dumps({"tasks": _tasks(), "sources": {}}), encoding="utf-8")

    flagged = tmp_path / "flagged"
    assert main(
        [
            "run",
            "--question",
            QUESTION,
            "--run-dir",
            str(flagged),
            "--scripts",
            str(scripts),
            "--openalex-mailto",
            "cli@example.com",
        ]
    ) == 0
    assert not any(event["event"] == "adapter_unavailable" for event in _events(flagged))
    flagged_state = json.loads((flagged / "state.json").read_text(encoding="utf-8"))
    assert flagged_state["unavailable_adapters"] == {}
    assert "not configured" not in render_status(flagged)

    raw = tomllib.loads((ROOT / "config" / "policy.toml").read_text(encoding="utf-8"))
    raw["retrieval"]["openalex_mailto"] = "you@example.com"
    policy_path = tmp_path / "policy.toml"
    policy_path.write_text(
        (ROOT / "config" / "policy.toml").read_text(encoding="utf-8").replace(
            'openalex_mailto = ""',
            'openalex_mailto = "you@example.com"',
            1,
        ),
        encoding="utf-8",
    )
    from_policy = tmp_path / "from-policy"
    assert main(
        [
            "run",
            "--question",
            QUESTION,
            "--run-dir",
            str(from_policy),
            "--scripts",
            str(scripts),
            "--policy",
            str(policy_path),
        ]
    ) == 0
    assert not any(
        event["event"] == "adapter_unavailable" and event["adapter"] == "openalex" for event in _events(from_policy)
    )

    monkeypatch.setenv("OPENALEX_MAILTO", "env@example.com")
    found, failures = load_live_adapters(policy=policy_from_mapping(raw), mailto=None)
    assert failures == ()
    assert {adapter.name for adapter in found} == {"openalex", "zotero"}
    openalex = next(adapter for adapter in found if adapter.name == "openalex")
    assert isinstance(openalex, OpenAlexAdapter)
    assert openalex.mailto == "env@example.com"


def test_a_live_run_with_no_adapter_does_not_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _clear_retrieval_env(monkeypatch)
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setattr(cli, "_role_clients", lambda policy, scripts: (_client(),) * 4)
    run_dir = tmp_path / "empty"
    code = main(["run", "--question", QUESTION, "--run-dir", str(run_dir)])
    err = capsys.readouterr().err
    assert code == 2
    assert "mailto" in err
    assert "ZOTERO_API_KEY" in err
    assert not (run_dir / "state.json").exists()
    assert not (run_dir / "events.jsonl").exists()


def test_warn_records_a_skip_and_retries_when_the_adapter_loads(tmp_path: Path) -> None:
    policy = _policy(missing_adapter="warn")
    fixtures = tmp_path / "fixtures.json"
    fixtures.write_text(json.dumps({"zotero": []}), encoding="utf-8")
    scripts = tmp_path / "scripts.json"
    scripts.write_text(json.dumps({"tasks": _tasks(), "sources": {}}), encoding="utf-8")
    client = _client()
    reason = "OpenAlex polite pool needs a mailto."
    adapters = load_fixture_adapters(fixtures)
    run_dir = tmp_path / "run"
    session = open_session(
        run_dir,
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        synthesizer_client=client,
        adapters=adapters,
        adapter_failures=(AdapterFailure("openalex", reason),),
        policy=policy,
        fixtures_path=str(fixtures),
        scripts_path=str(scripts),
    )
    session.start(QUESTION)
    card = next(item for item in session.cards if item.trigger == "plan_approval")
    assert "not configured" in card.uncertainty
    assert "Approval is blocked" not in card.uncertainty
    session.approve("Scope is right")
    key = f"openalex\t{QUERY}"
    assert key not in session.completed_queries
    assert session.skipped_queries[key] == reason
    skips = [event for event in _events(run_dir) if event["event"] == "retrieve_skipped"]
    assert len(skips) == 1
    assert skips[0]["adapter"] == "openalex"
    assert skips[0]["query"] == QUERY
    assert skips[0]["reason"] == reason
    status = render_status(run_dir)
    assert "skipped_queries:" in status
    assert QUERY in status
    assert reason in status
    limits = skipped_query_limitations(session.skipped_queries)
    assert len(limits) == 1
    assert "was skipped" in limits[0]
    assert "not counted as completed" in limits[0]
    assert find_us_spellings(limits[0]) == []
    store = EvidenceStore()
    try:
        report = render_report(
            question=QUESTION,
            plan_version=1,
            plan_hash="abc",
            draft=SynthesisDraft.model_validate(
                {
                    "draft_id": "draft-0",
                    "sentences": [
                        {
                            "text": "The synthetic result may hold.",
                            "claim_id": "claim-1",
                            "grade": "Low",
                            "contested": False,
                            "carries_finding": False,
                            "hedged": True,
                            "citations": [{"evidence_id": "id-0001", "locator": "p. 1"}],
                        }
                    ],
                    "limitations": ["The synthetic draft is limited to public sources."],
                }
            ),
            store=store,
            policy=load_policy(),
            run_id=run_identifier(QUESTION),
            critic_accepted=False,
            llm_mode="mock",
            skipped_queries=dict(session.skipped_queries),
        )
    finally:
        store.close()
    assert "## Limitations" in report
    assert limits[0] in report

    openalex = FixtureAdapter("openalex", {})
    resumed = open_session(
        run_dir,
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        synthesizer_client=client,
        adapters=[*adapters, openalex],
        adapter_failures=(),
        policy=policy,
    )
    assert key in resumed.skipped_queries
    resumed._advance()
    assert openalex.calls == [QUERY]
    assert key in resumed.completed_queries
    assert key not in resumed.skipped_queries
    assert len([event for event in _events(run_dir) if event["event"] == "retrieve_skipped"]) == 1
    assert any(event["event"] == "retrieve" and event["query"] == QUERY for event in _events(run_dir))

    resumed.completed_queries.discard(key)
    resumed.adapters = list(adapters)
    resumed.adapter_failures = (AdapterFailure("openalex", reason),)
    resumed.skipped_queries[key] = reason
    resumed._retrieve(resumed._plan_queries())
    assert len([event for event in _events(run_dir) if event["event"] == "retrieve_skipped"]) == 1
    assert key not in resumed.completed_queries


def test_blocked_approval_raises_from_the_decide_path(tmp_path: Path) -> None:
    policy = _policy(missing_adapter="block")
    fixtures = tmp_path / "fixtures.json"
    fixtures.write_text(json.dumps({"zotero": []}), encoding="utf-8")
    scripts = tmp_path / "scripts.json"
    scripts.write_text(json.dumps({"tasks": _tasks(), "sources": {}}), encoding="utf-8")
    client = _client()
    session = open_session(
        tmp_path / "run",
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        synthesizer_client=client,
        adapters=load_fixture_adapters(fixtures),
        adapter_failures=(AdapterFailure("openalex", "OpenAlex polite pool needs a mailto."),),
        policy=policy,
        fixtures_path=str(fixtures),
        scripts_path=str(scripts),
    )
    session.start(QUESTION)
    card = next(item for item in session.cards if item.status == "open")
    with pytest.raises(GovernanceError, match="cannot be approved"):
        session.decide(card.id, "approve", "Scope is right")
    assert session.plan is not None
    assert session.plan["approved"] is False
    assert session.completed_queries == set()

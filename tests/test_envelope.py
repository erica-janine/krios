"""Follow-up approval envelope.

The shipped policy leaves the envelope off, so a revised plan still waits.
These tests grant one and check the guardrails code enforces. Scripts and
fixtures are synthetic. No test calls a model or the network.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from krios.cli import main, render_status, render_view
from krios.governance.errors import GovernanceError
from krios.output_style import find_us_spellings
from krios.policy import load_policy
from krios.providers.mock import MockLLM
from krios.shuriken.controller import Phase, open_session, replay_run
from krios.shuriken.decisions import PUBLIC_SCOPE
from krios.shuriken.envelope import (
    DETAIL_ADAPTER,
    DETAIL_BUDGET,
    DETAIL_OUT_OF_SCOPE,
    DETAIL_ROUNDS,
    DETAIL_SCOPE,
    DETAIL_SPEND_HOLD,
    envelope_content_hash,
    envelope_phrase,
    resolve_grant,
    scope_within_envelope,
)
from krios.shuriken.retrieval.fixtures import load_fixture_adapters
from tests.test_p3 import (
    QUERY,
    _adapter,
    _dump,
    _extract,
    _follow,
    _keep,
    _open,
    _plan,
    _row,
    _score,
)

NARROW = PUBLIC_SCOPE + " from 2020"
NARROWER = PUBLIC_SCOPE + " from 2020 to 2024"
_INSCOPE = {
    "follow-up:round=1": _follow("synthetic follow up one"),
    "follow-up:round=2": _follow("synthetic follow up two"),
}


def test_scope_guardrails_are_deterministic_and_use_uk_card_text() -> None:
    question = "Does a synthetic practice improve recall?"
    assert scope_within_envelope(PUBLIC_SCOPE, PUBLIC_SCOPE, question)
    assert scope_within_envelope(PUBLIC_SCOPE, NARROW, question)
    assert scope_within_envelope(PUBLIC_SCOPE, NARROWER, question)
    assert scope_within_envelope(PUBLIC_SCOPE, PUBLIC_SCOPE + " on synthetic recall", question)
    assert not scope_within_envelope(PUBLIC_SCOPE, "scholarly public sources only", question)
    assert not scope_within_envelope(PUBLIC_SCOPE, PUBLIC_SCOPE + " and news", question)
    assert not scope_within_envelope(PUBLIC_SCOPE, "licensed full text", question)
    # A question that already says "news" may narrow onto that word.
    assert scope_within_envelope("public scholarly sources", "public scholarly sources news", "news coverage")

    first = envelope_content_hash(
        rounds=2,
        budget_usd=1,
        scope=PUBLIC_SCOPE,
        question=question,
        adapters=["openalex"],
        approver="human",
        reason="Scope is right",
        plan_hash="abc",
    )
    second = envelope_content_hash(
        rounds=2,
        budget_usd=1.0,
        scope=PUBLIC_SCOPE,
        question=question,
        adapters=["openalex"],
        approver="human",
        reason="Scope is right",
        plan_hash="abc",
    )
    assert first == second
    assert len(first) == 64
    assert envelope_phrase(first) == f"approved under envelope {first}"

    for text in (DETAIL_ROUNDS, DETAIL_BUDGET, DETAIL_SCOPE, DETAIL_ADAPTER, DETAIL_OUT_OF_SCOPE, DETAIL_SPEND_HOLD):
        assert find_us_spellings(text) == []

    policy = load_policy()
    assert resolve_grant(policy, allow_follow_ups=None, follow_up_budget=None) == (0, 0.0)
    assert resolve_grant(policy, allow_follow_ups=0, follow_up_budget=None) == (0, 0.0)
    rounds, budget = resolve_grant(policy, allow_follow_ups=2, follow_up_budget=1.5)
    assert rounds == 2
    assert budget == pytest.approx(1.5)
    with pytest.raises(GovernanceError, match="cannot exceed 2"):
        resolve_grant(policy, allow_follow_ups=3, follow_up_budget=1)
    with pytest.raises(GovernanceError, match="cannot exceed 5.00"):
        resolve_grant(policy, allow_follow_ups=1, follow_up_budget=9)
    with pytest.raises(GovernanceError, match="needs --follow-up-budget"):
        resolve_grant(policy, allow_follow_ups=1, follow_up_budget=None)


def test_default_approval_still_waits_on_a_narrower_follow_up(tmp_path: Path) -> None:
    """A narrower follow-up keeps the approved scope. A human widen still waits."""
    session, adapters = _two(tmp_path, {"follow-up:round=1": _follow("synthetic follow up one", scope=NARROW)})
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right")
    assert session.envelope is None
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert session.plan["approved"] is True
    assert "synthetic follow up one" in _adapter(adapters).calls
    assert "plan_revised" not in _log(session)
    assert "envelope: off" in render_status(session.run_dir)

    waiting, _waiting_adapters = _two(tmp_path, _INSCOPE, name="widen-waits")
    waiting.start("Does a synthetic practice improve recall?")
    waiting.approve("Scope is right")
    card = _open(waiting, "insufficient_evidence")
    waiting.decide(card.id, "widen", "Stay on the synthetic question", scope=NARROW)
    assert waiting.plan["version"] == 2
    assert waiting.plan["approved"] is False
    assert waiting.phase is Phase.AWAIT_APPROVAL
    assert "approved under envelope" not in _log(waiting)


def test_envelope_auto_approves_a_bounded_revision_and_replays(tmp_path: Path) -> None:
    session, adapters, client, scripts, fixtures = _two(
        tmp_path,
        {
            **_INSCOPE,
            "follow-up:round=1": _follow("synthetic follow up one", scope=NARROW),
        },
        name="bounded",
        with_paths=True,
    )
    session.start("Does a synthetic practice improve recall?")
    first_hash = session.plan["content_hash"]
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1.0)
    assert session.envelope is not None
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert session.plan["approved"] is True
    assert "synthetic follow up one" in _adapter(adapters).calls
    assert "plan_revised" not in _log(session)
    view = session.decide(
        _open(session, "insufficient_evidence").id,
        "widen",
        "Stay on the synthetic question",
        scope=NARROW,
    )
    envelope_hash = str(session.envelope["content_hash"])
    phrase = envelope_phrase(envelope_hash)
    assert session.plan["approved"] is True
    assert session.plan["version"] == 2
    assert session.plan["content_hash"] != first_hash
    assert session.plan["scope"] == NARROW
    assert session.phase is not Phase.AWAIT_APPROVAL
    events = _parsed(session)
    granted = [item for item in events if item["event"] == "envelope_granted"]
    assert len(granted) == 1
    assert granted[0]["actor"] == "human"
    assert granted[0]["approver"] == "human"
    assert granted[0]["envelope_hash"] == envelope_hash
    auto = [
        item
        for item in events
        if item["event"] == "plan_approved" and item.get("reason") == phrase
    ]
    assert len(auto) == 1
    assert auto[0]["actor"] == "code"
    assert auto[0]["approver"] == "human"
    assert auto[0]["envelope_hash"] == envelope_hash
    assert phrase in render_status(session.run_dir)
    assert f"envelope_rounds: 1/2" in render_status(session.run_dir)
    assert phrase in render_view(view)
    assert any(item.get("op") == "approve" and item.get("allow_follow_ups") == 2 for item in session.actions)

    replay_client = MockLLM(
        by_task={key: _dump(payload) for key, payload in scripts["tasks"].items()},
        by_source={key: _dump(payload) for key, payload in scripts["sources"].items()},
    )
    assert replay_run(
        session.run_dir,
        tmp_path / "replay",
        researcher_client=replay_client,
        critic_client=replay_client,
        extractor_client=replay_client,
        adapters=load_fixture_adapters(fixtures),
    )
    # The client from the first run is still the one the session holds.
    assert client.calls


def test_envelope_refuses_widening_a_new_adapter_and_non_public_material(tmp_path: Path) -> None:
    widening, widening_adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("synthetic follow up one", scope="news and blogs")},
        name="widen",
    )
    widening.start("Does a synthetic practice improve recall?")
    widening.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert widening.plan["version"] == 1
    assert widening.plan["scope"] == PUBLIC_SCOPE
    assert widening.plan["approved"] is True
    assert "synthetic follow up one" in _adapter(widening_adapters).calls
    assert "plan_revised" not in _log(widening)
    assert "approved under envelope" not in _log(widening)

    zotero, zotero_adapters = _two(
        tmp_path,
        {
            "follow-up:round=1": {
                "queries": [{"element_id": "fq-1", "adapter": "zotero", "query": "synthetic follow up one"}],
                "scope": NARROW,
                "reason": "The claim still needs another synthetic study.",
            }
        },
        name="zotero",
    )
    zotero.start("Does a synthetic practice improve recall?")
    zotero.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert zotero.plan["approved"] is False
    assert zotero.plan["version"] == 2
    assert zotero.plan["scope"] == PUBLIC_SCOPE
    assert "synthetic follow up one" not in _adapter(zotero_adapters).calls
    assert DETAIL_ADAPTER in _card_text(zotero)

    private, private_adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("licensed full text from the university library", scope=PUBLIC_SCOPE)},
        name="private",
    )
    private.start("Does a synthetic practice improve recall?")
    private.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert private.plan["approved"] is False
    assert "licensed full text from the university library" not in _adapter(private_adapters).calls
    assert DETAIL_OUT_OF_SCOPE in _card_text(private)
    assert "approved under envelope" not in _log(private)


def test_envelope_round_cap_stops_the_next_revision(tmp_path: Path) -> None:
    session, adapters = _two(tmp_path, _INSCOPE, name="rounds")
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=1, follow_up_budget=1)
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert "synthetic follow up one" in _adapter(adapters).calls
    session.decide(_open(session, "insufficient_evidence").id, "widen", "First narrowing", scope=NARROW)
    assert session.plan["version"] == 2
    assert session.plan["approved"] is True
    assert session.envelope["rounds_used"] == 1
    session.decide(_open(session, "insufficient_evidence").id, "widen", "Second narrowing", scope=NARROWER)
    assert session.plan["version"] == 3
    assert session.plan["approved"] is False
    assert session.phase is Phase.AWAIT_APPROVAL
    assert DETAIL_ROUNDS in _card_text(session)
    assert _log(session).count("approved under envelope") == 1


def test_envelope_spend_cap_stops_before_the_revision_is_searched(tmp_path: Path) -> None:
    session, adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("synthetic follow up one", scope=NARROW)},
        name="spend",
        usage=(1000, 1000),
    )
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=0.01)
    assert session.phase is Phase.HOLD
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert "synthetic follow up one" not in _adapter(adapters).calls
    assert "approved under envelope" not in _log(session)
    status = render_status(session.run_dir)
    assert "envelope: active" in status
    assert "auto_approved: none" in status
    session.decide(_open(session, "insufficient_evidence").id, "widen", "Narrow after the cap", scope=NARROW)
    assert session.plan["version"] == 2
    assert session.plan["approved"] is False
    assert DETAIL_BUDGET in _card_text(session)


def test_in_scope_follow_ups_still_run_until_the_spend_cap(tmp_path: Path) -> None:
    session, adapters = _two(
        tmp_path,
        {
            "follow-up:round=1": _follow("synthetic follow up one"),
            "follow-up:round=2": _follow("synthetic follow up two"),
        },
        name="in-scope",
    )
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert session.researcher.follow_up_calls == 2
    assert session.phase is Phase.HOLD
    assert _adapter(adapters).calls == [QUERY, "synthetic follow up one", "synthetic follow up two"]
    assert "approved under envelope" not in _log(session)
    assert "envelope_granted" in _log(session)

    capped, capped_adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("synthetic follow up one")},
        name="in-scope-spend",
        usage=(1000, 1000),
    )
    capped.start("Does a synthetic practice improve recall?")
    capped.approve("Scope is right", allow_follow_ups=2, follow_up_budget=0.01)
    assert capped.phase is Phase.HOLD
    assert "synthetic follow up one" not in _adapter(capped_adapters).calls
    assert DETAIL_SPEND_HOLD in _card_text(capped)
    assert _open(capped, "insufficient_evidence")


def test_widen_inside_the_envelope_is_auto_approved_and_edit_is_not(tmp_path: Path) -> None:
    session, _adapters = _two(
        tmp_path,
        {
            "follow-up:round=1": _follow("synthetic follow up one"),
            "follow-up:round=2": _follow("synthetic follow up two"),
        },
        name="human-widen",
    )
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    card = _open(session, "insufficient_evidence")
    session.decide(card.id, "widen", "Stay on the synthetic question", scope=NARROW)
    assert session.plan["version"] == 2
    assert session.plan["approved"] is True
    assert session.plan["scope"] == NARROW
    assert "approved under envelope" in _log(session)
    assert session.envelope["approver"] == "human"
    assert session.phase is Phase.HOLD

    edited, _edited_adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("licensed full text from the university library")},
        name="edit",
    )
    edited.start("Does a synthetic practice improve recall?")
    edited.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert edited.phase is Phase.AWAIT_APPROVAL
    edited.decide(_open(edited, "plan_approval").id, "edit", "Narrow the synthetic window", scope=NARROW)
    assert edited.plan["version"] == 3
    assert edited.plan["approved"] is False
    assert "approved under envelope" not in _log(edited)

    outside, _outside_adapters = _two(
        tmp_path,
        {
            "follow-up:round=1": _follow("synthetic follow up one"),
            "follow-up:round=2": _follow("synthetic follow up two"),
        },
        name="human-outside",
    )
    outside.start("Does a synthetic practice improve recall?")
    outside.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    outside.decide(
        _open(outside, "insufficient_evidence").id,
        "widen",
        "This leaves the question",
        scope="news and blogs",
    )
    assert outside.plan["approved"] is False
    assert outside.phase is Phase.AWAIT_APPROVAL
    assert "approved under envelope" not in _log(outside)


def test_policy_can_grant_the_envelope_and_zero_opts_out(tmp_path: Path) -> None:
    policy = load_policy()
    granted = replace(
        policy,
        loops=replace(
            policy.loops,
            follow_up_envelope=True,
            follow_up_envelope_rounds=2,
            follow_up_envelope_budget_usd=1.0,
        ),
    )
    session, adapters = _two(tmp_path, _INSCOPE, name="policy-on", policy=granted)
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right")
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert "synthetic follow up one" in _adapter(adapters).calls
    assert session.actions[0]["allow_follow_ups"] == 2
    session.decide(_open(session, "insufficient_evidence").id, "widen", "Policy grant", scope=NARROW)
    assert session.plan["approved"] is True
    assert session.plan["version"] == 2

    opted, opted_adapters = _two(tmp_path, _INSCOPE, name="opt-out", policy=granted)
    opted.start("Does a synthetic practice improve recall?")
    opted.approve("Scope is right", allow_follow_ups=0)
    assert opted.envelope is None
    assert opted.plan["version"] == 1
    assert "synthetic follow up one" in _adapter(opted_adapters).calls
    opted.decide(_open(opted, "insufficient_evidence").id, "widen", "Opt out of the grant", scope=NARROW)
    assert opted.plan["version"] == 2
    assert opted.plan["approved"] is False


def test_stop_ends_a_paused_run_and_blocks_the_next_auto_approval(tmp_path: Path) -> None:
    paused, adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("synthetic follow up one", scope=NARROW)},
        name="paused-stop",
    )
    paused.start("Does a synthetic practice improve recall?")
    assert paused.phase is Phase.AWAIT_APPROVAL
    paused.stop("Stop before any search")
    assert paused.stopped is True
    assert paused.phase is Phase.ESCALATED
    assert paused.carries_finding is False
    assert _adapter(adapters).calls == []
    assert "run_stopped" in _log(paused)
    assert "stopped: true" in render_status(paused.run_dir)
    with pytest.raises(GovernanceError, match="stopped"):
        paused.approve("Too late")

    interrupted, interrupted_adapters = _two(
        tmp_path,
        {"follow-up:round=1": _follow("synthetic follow up one", scope=NARROW)},
        name="file-stop",
    )
    interrupted.start("Does a synthetic practice improve recall?")
    (interrupted.run_dir / "stop-request.json").write_text(
        json.dumps({"reason": "Stop the synthetic follow-up"}) + "\n",
        encoding="utf-8",
    )
    interrupted.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert interrupted.stopped is True
    assert interrupted.carries_finding is False
    assert "synthetic follow up one" not in _adapter(interrupted_adapters).calls
    assert "approved under envelope" not in _log(interrupted)
    assert "run_stopped" in _log(interrupted)


def test_cli_grants_an_envelope_shows_it_and_rejects_a_cap_past_policy(tmp_path: Path) -> None:
    run_dir, scripts, fixtures = _write_run_inputs(tmp_path, _INSCOPE, name="cli")
    assert main(
        [
            "run",
            "--question",
            "Does a synthetic practice improve recall?",
            "--run-dir",
            str(run_dir),
            "--fixtures",
            str(fixtures),
            "--scripts",
            str(scripts),
        ]
    ) == 0
    assert main(
        [
            "approve-plan",
            "--run-dir",
            str(run_dir),
            "--reason",
            "Scope is right",
            "--allow-follow-ups",
            "3",
            "--follow-up-budget",
            "1",
        ]
    ) == 2
    waiting = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert waiting["plan"]["approved"] is False
    assert waiting["envelope"] is None

    over = tmp_path / "over"
    over_dir, over_scripts, over_fixtures = _write_run_inputs(
        over,
        {"follow-up:round=1": _follow("synthetic follow up one", scope=NARROW)},
        name="budget",
    )
    assert main(
        [
            "run",
            "--question",
            "Does a synthetic practice improve recall?",
            "--run-dir",
            str(over_dir),
            "--fixtures",
            str(over_fixtures),
            "--scripts",
            str(over_scripts),
        ]
    ) == 0
    assert main(
        [
            "approve-plan",
            "--run-dir",
            str(over_dir),
            "--reason",
            "Scope is right",
            "--allow-follow-ups",
            "1",
            "--follow-up-budget",
            "9",
        ]
    ) == 2

    assert main(
        [
            "approve-plan",
            "--run-dir",
            str(run_dir),
            "--reason",
            "Scope is right",
            "--allow-follow-ups",
            "2",
            "--follow-up-budget",
            "1",
        ]
    ) == 0
    status_code = main(["status", "--run-dir", str(run_dir)])
    assert status_code == 0
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["plan"]["approved"] is True
    assert state["plan"]["version"] == 1
    assert state["plan"]["scope"] == PUBLIC_SCOPE
    assert state["envelope"]["rounds"] == 2
    card = next(
        item["id"]
        for item in state["cards"]
        if item["trigger"] == "insufficient_evidence" and item["status"] == "open"
    )
    assert main(
        [
            "decide",
            "--run-dir",
            str(run_dir),
            "--card",
            card,
            "--choice",
            "widen",
            "--reason",
            "Stay on the synthetic question",
            "--scope",
            NARROW,
        ]
    ) == 0
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["plan"]["version"] == 2
    assert state["plan"]["approved"] is True
    text = render_status(run_dir)
    assert "approved under envelope" in text
    assert state["envelope"]["content_hash"] in text

    fresh, _scripts, _fixtures = _write_run_inputs(tmp_path / "halt", {}, name="halt")
    assert main(
        [
            "run",
            "--question",
            "Does a synthetic practice improve recall?",
            "--run-dir",
            str(fresh),
            "--fixtures",
            str(_fixtures),
            "--scripts",
            str(_scripts),
        ]
    ) == 0
    assert main(["stop", "--run-dir", str(fresh), "--reason", "Stop the synthetic run"]) == 0
    stopped = json.loads((fresh / "state.json").read_text(encoding="utf-8"))
    assert stopped["stopped"] is True
    assert stopped["phase"] == "escalated"
    assert stopped["carries_finding"] is False
    assert main(["stop", "--run-dir", str(fresh), "--reason", "Stop again"]) == 2


def test_report_renders_an_envelope_approval_and_a_stop() -> None:
    from krios.shuriken.report import render_report
    from krios.shuriken.report_html import render_html
    from krios.shuriken.report_view import build_report_view
    from tests.test_report_presentation import QUESTION, _draft, _store

    phrase = "approved under envelope " + ("ab" * 32)
    notes = (
        f"Plan version 2 was {phrase}. Approver: human.",
        "The researcher stopped the run. No finding was written.",
    )
    store = _store()
    text = render_report(
        question=QUESTION,
        plan_version=2,
        plan_hash="abc",
        draft=_draft(),
        store=store,
        policy=load_policy(),
        run_id="run",
        critic_accepted=True,
        llm_mode="mock",
        governance_notes=notes,
    )
    assert phrase in text.split("## Findings", 1)[0]
    assert phrase in text.split("## Decisions", 1)[1]
    assert "The researcher stopped the run." in text
    view = build_report_view(
        question=QUESTION,
        plan_version=2,
        plan_hash="abc",
        draft=_draft(),
        store=store,
        policy=load_policy(),
        run_id="run",
        critic_accepted=True,
        llm_mode="mock",
        governance_notes=notes,
    )
    page = render_html(view)
    assert phrase in page
    assert "The researcher stopped the run." in page
    store.close()


def _two(
    tmp_path: Path,
    followups: dict[str, object],
    *,
    name: str = "run",
    policy=None,
    usage: tuple[int, int] | None = None,
    with_paths: bool = False,
):
    run_dir, scripts_path, fixtures_path = _write_run_inputs(tmp_path, followups, name=name)
    scripts = json.loads(scripts_path.read_text(encoding="utf-8"))
    client = MockLLM(
        by_task={key: _dump(payload) for key, payload in scripts["tasks"].items()},
        by_source={key: _dump(payload) for key, payload in scripts["sources"].items()},
        usage=usage,
    )
    session = open_session(
        run_dir,
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        adapters=load_fixture_adapters(fixtures_path),
        policy=policy or load_policy(),
        fixtures_path=str(fixtures_path),
        scripts_path=str(scripts_path),
    )
    if with_paths:
        return session, session.adapters, client, scripts, fixtures_path
    return session, session.adapters


def _write_run_inputs(tmp_path: Path, followups: dict[str, object], *, name: str):
    tmp_path.mkdir(parents=True, exist_ok=True)
    rows = [_row("s1", QUERY, "The synthetic result held."), _row("s2", QUERY, "The synthetic result held.")]
    tasks: dict[str, object] = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        "critic:tier:s1": _keep(),
        "critic:tier:s2": _keep(),
    }
    tasks.update(followups)
    sources = {"s1": _extract(), "s2": _extract()}
    scripts_path = tmp_path / f"{name}-scripts.json"
    fixtures_path = tmp_path / f"{name}-fixtures.json"
    scripts_path.write_text(json.dumps({"tasks": tasks, "sources": sources}), encoding="utf-8")
    fixtures_path.write_text(json.dumps({"openalex": rows}), encoding="utf-8")
    return tmp_path / name, scripts_path, fixtures_path


def _log(session) -> str:
    assert session.engine.log is not None and session.engine.log.path is not None
    return session.engine.log.path.read_text(encoding="utf-8")


def _parsed(session) -> list[dict[str, object]]:
    return [json.loads(line) for line in _log(session).splitlines() if line.strip()]


def _card_text(session) -> str:
    return "\n".join(card.uncertainty for card in session.cards)

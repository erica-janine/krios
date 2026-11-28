"""THA-18 fixes: human-edited drafts, the envelope round readout, paid results
at a budget halt, claim_mismatch tracing, and the test import path.

Scripts and fixtures are synthetic. No test calls a model or the network.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

import krios
from krios.cli import main
from krios.governance.errors import GovernanceError
from krios.output_style import find_us_spellings
from krios.run_log import render_mismatches
from krios.shuriken.agents.extractor import mismatch_trace
from krios.shuriken.controller import Phase, replay_run
from krios.shuriken.decisions import DRAFT_HOLD_OPTIONS
from krios.shuriken.envelope import envelope_status_lines
from tests.test_p3 import CLAIM, EXCERPT, QUERY, _extract, _high_draft, _keep, _row
from tests.test_p4 import _events, _open, _start, _tasks

ROOT = Path(__file__).resolve().parents[1]
EDITED = "Edited by hand: the synthetic studies support a higher recall after the practice."


def _held(tmp_path: Path, name: str = "held"):
    """A run whose draft fails the Critic three times and holds on draft_review_failed."""
    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    tasks = _tasks(
        **{f"synthesize:revision={index}": _high_draft() for index in range(3)},
        **{
            "critic:draft": {
                "accept": False,
                "excerpt_ids": ["id-0004", "id-0005", "id-0006"],
                "claim_ids": ["claim-plan-1-0"],
                "note": "The support is still thin for a finding.",
            }
        },
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
    )
    sources = {f"s{index}": _extract() for index in range(1, 4)}
    session, _adapters, _client = _start(tmp_path, tasks, sources, rows, name)
    assert session.phase is Phase.HOLD
    return session, _open(session, "draft_review_failed")


def _edited_draft() -> dict[str, object]:
    draft = copy.deepcopy(_high_draft())
    draft["sentences"][0]["text"] = EDITED  # type: ignore[index]
    return draft


# -- (a) human edit on draft_review_failed ----------------------------------------


def test_draft_card_offers_human_edit_and_describes_every_option(tmp_path: Path) -> None:
    session, card = _held(tmp_path)
    assert card.options == ("human_edit", "accept_flagged", "rerun", "end")
    for word in ("human_edit", "accept_flagged", "rerun", "end", "no finding"):
        assert word in card.uncertainty
    assert find_us_spellings(DRAFT_HOLD_OPTIONS) == []
    assert session.draft_candidate is not None


def test_human_edit_releases_the_edited_draft_flagged_and_labelled(tmp_path: Path) -> None:
    session, card = _held(tmp_path)
    session.decide(card.id, "human_edit", "Corrected the wording by hand", draft=json.dumps(_edited_draft()))
    assert session.phase is Phase.REPORTED
    assert session.critic_accepted is False
    assert session.carries_finding is False
    assert session.human_edited is True
    assert session.accepted_draft["draft_id"] == f"human-edit-{card.id}"
    report = (session.run_dir / "report.md").read_text(encoding="utf-8")
    assert EDITED in report
    assert "edited this draft by hand after the Critic declined it" in report
    assert "The Critic did not review it." in report
    log = _events(session)
    assert '"human_edited_draft"' in log
    assert '"human_edited": true' in log
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["human_edited"] is True
    # The saved report and the HTML page keep the label.
    assert main(["report", "--run-dir", str(session.run_dir), "--html"]) == 0
    page = (session.run_dir / "report.html").read_text(encoding="utf-8")
    assert "Human-edited, released with flags" in page
    assert EDITED in page


def test_human_edit_draft_that_fails_code_checks_leaves_the_card_open(tmp_path: Path) -> None:
    session, card = _held(tmp_path)
    bad = _edited_draft()
    bad["sentences"][0]["citations"] = [{"evidence_id": "id-9999", "locator": "p. 1"}]  # type: ignore[index]
    with pytest.raises(GovernanceError, match="failed code checks"):
        session.decide(card.id, "human_edit", "Cite a record that does not exist", draft=bad)
    assert card.status == "open"
    assert session.phase is Phase.HOLD
    assert not (session.run_dir / "report.md").is_file()
    assert '"human_draft_rejected"' in _events(session)
    # A grade the store does not support is also refused.
    wrong_grade = _edited_draft()
    wrong_grade["sentences"][0]["grade"] = "Low"  # type: ignore[index]
    with pytest.raises(GovernanceError):
        session.decide(card.id, "human_edit", "Wrong grade", draft=wrong_grade)
    assert card.status == "open"


def test_human_edit_requires_a_draft_and_rejects_bad_json(tmp_path: Path) -> None:
    session, card = _held(tmp_path)
    with pytest.raises(GovernanceError, match="needs a replacement draft"):
        session.decide(card.id, "human_edit", "No draft given")
    with pytest.raises(GovernanceError, match="not valid JSON"):
        session.decide(card.id, "human_edit", "Broken JSON", draft="{not json")
    with pytest.raises(GovernanceError, match="draft schema"):
        session.decide(card.id, "human_edit", "Missing fields", draft={"sentences": []})
    assert card.status == "open"


def test_draft_applies_only_to_human_edit(tmp_path: Path) -> None:
    session, card = _held(tmp_path)
    with pytest.raises(GovernanceError, match="applies only to human_edit"):
        session.decide(card.id, "accept_flagged", "Release", draft=_edited_draft())
    assert card.status == "open"


def test_end_and_legacy_edit_stop_without_a_finding(tmp_path: Path) -> None:
    session, card = _held(tmp_path, name="end")
    session.decide(card.id, "end", "Stop here")
    assert session.phase is Phase.ESCALATED
    assert not (session.run_dir / "report.md").is_file()

    legacy, legacy_card = _held(tmp_path, name="legacy")
    # A card opened before human_edit existed offered "edit"; it still means end.
    legacy_card.options = ("edit", "accept_flagged", "rerun")
    legacy.decide(legacy_card.id, "edit", "Old card")
    assert legacy.phase is Phase.ESCALATED
    assert not (legacy.run_dir / "report.md").is_file()


def test_cli_draft_export_and_human_edit_round_trip_and_replay(tmp_path: Path, capsys) -> None:
    session, card = _held(tmp_path, name="cli")
    out = tmp_path / "draft.json"
    assert main(["draft", "--run-dir", str(session.run_dir), "--out", str(out)]) == 0
    exported = json.loads(out.read_text(encoding="utf-8"))
    assert exported["sentences"][0]["claim_id"] == "claim-plan-1-0"
    exported["sentences"][0]["text"] = EDITED
    out.write_text(json.dumps(exported), encoding="utf-8")
    code = main(
        [
            "decide",
            "--run-dir",
            str(session.run_dir),
            "--card",
            card.id,
            "--choice",
            "human_edit",
            "--reason",
            "Edited from the CLI",
            "--draft-file",
            str(out),
        ]
    )
    assert code == 0
    capsys.readouterr()
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["phase"] == "reported"
    assert state["human_edited"] is True
    action = [item for item in state["actions"] if item.get("choice") == "human_edit"][0]
    assert action["draft"]["sentences"][0]["text"] == EDITED
    # Replay re-applies the stored human draft and lands on the same projection.
    from tests.test_p3 import _client

    scripts = json.loads(Path(state["scripts"]).read_text(encoding="utf-8"))
    client = _client(scripts["tasks"], scripts["sources"])
    from krios.shuriken.retrieval.fixtures import load_fixture_adapters

    assert replay_run(
        session.run_dir,
        tmp_path / "replayed",
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        adapters=load_fixture_adapters(Path(state["fixtures"])),
    )


# -- (b) envelope round readout ----------------------------------------------------


def test_envelope_readout_shows_follow_up_rounds_that_ran() -> None:
    envelope = {
        "rounds": 2,
        "rounds_used": 0,
        "follow_up_rounds_run": 2,
        "budget_usd": 1.5,
        "follow_up_spent_usd": 1.2,
        "content_hash": "abc",
    }
    lines = envelope_status_lines(envelope, cost_usd=3.0)
    assert "envelope_rounds: 0/2 (plan revisions approved under the envelope)" in lines
    assert "envelope_follow_up_rounds_run: 2" in lines
    legacy = dict(envelope)
    legacy.pop("follow_up_rounds_run")
    assert any("not recorded" in line for line in envelope_status_lines(legacy, cost_usd=3.0))


def test_follow_up_round_under_envelope_is_counted_and_backfilled(tmp_path: Path) -> None:
    from krios.policy import load_policy
    from krios.shuriken.controller import open_session
    from krios.shuriken.retrieval.fixtures import load_fixture_adapters
    from tests.test_envelope import _INSCOPE, _two

    session, _adapters, client, _scripts, fixtures = _two(tmp_path, _INSCOPE, name="count", with_paths=True)
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    # No plan revision was needed, so the revision counter stays at 0 ...
    assert session.envelope["rounds_used"] == 0
    # ... but the rounds that searched are now counted.
    ran = session.envelope["follow_up_rounds_run"]
    assert ran >= 1
    follow_ups = [line for line in _events(session).splitlines() if '"event": "follow_up"' in line]
    assert len(follow_ups) == ran
    assert f'"envelope_round": {ran}' in follow_ups[-1]

    # A run saved before the counter existed gets it from the log when reopened.
    state_path = session.run_dir / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["envelope"].pop("follow_up_rounds_run")
    state_path.write_text(json.dumps(state), encoding="utf-8")
    reopened = open_session(
        session.run_dir,
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        adapters=load_fixture_adapters(fixtures),
        policy=load_policy(),
    )
    assert reopened.envelope["follow_up_rounds_run"] == ran


# -- (d) claim_mismatch tracing ----------------------------------------------------


def test_mismatch_trace_shows_where_the_echoed_claim_splits() -> None:
    trace = mismatch_trace("Spaced practice improves recall in adults.", "Spaced practice improves delayed recall in adults.")
    assert trace["diff_at"] == len("spaced practice improves ")
    assert trace["expected_context"].startswith("spaced practice improves delayed")
    assert "echoed_claim" in trace and "expected_claim" in trace


def test_mismatch_trace_redacts_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-synthetic-secret-123456")
    trace = mismatch_trace("claim sk-ant-synthetic-secret-123456", "claim")
    assert "sk-ant-synthetic-secret-123456" not in json.dumps(trace)


def _mismatch_run(tmp_path: Path, call_log: str | None, name: str):
    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    tasks = _tasks(
        **{f"synthesize:revision={index}": _high_draft() for index in range(3)},
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
    )
    sources = {f"s{index}": _extract() for index in range(1, 3)}
    sources["s3"] = _extract(claim=CLAIM.rstrip(".") + " in every setting.")
    session, _adapters, _client = _start(tmp_path, tasks, sources, rows, name, call_log=call_log)
    return session


def test_full_call_log_records_mismatch_text_and_calls_lists_it(tmp_path: Path, capsys) -> None:
    session = _mismatch_run(tmp_path, "full", "full")
    rejected = [
        json.loads(line)
        for line in _events(session).splitlines()
        if '"extractor_output_rejected"' in line and "claim_mismatch" in line
    ]
    assert rejected, "the scripted s3 reply should be rejected as claim_mismatch"
    assert rejected[0]["source_id"] == "s3"
    assert rejected[0]["expected_claim"] == CLAIM
    assert "every setting" in rejected[0]["echoed_claim"]
    assert rejected[0]["diff_at"] >= 0
    view = render_mismatches(session.run_dir)
    assert "claim_mismatch source=s3" in view
    assert "call detail: llm_calls/" in view
    capsys.readouterr()
    assert main(["calls", "--run-dir", str(session.run_dir), "--mismatches"]) == 0
    assert "total claim_mismatch: 1" in capsys.readouterr().out


def test_summary_call_log_keeps_mismatch_events_short(tmp_path: Path) -> None:
    session = _mismatch_run(tmp_path, "summary", "summary")
    rejected = [line for line in _events(session).splitlines() if "claim_mismatch" in line]
    assert rejected
    assert all("echoed_claim" not in line for line in rejected)
    assert "claim text not recorded" in render_mismatches(session.run_dir)


# -- (e) tests import this checkout ------------------------------------------------


def test_tests_import_this_checkouts_source() -> None:
    assert Path(krios.__file__).resolve().is_relative_to(ROOT / "src")

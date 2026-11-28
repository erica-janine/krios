"""Per-run cost ceiling, wall-clock limit, run-log redaction, and retention.

Every model here is a MockLLM. Usage numbers and the clock are synthetic.
No test calls a model or the network.
"""

from __future__ import annotations

import json
import os
import tomllib
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from krios.cli import main
from krios.http import HttpTimeout
from krios.llm import LLMClient, LLMResponse
from krios.policy import ModelSpec, PolicyError, load_policy, policy_from_mapping
from krios.providers.anthropic import parse_anthropic_usage
from krios.providers.mock import MockLLM
from krios.providers.xai import parse_xai_usage
from krios.run_log import REDACTED, RunLog, prune_run_logs, render_calls
from krios.shuriken.budget import (
    COST_CEILING,
    FALLBACK_INPUT_USD_PER_MTOK,
    FALLBACK_OUTPUT_USD_PER_MTOK,
    WALL_CLOCK,
    RunMeter,
)
from krios.shuriken.controller import Phase, open_session
from krios.shuriken.decisions import BUDGET_NOTE
from krios.shuriken.retrieval.fixtures import load_fixture_adapters
from test_p3 import (
    EXCERPT,
    QUERY,
    QUESTION,
    _dump,
    _extract,
    _keep,
    _open,
    _plan,
    _row,
    _score,
)


def _tasks() -> dict[str, object]:
    return {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "plan:depth=2:parent=plan-1": {"plans": [_plan("plan-1b", query="synthetic recall practice refined")]},
        "critic:plan": _score(),
        **{f"critic:tier:s{index}": _keep() for index in range(1, 4)},
    }


def _sources() -> dict[str, object]:
    return {f"s{index}": _extract() for index in range(1, 4)}


def _mock(usage: tuple[int, int] | None = None) -> MockLLM:
    return MockLLM(
        by_task={key: _dump(value) for key, value in _tasks().items()},
        by_source={key: _dump(value) for key, value in _sources().items()},
        usage=usage,
    )


def _fixtures(tmp_path: Path) -> Path:
    path = tmp_path / "fixtures.json"
    rows = [_row(f"s{index}", QUERY, EXCERPT) for index in range(1, 4)]
    path.write_text(json.dumps({"openalex": rows}), encoding="utf-8")
    return path


def _session(
    tmp_path: Path,
    policy,
    *,
    planner: LLMClient,
    extractor: LLMClient,
    name: str = "run",
    call_log: str | None = None,
):
    adapters = load_fixture_adapters(_fixtures(tmp_path))
    return open_session(
        tmp_path / name,
        researcher_client=planner,
        critic_client=planner,
        extractor_client=extractor,
        adapters=adapters,
        policy=policy,
        call_log=call_log,
    )


def _events(run_dir: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def test_cost_meter_prices_reported_and_estimated_usage() -> None:
    spec = ModelSpec("anthropic", "anthropic", "claude-opus-5-5", 0.0, None, 4.0, 20.0)
    meter = RunMeter()
    reported = LLMResponse("ok", "claude-opus-5-5", "anthropic", input_tokens=1_000_000, output_tokens=100_000)
    assert meter.record(spec, reported, prompt="", system=None) == pytest.approx(6.0)
    estimated = LLMResponse("x" * 30, "claude-opus-5-5", "anthropic")
    cost = meter.record(spec, estimated, prompt="p" * 300, system=None)
    assert cost == pytest.approx((100 * 4.0 + 10 * 20.0) / 1_000_000)
    assert meter.estimated_calls == 1
    unpriced = ModelSpec("anthropic", "anthropic", "claude-opus-5-5", 0.0)
    fallback = meter.record(
        unpriced,
        LLMResponse("ok", "m", "anthropic", input_tokens=1_000_000, output_tokens=1_000_000),
        prompt="",
        system=None,
    )
    assert fallback == pytest.approx(FALLBACK_INPUT_USD_PER_MTOK + FALLBACK_OUTPUT_USD_PER_MTOK)
    assert meter.record(spec, LLMResponse("ok", "mock", "mock"), prompt="p" * 300, system=None) == 0.0
    assert parse_anthropic_usage(
        json.dumps({"usage": {"input_tokens": 10, "cache_read_input_tokens": 5, "output_tokens": 7}}).encode()
    ) == (15, 7)
    assert parse_xai_usage(json.dumps({"usage": {"input_tokens": 11, "output_tokens": 3}}).encode()) == (11, 3)
    assert parse_xai_usage(b"{}") == (None, None)


def test_cost_ceiling_halts_before_the_next_call_and_resumes_without_double_extraction(tmp_path: Path) -> None:
    base = load_policy()
    # Sonnet at $2 / $10 per MTok: 1000 in + 500 out is $0.007 a call. A
    # $0.01 ceiling allows two extraction calls and refuses the third.
    policy = replace(
        base,
        budget=replace(base.budget, per_run_cost_ceiling_usd=0.01),
        extraction=replace(base.extraction, max_concurrency=1),
    )
    planner = _mock()
    extractor = _mock(usage=(1000, 500))
    session = _session(tmp_path, policy, planner=planner, extractor=extractor)
    session.start(QUESTION)
    view = session.approve("Scope is right")

    assert len(extractor.calls) == 2
    assert view.phase == Phase.ESCALATED.value
    assert session.carries_finding is False
    # The two replies already paid for are kept, not thrown away with the batch.
    assert len(session.engine.store.evidence()) == 2
    kept = [event for event in _events(session.run_dir) if event["event"] == "budget_halt_kept_results"]
    assert kept and kept[-1]["kept_pairs"] == 2 and kept[-1]["refused_pairs"] == 1
    card = _open(session, "budget_or_cap")
    assert BUDGET_NOTE in card.uncertainty
    assert "cost ceiling of $0.01" in card.uncertainty
    assert card.options == ("end", "resume")
    halted = [event for event in _events(session.run_dir) if event["event"] == "budget_escalated"]
    assert halted[-1]["halt_code"] == COST_CEILING
    assert halted[-1]["cost_usd"] == pytest.approx(0.014)
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["halt_code"] == COST_CEILING
    assert state["meter"]["cost_usd"] == pytest.approx(0.014)

    # A fresh process reads the saved state. The researcher raises the
    # ceiling in policy, then resumes with a logged reason.
    raised = replace(policy, budget=replace(policy.budget, per_run_cost_ceiling_usd=1.0))
    resumed = _session(tmp_path, raised, planner=planner, extractor=extractor)
    assert resumed.phase is Phase.ESCALATED
    assert resumed.meter.cost_usd == pytest.approx(0.014)
    resumed.decide(card.id, "resume", "Raise the synthetic ceiling for this run")
    assert resumed.phase is not Phase.ESCALATED
    assert len(resumed.engine.store.evidence()) == 3
    # Only the refused pair is called again. Before, all three were re-billed.
    assert len(extractor.calls) == 3
    assert resumed.meter.grants == 2
    assert any(item.made_by == "human" for item in resumed.engine.store.decisions())


def test_wall_clock_halts_cleanly_and_resume_plans_again(tmp_path: Path) -> None:
    policy = load_policy()
    assert policy.budget.wall_clock_seconds == 1800
    ticks = iter(range(0, 1_000_000, 1000))
    planner = _mock()
    session = _session(tmp_path, policy, planner=planner, extractor=_mock())
    session.meter.monotonic = lambda: float(next(ticks))
    view = session.start(QUESTION)

    assert view.phase == Phase.ESCALATED.value
    assert session.plan is None
    assert len(planner.calls) == 0
    card = _open(session, "budget_or_cap")
    assert "time limit of 1800 seconds" in card.uncertainty
    halted = [event for event in _events(session.run_dir) if event["event"] == "budget_escalated"]
    assert halted[-1]["halt_code"] == WALL_CLOCK
    assert halted[-1]["wall_clock_ceiling_seconds"] == 1800
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    assert state["resume_phase"] == Phase.NEW.value
    assert state["meter"]["active_seconds"] >= 1800

    resumed = _session(tmp_path, policy, planner=planner, extractor=_mock())
    resumed.decide(card.id, "resume", "Allow another synthetic half hour")
    assert resumed.meter.grants == 2
    assert resumed.phase is Phase.AWAIT_APPROVAL
    assert resumed.plan is not None and resumed.plan["approved"] is False


def test_end_on_a_budget_card_stops_without_a_finding(tmp_path: Path) -> None:
    base = load_policy()
    policy = replace(base, budget=replace(base.budget, per_run_cost_ceiling_usd=0.000001))
    planner = _mock(usage=(10, 10))
    session = _session(tmp_path, policy, planner=planner, extractor=_mock())
    session.start(QUESTION)
    assert len(planner.calls) == 1
    card = _open(session, "budget_or_cap")
    session.decide(card.id, "end", "Stop the synthetic run here")
    assert session.carries_finding is False
    assert session.report_name is None


def test_run_log_redacts_secrets_and_controller_turns_it_on(tmp_path: Path, monkeypatch) -> None:
    fake = "sk-ant-synthetic-NOTAKEY-0000"
    monkeypatch.setenv("ANTHROPIC_API_KEY", fake)
    log = RunLog(tmp_path / "events.jsonl", redact=True)
    log.record(
        "note",
        text=f"key {fake} mail someone@example.org header Bearer abc123def456ghi789",
        nested={"items": ["api_key=zzzzzz999999", "the authorization process"]},
    )
    written = (tmp_path / "events.jsonl").read_text(encoding="utf-8")
    assert fake not in written
    assert "someone@example.org" not in written
    assert "abc123def456ghi789" not in written
    assert "zzzzzz999999" not in written
    assert "the authorization process" in written
    assert REDACTED in written

    plain = RunLog(tmp_path / "plain.jsonl")
    plain.record("note", text="someone@example.org")
    assert "someone@example.org" in (tmp_path / "plain.jsonl").read_text(encoding="utf-8")

    session = _session(tmp_path, load_policy(), planner=_mock(), extractor=_mock(), name="wired")
    assert session.engine.log is not None and session.engine.log.redact is True


def _run_dir(root: Path, name: str, *, phase: str, open_card: bool, age_days: float, now: datetime) -> Path:
    run_dir = root / name
    run_dir.mkdir(parents=True)
    cards = [{"id": "card-1", "status": "open" if open_card else "resolved"}]
    (run_dir / "state.json").write_text(json.dumps({"phase": phase, "cards": cards}), encoding="utf-8")
    (run_dir / "report.md").write_text("# Synthetic report\n", encoding="utf-8")
    log = run_dir / "events.jsonl"
    log.write_text('{"event": "a"}\n{"event": "b"}\n', encoding="utf-8")
    stamp = (now - timedelta(days=age_days)).timestamp()
    os.utime(log, (stamp, stamp))
    return run_dir


def test_retention_prunes_only_old_finished_run_logs(tmp_path: Path, capsys) -> None:
    now = datetime(2026, 11, 25, tzinfo=timezone.utc)
    root = tmp_path / "runs"
    old_done = _run_dir(root, "old-done", phase="reported", open_card=False, age_days=120, now=now)
    old_ended = _run_dir(root, "old-ended", phase="escalated", open_card=False, age_days=95, now=now)
    old_open = _run_dir(root, "old-open", phase="escalated", open_card=True, age_days=200, now=now)
    old_waiting = _run_dir(root, "old-waiting", phase="await_approval", open_card=True, age_days=200, now=now)
    recent = _run_dir(root, "recent", phase="reported", open_card=False, age_days=30, now=now)

    preview = prune_run_logs(root, 90, now=now, dry_run=True)
    assert set(preview.pruned) == {old_done, old_ended}
    assert (old_done / "events.jsonl").is_file()

    result = prune_run_logs(root, 90, now=now)
    assert set(result.pruned) == {old_done, old_ended}
    assert set(result.skipped_open) == {old_open, old_waiting}
    assert result.kept == (recent,)
    for run_dir in (old_done, old_ended):
        assert not (run_dir / "events.jsonl").exists()
        assert (run_dir / "state.json").is_file() and (run_dir / "report.md").is_file()
        tombstone = json.loads((run_dir / "events.pruned.json").read_text(encoding="utf-8"))
        assert tombstone["events_removed"] == 2
        assert tombstone["retention_days"] == 90
    for run_dir in (old_open, old_waiting, recent):
        assert (run_dir / "events.jsonl").is_file()
    assert prune_run_logs(root, None, now=now).pruned == ()

    # The CLI reads retention_days (90) from the shipped policy.
    cli_root = tmp_path / "cli"
    stale = _run_dir(cli_root, "stale", phase="reported", open_card=False, age_days=400, now=datetime.now(timezone.utc))
    assert main(["prune-logs", "--root", str(cli_root), "--dry-run"]) == 0
    assert (stale / "events.jsonl").is_file()
    assert "would prune" in capsys.readouterr().out
    assert main(["prune-logs", "--root", str(cli_root)]) == 0
    assert not (stale / "events.jsonl").exists()
    assert "retention_days=90 pruned=1" in capsys.readouterr().out


_SECRET = "sk-ant-synthetic-NOTAKEY-0000"


class _Boom(LLMClient):
    """Fails the first call. The message carries a synthetic key so the log must scrub it."""

    def __init__(self, secret: str) -> None:
        self.secret = secret

    def complete(self, prompt, *, system=None, temperature=None, output_schema=None) -> LLMResponse:
        raise HttpTimeout(f"timed out {self.secret}")


def test_call_log_summary_full_and_off_redact_secrets_and_the_viewer_filters(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", _SECRET)
    policy = load_policy()
    assert policy.run_log.call_log == "summary"
    question = f"How is {_SECRET} discussed for someone@example.org in public research?"

    planner = _mock(usage=(120, 30))
    summary = _session(tmp_path, policy, planner=planner, extractor=_mock(), name="summary")
    summary.start(question)
    log_text = (summary.run_dir / "llm_calls.jsonl").read_text(encoding="utf-8")
    assert _SECRET not in log_text
    assert "someone@example.org" not in log_text
    assert not (summary.run_dir / "llm_calls").exists()
    rows = [json.loads(line) for line in log_text.splitlines()]
    assert rows
    assert len(rows) == len(planner.calls)
    agents = {row["agent"] for row in rows}
    assert agents <= {"researcher", "extractor_evaluator", "critic", "synthesizer"}
    assert "researcher" in agents and "critic" in agents
    for row in rows:
        assert set(row) >= {"agent", "model", "timestamp", "tokens_in", "tokens_out", "cost_usd", "duration_seconds", "outcome"}
        assert row["outcome"] == "ok"
        assert row["tokens_in"] == 120 and row["tokens_out"] == 30
        assert row["duration_seconds"] >= 0
        assert "prompt" not in row and "response" not in row
    assert sum(row["cost_usd"] for row in rows) == pytest.approx(summary.meter.cost_usd)
    models = [event for event in _events(summary.run_dir) if event["event"] == "models"]
    assert models[0]["call_log"] == "summary"
    listed = render_calls(summary.run_dir, agent="critic")
    assert "critic " in listed or listed.startswith("critic ")
    assert "researcher" not in listed
    assert render_calls(summary.run_dir, agent="critic", full=True).count("full detail was not recorded") == listed.count("\n") + 1
    assert render_calls(summary.run_dir, agent="no-such-agent") == "No calls for agent no-such-agent."

    full = _session(tmp_path, policy, planner=_mock(usage=(120, 30)), extractor=_mock(), name="full", call_log="full")
    full.start(question)
    full_text = (full.run_dir / "llm_calls.jsonl").read_text(encoding="utf-8")
    detail_dir = full.run_dir / "llm_calls"
    details = sorted(detail_dir.glob("*.json"))
    assert details
    assert _SECRET not in full_text and "someone@example.org" not in full_text
    combined = "\n".join(path.read_text(encoding="utf-8") for path in details)
    assert _SECRET not in combined
    assert "someone@example.org" not in combined
    assert REDACTED in combined
    shown = render_calls(full.run_dir, agent="researcher", full=True)
    assert REDACTED in shown
    assert _SECRET not in shown
    assert "prompt:" in shown and "response:" in shown

    quiet = _session(tmp_path, policy, planner=_mock(), extractor=_mock(), name="off", call_log="off")
    quiet.start(QUESTION)
    assert not (quiet.run_dir / "llm_calls.jsonl").exists()
    assert not (quiet.run_dir / "llm_calls").exists()
    assert [event for event in _events(quiet.run_dir) if event["event"] == "models"][0]["call_log"] == "off"
    assert main(["calls", "--run-dir", str(quiet.run_dir)]) == 0
    assert "No per-call log for this run." in capsys.readouterr().out

    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["run_log"]["call_log"] = "verbose"
    with pytest.raises(PolicyError, match="call_log"):
        policy_from_mapping(raw)


def test_failed_call_is_logged_without_the_key(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", _SECRET)
    session = _session(
        tmp_path,
        load_policy(),
        planner=_Boom(_SECRET),
        extractor=_mock(),
        name="boom",
        call_log="full",
    )
    with pytest.raises(HttpTimeout) as caught:
        session.start(f"What does {_SECRET} mean for someone@example.org?")
    assert _SECRET not in str(caught.value)
    assert "researcher (claude-opus-5-5):" in str(caught.value)
    text = (session.run_dir / "llm_calls.jsonl").read_text(encoding="utf-8")
    detail = next((session.run_dir / "llm_calls").glob("*.json")).read_text(encoding="utf-8")
    assert '"outcome": "timeout"' in text
    assert _SECRET not in text and _SECRET not in detail
    assert "someone@example.org" not in detail
    assert REDACTED in detail


def test_prune_logs_deletes_call_logs_with_events(tmp_path: Path) -> None:
    now = datetime(2026, 11, 25, tzinfo=timezone.utc)
    root = tmp_path / "runs"
    old = _run_dir(root, "old", phase="reported", open_card=False, age_days=120, now=now)
    (old / "llm_calls.jsonl").write_text('{"agent": "critic"}\n', encoding="utf-8")
    detail = old / "llm_calls"
    detail.mkdir()
    (detail / "0001.json").write_text('{"prompt": "synthetic"}\n', encoding="utf-8")
    stamp = (now - timedelta(days=120)).timestamp()
    os.utime(old / "llm_calls.jsonl", (stamp, stamp))
    recent = _run_dir(root, "recent", phase="reported", open_card=False, age_days=10, now=now)
    (recent / "llm_calls.jsonl").write_text('{"agent": "researcher"}\n', encoding="utf-8")
    calls_only = _run_dir(root, "calls-only", phase="escalated", open_card=False, age_days=200, now=now)
    (calls_only / "events.jsonl").unlink()
    (calls_only / "llm_calls.jsonl").write_text('{"agent": "critic"}\n{"agent": "critic"}\n', encoding="utf-8")
    os.utime(calls_only / "llm_calls.jsonl", (stamp, stamp))

    preview = prune_run_logs(root, 90, now=now, dry_run=True)
    assert old in preview.pruned and calls_only in preview.pruned
    assert (old / "llm_calls.jsonl").is_file() and (detail / "0001.json").is_file()

    result = prune_run_logs(root, 90, now=now)
    assert old in result.pruned and calls_only in result.pruned
    assert recent in result.kept
    assert not (old / "events.jsonl").exists()
    assert not (old / "llm_calls.jsonl").exists()
    assert not detail.exists()
    assert (old / "state.json").is_file()
    tombstone = json.loads((old / "events.pruned.json").read_text(encoding="utf-8"))
    assert tombstone["events_removed"] == 2
    assert tombstone["call_log_lines_removed"] == 1
    assert tombstone["call_detail_files_removed"] == 1
    assert not (calls_only / "llm_calls.jsonl").exists()
    only = json.loads((calls_only / "events.pruned.json").read_text(encoding="utf-8"))
    assert only["events_removed"] == 0
    assert only["call_log_lines_removed"] == 2
    assert (recent / "llm_calls.jsonl").is_file()
    assert (recent / "events.jsonl").is_file()

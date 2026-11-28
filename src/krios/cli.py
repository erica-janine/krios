"""Command line for one Shuriken run directory.

``krios run`` plans and stops for approval. ``krios approve-plan`` and
``krios decide`` record human decisions and continue. ``approve-plan`` can
grant a follow-up envelope (``--allow-follow-ups`` and ``--follow-up-budget``);
without those flags the policy decides, and the shipped policy grants none.
``krios stop`` ends a run that has not yet written a report. When the gate
is ready, approve and decide continue through synthesis and write a report
if the draft passes. ``krios resume`` reloads a run after a crash, catches
``state.json`` up to the event log and the store, and continues until the
next blocking card. ``krios reextract`` retries extractor calls that failed
in the provider. ``krios status`` reads the directory, including any
envelope and the revisions code auto-approved under it. ``krios report``
prints the Markdown report. ``krios report --html`` also writes a
self-contained HTML file. ``krios replay`` runs the same decisions again
and compares the governance projection. ``krios calls`` prints the per-call
model log. ``krios prune-logs`` applies the run-log retention period in
``[run_log]`` to ``events.jsonl`` and the per-call log. There is no web UI.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from krios import __version__
from krios.evidence_store import EvidenceStore
from krios.governance.errors import GovernanceError
from krios.http import HttpError
from krios.policy import Policy, load_policy
from krios.providers.factory import build_llm, llm_mode
from krios.providers.mock import MockLLM
from krios.run_log import prune_run_logs, render_calls, render_mismatches
from krios.shuriken.agents.schemas import SynthesisDraft
from krios.shuriken.controller import open_session, replay_run
from krios.shuriken.decisions import RunView
from krios.shuriken.report import (
    REPORT_FILENAME,
    critic_reason_lines,
    critic_reasons_from_state,
    run_identifier,
)
from krios.shuriken.report_html import HTML_FILENAME, render_html
from krios.shuriken.report_view import build_report_view, render_markdown
from krios.shuriken.retrieval.errors import RetrievalError
from krios.shuriken.coverage import uncovered_question_notes
from krios.shuriken.envelope import envelope_status_lines, report_governance_notes
from krios.shuriken.retrieval.fixtures import load_fixture_adapters
from krios.shuriken.retrieval.live import load_live_adapters
from krios.shuriken.retrieval.types import AdapterFailure, SourceAdapter

_STATE = "state.json"
_STORE = "evidence.sqlite"


def main(argv: list[str] | None = None) -> int:
    """Run a subcommand. Returns a process status code."""
    parser = argparse.ArgumentParser(prog="krios")
    parser.add_argument("--version", action="version", version=f"krios {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Plan a question and wait for approval")
    run.add_argument("--question", required=True)
    run.add_argument("--run-dir", required=True, type=Path)
    run.add_argument("--policy", type=Path)
    run.add_argument("--fixtures", type=Path)
    run.add_argument("--scripts", type=Path)
    run.add_argument("--max-steps", type=int, default=20)
    _add_call_log(run)
    _add_mailto(run)

    approve = sub.add_parser("approve-plan", help="Approve the frozen plan and continue")
    approve.add_argument("--run-dir", required=True, type=Path)
    approve.add_argument("--reason", required=True)
    approve.add_argument(
        "--allow-follow-ups",
        type=int,
        default=None,
        help="Pre-approve up to N follow-up plan revisions inside a bounded envelope (0 opts out)",
    )
    approve.add_argument(
        "--follow-up-budget",
        type=float,
        default=None,
        help="USD spend cap for follow-up work under the envelope",
    )
    _add_call_log(approve)
    _add_mailto(approve)

    decide = sub.add_parser("decide", help="Resolve one decision card")
    decide.add_argument("--run-dir", required=True, type=Path)
    decide.add_argument("--card", required=True)
    decide.add_argument("--choice", required=True)
    decide.add_argument("--reason", required=True)
    decide.add_argument("--scope")
    decide.add_argument("--tier")
    decide.add_argument(
        "--allow-follow-ups",
        type=int,
        default=None,
        help="When --choice approve, pre-approve up to N follow-up plan revisions (0 opts out)",
    )
    decide.add_argument(
        "--follow-up-budget",
        type=float,
        default=None,
        help="When --choice approve, USD spend cap for follow-up work under the envelope",
    )
    decide.add_argument(
        "--edit-mode",
        choices=("text", "replan"),
        default=None,
        help=(
            "How a plan-approval edit is applied. replan runs the Researcher again "
            "when the scope changes. text only replaces the scope string. "
            "The default is replan when the scope changes."
        ),
    )
    decide.add_argument(
        "--draft-file",
        type=Path,
        default=None,
        help=(
            "With --choice human_edit on a draft_review_failed card: a JSON file with the "
            "replacement draft, in the same schema as `krios draft` prints. It must pass "
            "the same code checks as a model draft."
        ),
    )
    decide.add_argument(
        "--draft-text",
        default=None,
        help="With --choice human_edit: the replacement draft as JSON text instead of a file.",
    )
    _add_call_log(decide)
    _add_mailto(decide)

    draft = sub.add_parser(
        "draft",
        help="Print the held draft (draft_candidate) as JSON, to edit for human_edit",
    )
    draft.add_argument("--run-dir", required=True, type=Path)
    draft.add_argument("--out", type=Path, default=None, help="Write the JSON to this file instead of stdout")

    resume = sub.add_parser(
        "resume",
        help="Reconcile a run with its log and store, then continue until a blocking card",
    )
    resume.add_argument("--run-dir", required=True, type=Path)
    _add_call_log(resume)
    _add_mailto(resume)

    reextract = sub.add_parser(
        "reextract",
        help="Retry extractor calls that failed because the provider or the transport failed",
    )
    reextract.add_argument("--run-dir", required=True, type=Path)
    _add_call_log(reextract)
    _add_mailto(reextract)

    halt = sub.add_parser("stop", help="Stop the run before the next step. No finding is written")
    halt.add_argument("--run-dir", required=True, type=Path)
    halt.add_argument("--reason", required=True)

    calls = sub.add_parser("calls", help="Show the per-call model log")
    calls.add_argument("--run-dir", required=True, type=Path)
    calls.add_argument("--agent", help="Show only this role: researcher, extractor_evaluator, critic, or synthesizer")
    calls.add_argument("--full", action="store_true", help="Print the redacted prompt and response when they were recorded")
    calls.add_argument(
        "--mismatches",
        action="store_true",
        help=(
            "List claim_mismatch rejections. With a full call log, show the echoed and expected "
            "claim text, where they split, and the matching call detail files"
        ),
    )

    status = sub.add_parser("status", help="Show the phase, plan, cards, and grades")
    status.add_argument("--run-dir", required=True, type=Path)

    replay = sub.add_parser("replay", help="Replay a run and compare the projection")
    replay.add_argument("--run-dir", required=True, type=Path)
    replay.add_argument("--dest", type=Path)
    _add_mailto(replay)

    report = sub.add_parser("report", help="Print the Markdown report")
    report.add_argument("--run-dir", required=True, type=Path)
    report.add_argument(
        "--html",
        action="store_true",
        help="Also write report.html, a self-contained file, and print that instead of Markdown",
    )

    prune = sub.add_parser("prune-logs", help="Delete run logs older than [run_log].retention_days")
    prune.add_argument("--root", required=True, type=Path, help="A run directory or a folder of run directories")
    prune.add_argument("--policy", type=Path)
    prune.add_argument("--dry-run", action="store_true", help="List what would be pruned and delete nothing")

    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            return _run(args)
        if args.command == "approve-plan":
            return _approve(args)
        if args.command == "decide":
            return _decide(args)
        if args.command == "resume":
            return _resume_run(args)
        if args.command == "reextract":
            return _reextract(args)
        if args.command == "stop":
            return _stop(args)
        if args.command == "draft":
            return _draft(args)
        if args.command == "status":
            print(render_status(args.run_dir))
            return 0
        if args.command == "replay":
            return _replay(args)
        if args.command == "report":
            return _report(args)
        if args.command == "calls":
            return _calls(args)
        if args.command == "prune-logs":
            return _prune(args)
    except (GovernanceError, OSError, ValueError, KeyError, RetrievalError, HttpError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"Unknown command {args.command}", file=sys.stderr)
    return 2


def render_status(run_dir: Path) -> str:
    """Plain-text status. Reading it does not advance the run clock."""
    state = _read_state(run_dir)
    plan = state.get("plan") if isinstance(state.get("plan"), dict) else {}
    lines = [
        f"phase: {state.get('phase')}",
        f"question: {state.get('question', '')}",
        f"plan_version: {plan.get('version') if plan else ''}",
        f"plan_approved: {str(bool(plan.get('approved'))).lower() if plan else 'false'}",
        f"plan_hash: {plan.get('content_hash', '') if plan else ''}",
        f"plan_scope: {plan.get('scope', '') if plan else ''}",
    ]
    uncovered = plan.get("uncovered_question_parts") if plan else None
    if isinstance(uncovered, list) and uncovered:
        lines.append("uncovered_question_parts: " + " | ".join(str(item) for item in uncovered))
    lines.extend(
        [
            f"steps: {state.get('steps', 0)}",
            f"carries_finding: {str(bool(state.get('carries_finding'))).lower()}",
        ]
    )
    if state.get("stopped"):
        lines.append("stopped: true")
    meter_for_envelope = state.get("meter") if isinstance(state.get("meter"), dict) else {}
    lines.extend(
        envelope_status_lines(
            state.get("envelope"),
            cost_usd=float(meter_for_envelope.get("cost_usd", 0.0)),  # type: ignore[union-attr]
        )
    )
    meter = state.get("meter")
    if isinstance(meter, dict):
        lines.append(f"estimated_spend_usd: {float(meter.get('cost_usd', 0.0)):.4f}")
        lines.append(f"active_seconds: {float(meter.get('active_seconds', 0.0)):.1f}")
    handoff = state.get("handoff")
    if isinstance(handoff, dict) and handoff.get("note"):
        lines.append(f"handoff: {handoff['note']}")
    if state.get("report"):
        lines.append(f"report: {state['report']}")
    unavailable = state.get("unavailable_adapters")
    if isinstance(unavailable, dict) and unavailable:
        lines.append("unavailable_adapters:")
        for name in sorted(unavailable):
            lines.append(f"- {name}: {unavailable[name]}")
    skipped = state.get("skipped_queries")
    if isinstance(skipped, dict) and skipped:
        lines.append("skipped_queries:")
        for key in sorted(skipped):
            adapter, _, query = str(key).partition("\t")
            lines.append(f"- {adapter}: {query} ({skipped[key]})")
    lines.append("cards:")
    cards = state.get("cards", [])
    if isinstance(cards, list):
        for card in cards:
            if not isinstance(card, dict):
                continue
            lines.append(
                f"- {card.get('id')} {card.get('trigger')} {card.get('status')} "
                f"[{card.get('mode')}] {card.get('uncertainty')}"
            )
            card_parts = card.get("uncovered_question_parts")
            if isinstance(card_parts, list) and card_parts:
                lines.append(
                    "  uncovered_question_parts: " + " | ".join(str(item) for item in card_parts)
                )
            lines.extend(_card_review_lines(card))
    lines.append("grades:")
    store_path = run_dir / _STORE
    if store_path.is_file():
        store = EvidenceStore(store_path)
        try:
            for claim in store.claims():
                lines.append(
                    f"- {claim.id} {claim.grade} contested={str(claim.contested).lower()} "
                    f"carries_finding={str(claim.carries_finding).lower()}"
                )
        finally:
            store.close()
    return "\n".join(lines)


def _prune(args: argparse.Namespace) -> int:
    policy = load_policy(args.policy) if args.policy else load_policy()
    days = policy.run_log.retention_days
    if days is None:
        print("run_log.retention_days is not set; nothing is pruned.")
        return 0
    if not args.root.is_dir():
        raise OSError(f"{args.root} is not a directory")
    result = prune_run_logs(args.root, days, dry_run=args.dry_run)
    verb = "would prune" if args.dry_run else "pruned"
    for path in result.pruned:
        print(f"{verb}: {path}")
    for path in result.skipped_open:
        print(f"kept (still waiting for a decision): {path}")
    print(
        f"retention_days={days} {verb}={len(result.pruned)} "
        f"within_retention={len(result.kept)} open={len(result.skipped_open)}"
    )
    return 0


def _run(args: argparse.Namespace) -> int:
    policy = load_policy(args.policy) if args.policy else load_policy()
    scripts = _abs(args.scripts)
    fixtures = _abs(args.fixtures)
    _require_scripts(scripts)
    researcher, critic, extractor, synthesizer = _role_clients(policy, scripts)
    adapters, failures = _adapters(fixtures, mailto=args.openalex_mailto, policy=policy)
    session = open_session(
        args.run_dir,
        researcher_client=researcher,
        critic_client=critic,
        extractor_client=extractor,
        synthesizer_client=synthesizer,
        adapters=adapters,
        adapter_failures=failures,
        policy=policy,
        max_steps=args.max_steps,
        fixtures_path=fixtures,
        scripts_path=scripts,
        policy_path=_abs(args.policy),
        call_log=args.call_log,
    )
    view = session.start(args.question)
    print(render_view(view))
    return 0


def _approve(args: argparse.Namespace) -> int:
    session = _resume(args.run_dir, call_log=args.call_log, mailto=args.openalex_mailto)
    view = session.approve(
        args.reason,
        allow_follow_ups=args.allow_follow_ups,
        follow_up_budget=args.follow_up_budget,
    )
    print(render_view(view))
    return 0


def _resume_run(args: argparse.Namespace) -> int:
    session = _resume(args.run_dir, call_log=args.call_log, mailto=args.openalex_mailto)
    view = session.resume()
    print(render_view(view))
    return 0


def _reextract(args: argparse.Namespace) -> int:
    session = _resume(args.run_dir, call_log=args.call_log, mailto=args.openalex_mailto)
    view = session.reextract()
    print(render_view(view))
    return 0


def _decide(args: argparse.Namespace) -> int:
    session = _resume(args.run_dir, call_log=args.call_log, mailto=args.openalex_mailto)
    draft_payload: str | None = None
    if args.draft_file is not None and args.draft_text is not None:
        raise GovernanceError("Use --draft-file or --draft-text, not both")
    if args.draft_file is not None:
        draft_payload = args.draft_file.read_text(encoding="utf-8")
    elif args.draft_text is not None:
        draft_payload = args.draft_text
    view = session.decide(
        args.card,
        args.choice,
        args.reason,
        draft=draft_payload,
        scope=args.scope,
        tier=args.tier,
        allow_follow_ups=args.allow_follow_ups,
        follow_up_budget=args.follow_up_budget,
        edit_mode=args.edit_mode,
    )
    print(render_view(view))
    return 0


def _draft(args: argparse.Namespace) -> int:
    """Print the held draft as JSON. This does not call a model or advance the run."""
    state = _read_state(args.run_dir)
    candidate = state.get("draft_candidate")
    if not isinstance(candidate, dict):
        raise GovernanceError("This run has no held draft to edit.")
    text = json.dumps(candidate, indent=2, ensure_ascii=False) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote the held draft to {args.out}")
    else:
        print(text, end="")
    return 0


def _stop(args: argparse.Namespace) -> int:
    session = _resume(args.run_dir, call_log=None)
    view = session.stop(args.reason)
    print(render_view(view))
    return 0


def _calls(args: argparse.Namespace) -> int:
    """Print the per-call log. Reading it does not advance the run."""
    _read_state(args.run_dir)
    if args.mismatches:
        print(render_mismatches(args.run_dir))
        return 0
    print(render_calls(args.run_dir, agent=args.agent, full=args.full))
    return 0


def _replay(args: argparse.Namespace) -> int:
    state = _read_state(args.run_dir)
    dest = args.dest or (args.run_dir / "replay")
    policy = load_policy(state.get("policy")) if state.get("policy") else load_policy()
    scripts = _optional(state.get("scripts"))
    fixtures = _optional(state.get("fixtures"))
    _require_scripts(scripts)
    researcher, critic, extractor, synthesizer = _role_clients(policy, scripts)
    adapters, failures = _adapters(fixtures, mailto=args.openalex_mailto, policy=policy)
    matched = replay_run(
        args.run_dir,
        dest,
        researcher_client=researcher,
        critic_client=critic,
        extractor_client=extractor,
        synthesizer_client=synthesizer,
        adapters=adapters,
        adapter_failures=failures,
        policy=policy,
    )
    print("replay: match" if matched else "replay: differ")
    return 0 if matched else 1


def _resume(run_dir: Path, *, call_log: str | None, mailto: str | None = None):
    state = _read_state(run_dir)
    policy = load_policy(state.get("policy")) if state.get("policy") else load_policy()
    scripts = _optional(state.get("scripts"))
    fixtures = _optional(state.get("fixtures"))
    _require_scripts(scripts)
    researcher, critic, extractor, synthesizer = _role_clients(policy, scripts)
    adapters, failures = _adapters(fixtures, mailto=mailto, policy=policy)
    return open_session(
        run_dir,
        researcher_client=researcher,
        critic_client=critic,
        extractor_client=extractor,
        synthesizer_client=synthesizer,
        adapters=adapters,
        adapter_failures=failures,
        policy=policy,
        call_log=call_log,
    )


def render_view(view: RunView) -> str:
    """One-screen summary after a command."""
    lines = [
        f"phase: {view.phase}",
    ]
    if view.notice:
        lines.append(f"notice: {view.notice}")
    lines.extend(
        [
            f"plan_version: {'' if view.plan_version is None else view.plan_version}",
            f"plan_approved: {str(view.plan_approved).lower()}",
            f"plan_hash: {view.plan_hash or ''}",
            f"carries_finding: {str(view.carries_finding).lower()}",
        ]
    )
    if view.stopped:
        lines.append("stopped: true")
    lines.extend(view.envelope_lines)
    if view.handoff_note:
        lines.append(f"handoff: {view.handoff_note}")
    if view.report:
        lines.append(f"report: {view.report}")
    open_cards = [card for card in view.cards if card.get("status") == "open"]
    if open_cards:
        lines.append("open_cards:")
        for card in open_cards:
            lines.append(f"- {card.get('id')} {card.get('trigger')} {card.get('uncertainty')}")
            card_parts = card.get("uncovered_question_parts")
            if isinstance(card_parts, list) and card_parts:
                lines.append(
                    "  uncovered_question_parts: " + " | ".join(str(item) for item in card_parts)
                )
            lines.extend(_card_review_lines(card))
    return "\n".join(lines)


def _card_review_lines(card: dict[str, object]) -> list[str]:
    """Critic verdict lines for one decision card. Empty when the card has none."""
    reviews = card.get("critic_reviews")
    if not isinstance(reviews, list):
        return []
    found: list[str] = []
    for review in reviews:
        if not isinstance(review, dict):
            continue
        reasons = review.get("reasons")
        issues = review.get("issues")
        reason = "; ".join(str(item) for item in reasons) if isinstance(reasons, list) else ""
        text = f"  critic revision {review.get('revision')}: {review.get('verdict')}"
        if reason:
            text = f"{text}: {reason}"
        found.append(text)
        if isinstance(issues, list) and issues:
            found.append("  issues: " + "; ".join(str(item) for item in issues))
    return found


def _add_call_log(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--call-log",
        choices=("off", "summary", "full"),
        help="Per-call model log. Defaults to [run_log].call_log (summary). "
        "summary writes llm_calls.jsonl. full also stores the redacted prompt and response. "
        "off writes no per-call log. Secrets are never written.",
    )


def _role_clients(policy: Policy, scripts: str | None):
    """One mock client for every role, or one live client per policy spec."""
    mode = _llm_mode()
    if scripts is not None or mode != "live":
        tasks, sources = _load_scripts(scripts) if scripts else ({}, {})
        client = MockLLM(by_task=tasks, by_source=sources)
        return client, client, client, client
    return (
        build_llm(policy.models.researcher),
        build_llm(policy.models.critic),
        build_llm(policy.models.extractor_evaluator),
        build_llm(policy.models.synthesizer),
    )


def _report(args: argparse.Namespace) -> int:
    """Print the saved report. This does not call a model or advance the run."""
    state = _read_state(args.run_dir)
    raw = state.get("accepted_draft")
    plan = state.get("plan") if isinstance(state.get("plan"), dict) else {}
    if not isinstance(raw, dict) or not plan:
        raise GovernanceError("No report has been written for this run.")
    policy = load_policy(state.get("policy")) if state.get("policy") else load_policy()
    question = str(state.get("question", ""))
    critic_accepted = bool(state.get("critic_accepted", False))
    reasons: tuple[str, ...] = ()
    if not critic_accepted:
        reasons = critic_reason_lines(state.get("critic_reviews"))
        if not reasons:
            fallback = critic_reasons_from_state(state)
            reasons = fallback if fallback else ()
    store = EvidenceStore(args.run_dir / _STORE)
    try:
        view = build_report_view(
            question=question,
            plan_version=int(plan.get("version", 0)),
            plan_hash=str(plan.get("content_hash", "")),
            draft=SynthesisDraft.model_validate(raw),
            store=store,
            policy=policy,
            run_id=run_identifier(question),
            critic_accepted=critic_accepted,
            llm_mode=_stored_llm_mode(state.get("llm_mode")),
            critic_reasons=reasons,
            skipped_queries=_skipped_queries(state.get("skipped_queries")),
            governance_notes=_governance_notes(state),
            human_edited=bool(state.get("human_edited", False)),
        )
        text = render_markdown(view)
        page = ""
        if args.html:
            meter = state.get("meter") if isinstance(state.get("meter"), dict) else {}
            cost = float(meter.get("cost_usd", 0.0)) if meter else None
            active = float(meter.get("active_seconds", 0.0)) if meter else None
            page = render_html(
                view,
                run_label=args.run_dir.name,
                cost_usd=cost,
                active_seconds=active,
            )
    finally:
        store.close()
    (args.run_dir / REPORT_FILENAME).write_text(text, encoding="utf-8")
    if args.html:
        (args.run_dir / HTML_FILENAME).write_text(page, encoding="utf-8")
        print(page, end="" if page.endswith("\n") else "\n")
        return 0
    print(text, end="" if text.endswith("\n") else "\n")
    return 0


def _load_scripts(path: str) -> tuple[dict[str, str], dict[str, str]]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("scripts file must be a JSON object")
    tasks = raw.get("tasks", {})
    sources = raw.get("sources", {})
    if not isinstance(tasks, dict) or not isinstance(sources, dict):
        raise ValueError("scripts file needs tasks and sources objects")
    return (
        {str(key): _as_text(value) for key, value in tasks.items()},
        {str(key): _as_text(value) for key, value in sources.items()},
    )


def _add_mailto(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--openalex-mailto",
        default=None,
        help=(
            "OpenAlex polite-pool email. Overrides OPENALEX_MAILTO and "
            "retrieval.openalex_mailto. Do not commit a real address."
        ),
    )


def _adapters(
    path: str | None,
    mailto: str | None = None,
    policy: Policy | None = None,
) -> tuple[list[SourceAdapter], tuple[AdapterFailure, ...]]:
    """Fixture file, or the live OpenAlex and Zotero clients when ``KRIOS_LLM=live``.

    A live adapter that fails to load is returned as a failure with its reason.
    The run still starts when at least one adapter loads. A live run with none
    raises before a model is asked to plan.
    """
    if path:
        return load_fixture_adapters(path), ()
    if _llm_mode() != "live":
        return [], ()
    rules = policy or load_policy()
    found, failures = load_live_adapters(policy=rules, mailto=mailto)
    if not found:
        detail = "; ".join(f"{item.name}: {item.reason}" for item in failures)
        raise GovernanceError(f"A live run needs --fixtures or retrieval credentials. {detail}")
    return found, failures


def _governance_notes(state: dict[str, object]) -> tuple[str, ...]:
    handoff = state.get("handoff") if isinstance(state.get("handoff"), dict) else {}
    note = handoff.get("note") if isinstance(handoff, dict) else None
    notes = list(
        report_governance_notes(
            state.get("envelope"),
            stopped=bool(state.get("stopped")),
            stop_note=str(note) if isinstance(note, str) else None,
        )
    )
    plan = state.get("plan") if isinstance(state.get("plan"), dict) else {}
    notes.extend(uncovered_question_notes(plan.get("uncovered_question_parts") if plan else ()))
    return tuple(notes)


def _skipped_queries(value: object) -> dict[str, str]:
    if not isinstance(value, dict):
        return {}
    return {str(key): str(item) for key, item in value.items()}


def _require_scripts(scripts: str | None) -> None:
    if _llm_mode() != "live" and not scripts:
        raise GovernanceError("A mock run needs --scripts. A live run needs KRIOS_LLM=live.")


def _llm_mode() -> str:
    return llm_mode()


def _stored_llm_mode(value: object) -> str:
    """Mode recorded for the run. A missing value follows the current process."""
    if value in {"mock", "live"}:
        return str(value)
    return llm_mode()


def _read_state(run_dir: Path) -> dict[str, object]:
    path = run_dir / _STATE
    if not path.is_file():
        raise GovernanceError(f"No run state in {run_dir}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise GovernanceError("Run state is not a JSON object")
    return raw


def _as_text(value: object) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value)


def _abs(path: Path | None) -> str | None:
    if path is None:
        return None
    return str(path.resolve())


def _optional(value: object) -> str | None:
    if value is None:
        return None
    return str(value)


if __name__ == "__main__":
    sys.exit(main())

"""Planner coverage and scope-edit replanning.

Scripts are synthetic. No test calls a model or the network.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from krios.cli import _governance_notes, main, render_status
from krios.governance.errors import GovernanceError
from krios.output_style import find_us_spellings
from krios.policy import load_policy
from krios.providers.mock import MockLLM
from krios.shuriken.agents.schemas import ResearchPlanDraft
from krios.shuriken.controller import Phase, replay_run
from krios.shuriken.coverage import (
    assess_coverage,
    decompose_question,
    grounded_question_parts,
    scopes_materially_differ,
)
from krios.shuriken.decisions import PUBLIC_SCOPE
from krios.shuriken.plan_search import CriticRating, PlanNode, search_plans
from krios.shuriken.report_html import render_html
from krios.shuriken.report_view import build_report_view, render_markdown
from tests.test_envelope import NARROW, _follow, _two
from tests.test_p3 import QUERY, _client, _open, _pack, _plan, _row, _score

TWO_PART = (
    "What are the main risks of relying on large language models, "
    "and how can their outputs be evaluated?"
)
EVAL_PART = "how can their outputs be evaluated"
RISK_QUERY = "risks of relying on large language models"
EVAL_QUERY = "how language model outputs are evaluated"


def _base(**extra: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "inclusion_criteria": ["Peer-reviewed studies"],
        "exclusion_criteria": ["Licensed sources"],
        "expected_evidence_types": ["journal-article"],
        "scope": PUBLIC_SCOPE,
        "rationale": "The plan stays with public scholarly sources.",
    }
    payload.update(extra)
    return payload


def _risk_plan(plan_id: str = "plan-risk") -> dict[str, object]:
    return _base(
        plan_id=plan_id,
        sub_questions=["What are the main risks of relying on large language models?"],
        key_claims=["Relying on large language models carries risks."],
        queries=[{"element_id": "q-1", "adapter": "openalex", "query": RISK_QUERY}],
        question_parts=["What are the main risks of relying on large language models"],
    )


def _full_plan(plan_id: str = "plan-both") -> dict[str, object]:
    return _base(
        plan_id=plan_id,
        sub_questions=[
            "What are the main risks of relying on large language models?",
            "How can their outputs be evaluated?",
        ],
        key_claims=[
            "Relying on large language models carries risks.",
            "Their outputs can be evaluated with published methods.",
        ],
        queries=[
            {"element_id": "q-1", "adapter": "openalex", "query": RISK_QUERY},
            {"element_id": "q-eval", "adapter": "openalex", "query": EVAL_QUERY},
        ],
        question_parts=[
            "What are the main risks of relying on large language models",
            "how can their outputs be evaluated",
        ],
    )


def _events(session) -> str:
    assert session.engine.log is not None and session.engine.log.path is not None
    return session.engine.log.path.read_text(encoding="utf-8")


def _queries(session) -> list[str]:
    draft = session.plan["draft"]
    return [str(item["query"]) for item in draft["queries"]]


def test_coverage_imports_in_a_fresh_interpreter() -> None:
    """Import coverage before the agents package. A cycle hides assess_coverage."""
    root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(root), str(root / "src"), env.get("PYTHONPATH", "")]
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-c",
            "from krios.shuriken import coverage\n"
            "from krios.shuriken.coverage import assess_coverage, decompose_question\n"
            "assert callable(assess_coverage)\n"
            "parts = decompose_question(\n"
            "    'What are the risks of large language models, and how can their outputs be evaluated?'\n"
            ")\n"
            "assert len(parts) == 2\n",
        ],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=root,
    )
    assert completed.returncode == 0, completed.stderr


def test_question_decomposition_splits_clauses_and_keeps_noun_pairs() -> None:
    risks, evaluation = decompose_question(TWO_PART)
    assert "risks" in risks
    assert evaluation == EVAL_PART
    assert decompose_question("Does a synthetic practice improve recall?") == (
        "Does a synthetic practice improve recall",
    )
    assert decompose_question("What are the benefits and risks of large language models?") == (
        "What are the benefits and risks of large language models",
    )
    first, second = decompose_question("What are the risks? How can outputs be evaluated?")
    assert first == "What are the risks"
    assert "evaluated" in second
    joined = decompose_question(
        "What are the risks of large language models and how can their outputs be evaluated?"
    )
    assert len(joined) == 2
    assert scopes_materially_differ("public scholarly sources", "public scholarly sources") is False
    assert scopes_materially_differ("public scholarly sources", "public   scholarly\nsources") is False
    assert scopes_materially_differ(PUBLIC_SCOPE, NARROW) is True

    question = TWO_PART
    kept = grounded_question_parts(
        question,
        ["how can their outputs be evaluated", "a part the question never asked"],
    )
    assert kept == ("how can their outputs be evaluated",)
    draft = ResearchPlanDraft.model_validate(_risk_plan())
    coverage = assess_coverage(question, draft)
    assert coverage.uncovered == (EVAL_PART,)
    assert coverage.ratio == pytest.approx(0.5)
    assert assess_coverage("Does a synthetic practice improve recall?", draft).uncovered == ()


def test_coverage_retry_fills_a_dropped_part(tmp_path: Path) -> None:
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_risk_plan()]},
        "plan:depth=1:parent=root:coverage-retry": {"plans": [_full_plan()]},
        "critic:plan": _score(),
    }
    session, _adapters, client = _pack(tmp_path, tasks, name="retry")
    session.start(TWO_PART)
    assert session.phase is Phase.AWAIT_APPROVAL
    assert session.plan is not None
    assert _queries(session) == [RISK_QUERY, EVAL_QUERY]
    assert session.plan["uncovered_question_parts"] == []
    prompts = "\n".join(str(call["prompt"]) for call in client.calls)
    assert "Task: plan:depth=1:parent=root:coverage-retry" in prompts
    assert f"Missing-Parts: {EVAL_PART}" in prompts
    assert "plan_coverage_retried" in _events(session)
    sub_questions = session.plan["draft"]["sub_questions"]
    assert any("evaluated" in text for text in sub_questions)
    assert any("risks" in text for text in sub_questions)
    card = _open(session, "plan_approval")
    assert card.uncovered_question_parts == ()
    assert "uncovered_question_parts" not in card.uncertainty


def test_persistent_drop_flags_the_card_status_and_report(tmp_path: Path) -> None:
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_risk_plan()]},
        "plan:depth=1:parent=root:coverage-retry": {"plans": [_risk_plan("plan-risk-2")]},
        "critic:plan": _score(),
    }
    session, _adapters, _client = _pack(tmp_path, tasks, name="drop")
    session.start(TWO_PART)
    assert session.phase is Phase.AWAIT_APPROVAL
    assert session.plan is not None
    assert session.plan["uncovered_question_parts"] == [EVAL_PART]
    card = _open(session, "plan_approval")
    assert card.uncovered_question_parts == (EVAL_PART,)
    assert "uncovered_question_parts" in card.uncertainty
    assert EVAL_PART in card.uncertainty
    assert find_us_spellings(card.uncertainty) == []
    assert card.options == ("approve", "edit", "reject")

    status = render_status(session.run_dir)
    assert f"uncovered_question_parts: {EVAL_PART}" in status
    assert "  uncovered_question_parts: " + EVAL_PART in status

    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    notes = _governance_notes(state)
    assert any(EVAL_PART in note and "uncovered_question_parts" in note for note in notes)
    assert find_us_spellings(" ".join(notes)) == []
    draft = {
        "draft_id": "draft-0",
        "sentences": [
            {
                "text": "The synthetic note records the gap.",
                "claim_id": "claim-plan-risk-2-0",
                "grade": "Low",
                "contested": False,
                "carries_finding": False,
                "hedged": True,
                "citations": [{"evidence_id": "id-missing", "locator": "p. 1"}],
            }
        ],
        "contested": [],
        "limitations": ["The sources are synthetic."],
    }
    from krios.shuriken.agents.schemas import SynthesisDraft

    view = build_report_view(
        question=TWO_PART,
        plan_version=int(session.plan["version"]),
        plan_hash=str(session.plan["content_hash"]),
        draft=SynthesisDraft.model_validate(draft),
        store=session.engine.store,
        policy=load_policy(),
        run_id="synthetic-coverage",
        critic_accepted=False,
        llm_mode="mock",
        governance_notes=notes,
    )
    text = render_markdown(view)
    page = render_html(view)
    assert f"uncovered_question_parts: {EVAL_PART}" in text
    assert f"uncovered_question_parts: {EVAL_PART}" in page


def test_scope_edit_replans_with_new_queries_and_replays(tmp_path: Path) -> None:
    new_query = "evaluation of language model outputs"
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
        "plan:replan": {
            "plans": [
                _plan(
                    "plan-eval",
                    query=new_query,
                    sub_questions=["How can their outputs be evaluated?"],
                    key_claims=["Their outputs can be evaluated."],
                )
            ]
        },
    }
    session, adapters, _started = _pack(
        tmp_path,
        tasks,
        rows=[_row("s1", QUERY, "The synthetic result held.")],
        name="replan",
    )
    session.start("Does a synthetic practice improve recall?")
    assert _queries(session) == [QUERY]
    old_hash = session.plan["content_hash"]
    card = _open(session, "plan_approval")
    code = main(
        [
            "decide",
            "--run-dir",
            str(session.run_dir),
            "--card",
            card.id,
            "--choice",
            "edit",
            "--scope",
            NARROW,
            "--reason",
            "The scope now asks how outputs are evaluated",
        ]
    )
    assert code == 0
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    plan = state["plan"]
    assert plan["approved"] is False
    assert plan["version"] == 2
    assert plan["scope"] == NARROW
    assert plan["content_hash"] != old_hash
    assert [item["query"] for item in plan["draft"]["queries"]] == [new_query]
    assert plan["draft"]["sub_questions"] == ["How can their outputs be evaluated?"]
    assert plan["claim_ids"] == ["claim-plan-eval-0"]
    assert plan["change_reason"] == "The scope now asks how outputs are evaluated"
    events = (session.run_dir / "events.jsonl").read_text(encoding="utf-8")
    assert "plan_replanned" in events
    replanned = [json.loads(line) for line in events.splitlines() if '"plan_replanned"' in line]
    assert replanned[-1]["old_hash"] == old_hash
    assert replanned[-1]["new_hash"] == plan["content_hash"]
    assert replanned[-1]["reason"] == "The scope now asks how outputs are evaluated"
    open_cards = [item for item in state["cards"] if item["status"] == "open"]
    assert open_cards[-1]["trigger"] == "plan_approval"
    assert adapters[0].calls == []

    scripts = json.loads(Path(session.scripts_path).read_text(encoding="utf-8"))
    client = _client(scripts["tasks"], scripts["sources"])
    assert replay_run(
        session.run_dir,
        tmp_path / "replay",
        researcher_client=client,
        critic_client=client,
        extractor_client=client,
        adapters=adapters,
    )


def test_text_only_edit_keeps_the_queries(tmp_path: Path) -> None:
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
    }
    session, adapters, _client = _pack(tmp_path, tasks, name="text")
    session.start("Does a synthetic practice improve recall?")
    card = _open(session, "plan_approval")
    code = main(
        [
            "decide",
            "--run-dir",
            str(session.run_dir),
            "--card",
            card.id,
            "--choice",
            "edit",
            "--edit-mode",
            "text",
            "--scope",
            NARROW,
            "--reason",
            "Keep the queries and narrow the years",
        ]
    )
    assert code == 0
    state = json.loads((session.run_dir / "state.json").read_text(encoding="utf-8"))
    plan = state["plan"]
    assert plan["version"] == 2
    assert plan["approved"] is False
    assert plan["scope"] == NARROW
    assert [item["query"] for item in plan["draft"]["queries"]] == [QUERY]
    assert plan["draft"]["sub_questions"] == ["What does the synthetic literature report?"]
    events = (session.run_dir / "events.jsonl").read_text(encoding="utf-8")
    assert "plan_revised" in events
    assert "plan_replanned" not in events
    assert state["phase"] == "await_approval"
    assert adapters[0].calls == []


def test_whitespace_edit_does_not_replan(tmp_path: Path) -> None:
    tasks = {
        "plan:depth=1:parent=root": {"plans": [_plan()]},
        "critic:plan": _score(),
    }
    session, _adapters, client = _pack(tmp_path, tasks, name="spaces")
    session.start("Does a synthetic practice improve recall?")
    before = len(client.calls)
    card = _open(session, "plan_approval")
    with pytest.raises(GovernanceError, match="different scope"):
        session.decide(card.id, "edit", "Only spaces", scope=PUBLIC_SCOPE + "   ")
    assert session.plan["version"] == 1
    assert session.plan["scope"] == PUBLIC_SCOPE
    assert len(client.calls) == before


def test_plan_search_penalizes_a_dropped_part() -> None:
    class Both:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if parent is not None or depth > 1:
                return []
            return [
                PlanNode(id="full", queries=("q",), code_score=1.0, coverage_ratio=1.0),
                PlanNode(
                    id="half",
                    queries=("q",),
                    code_score=1.0,
                    coverage_ratio=0.5,
                    uncovered_parts=(EVAL_PART,),
                ),
            ][:count]

    class Critic:
        def score_plan(self, node: PlanNode) -> CriticRating:
            return CriticRating(1.0, ("excerpt-1",))

    result = search_plans(Both(), Critic(), load_policy())
    scores = {item.node.id: item.score for item in result.scored}
    assert scores["half"] < scores["full"]
    assert scores["half"] == pytest.approx(0.8 * 0.75 + 0.2)
    assert result.frozen is not None
    assert result.frozen.plan_id == "full"

    class OnlyHalf:
        def propose(self, parent: PlanNode | None, count: int, depth: int) -> list[PlanNode]:
            if depth > 1:
                return []
            return [
                PlanNode(
                    id="half",
                    queries=("q",),
                    code_score=1.0,
                    coverage_ratio=0.5,
                    uncovered_parts=(EVAL_PART,),
                )
            ]

    held = search_plans(OnlyHalf(), Critic(), load_policy())
    assert held.frozen is not None
    assert held.frozen.plan_id == "half"
    assert held.frozen.uncovered_question_parts == (EVAL_PART,)
    assert held.frozen.score == pytest.approx(0.8)


def test_human_edit_is_not_auto_approved_under_the_envelope(tmp_path: Path) -> None:
    new_query = "synthetic evaluation of recall outputs"
    session, _adapters = _two(
        tmp_path,
        {
            "follow-up:round=1": _follow("licensed full text from the university library"),
            "plan:replan": {
                "plans": [
                    _plan(
                        "plan-eval",
                        query=new_query,
                        key_claims=["Their outputs can be evaluated."],
                    )
                ]
            },
        },
        name="envelope-edit",
    )
    session.start("Does a synthetic practice improve recall?")
    session.approve("Scope is right", allow_follow_ups=2, follow_up_budget=1)
    assert session.phase is Phase.AWAIT_APPROVAL
    assert session.plan["version"] == 2
    session.decide(
        _open(session, "plan_approval").id,
        "edit",
        "Cover evaluation as well",
        scope=NARROW,
    )
    assert session.plan["version"] == 3
    assert session.plan["approved"] is False
    assert session.phase is Phase.AWAIT_APPROVAL
    assert _queries(session) == [new_query]
    assert "approved under envelope" not in _events(session)
    assert "plan_replanned" in _events(session)


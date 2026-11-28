"""Shuriken controller.

State machine, in code:

Plan -> Approve -> Retrieve -> Extract/Evaluate -> Gate
    -> Follow-up | Contradiction brief | Hold for review
    -> ready_for_synthesis -> Synthesizer -> Critic draft review
    -> at most two revisions, then a decision card
    -> Markdown report

The controller rejects a draft that cites uncommitted, excluded, or unknown
records, or that upgrades a grade. A budget or cap exhaustion escalates. It
does not stop with a finding. No adapter is called until a person has approved
the frozen plan. A plan that drops part of the question is flagged on the
approval card. A human scope edit replans unless the edit is text-only. A planned adapter that did not load blocks that approval
when policy says so. A skipped query is not marked completed. A follow-up
that only restates the approved scope does not replace it. A follow-up
revision that does change the plan waits for a fresh approval unless the
person granted a follow-up envelope. Code auto-approves that revision only
inside the envelope, and logs it as approved under the envelope hash with
the original approver. Runs are deterministic when the clock, the id
sequence, the model scripts, the adapters, and the adapter-load failures
are the same.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path

from krios.evidence_store import Claim, Decision, EvidenceStore, SearchLog, Source, Stance
from krios.governance.engine import BRIEF_DISCLAIMER, ContradictionBrief, GovernanceEngine
from krios.governance.errors import GovernanceError
from krios.governance.grades import GradeResult
from krios.governance.reasons import ReasonCode
from krios.governance.replay import DeterministicClock, SequenceIds, project_run, read_events
from krios.governance.tiers import exceeds_ceiling, tier_rank
from krios.guardrails.content import scan_untrusted
from krios.guardrails.lanes import DecisionOutcome, Lane
from krios.http import HttpError, HttpTimeout
from krios.llm import LLMClient, LLMResponse, OutputSchema
from krios.policy import CALL_LOG_MODES, ModelSpec, Policy, load_policy
from krios.providers.errors import is_provider_failure
from krios.providers.factory import llm_mode
from krios.run_log import CallLog, RunLog, redact_text
from krios.shuriken.agents.critic import Critic, DraftReviewVerdict
from krios.shuriken.agents.extractor import BUDGET_HALT, ExtractionResult, ExtractorEvaluator
from krios.shuriken.agents.researcher import Researcher, code_score_for
from krios.shuriken.agents.schemas import (
    AdapterQuery,
    FollowUpProposal,
    ResearchPlanDraft,
    SynthesisDraft,
    element_ids,
)
from krios.shuriken.agents.synthesizer import (
    ClaimView,
    ContestView,
    EvidenceView,
    SynthesisPacket,
    Synthesizer,
)
from krios.shuriken.bounds import judge_budget
from krios.shuriken.coverage import (
    DirectAnswer,
    assess_direct_answer,
    direct_answer_card_sentence,
    assess_coverage,
    scopes_materially_differ,
    uncovered_card_sentence,
    uncovered_question_notes,
)
from krios.shuriken.budget import CALL_CEILING, ENVELOPE_BUDGET, STEP_CAP, BudgetExceeded, RunMeter, priced_usage
from krios.shuriken.decisions import (
    BUDGET_NOTE,
    DRAFT_HOLD_NOTE,
    DRAFT_HOLD_OPTIONS,
    HANDOFF_NOTE,
    PUBLIC_SCOPE,
    REPORT_NOTE,
    CardMode,
    DecisionCard,
    RunView,
    Trigger,
    plan_content_hash,
    text_out_of_scope,
)
from krios.shuriken.envelope import (
    DETAIL_SPEND_HOLD,
    envelope_content_hash,
    envelope_phrase,
    envelope_spend,
    envelope_status_lines,
    report_governance_notes,
    resolve_grant,
    revision_within_envelope,
    scope_within_envelope,
)
from krios.shuriken.report import (
    REPORT_FILENAME,
    assess_draft,
    claim_decision,
    claim_needs_contest,
    critic_reason_lines,
    render_report,
    run_identifier,
)
from krios.shuriken.plan_search import (
    FrozenPlan,
    PlanNode,
    assert_subqueries_allowed,
    revise_plan,
    score_node,
    search_plans,
)
from krios.shuriken.retrieval.relevance import bears_on_claim, on_topic, queries_near_duplicate
from krios.shuriken.retrieval.resolve import ResolvedWork, fetch_abstract_from_adapters, lookup_from_adapters
from krios.shuriken.retrieval.types import AdapterFailure, RetrievedWork, SourceAdapter

ORIGIN = datetime(2026, 1, 1, tzinfo=timezone.utc)

_STATE = "state.json"
_EVENTS = "events.jsonl"
_STORE = "evidence.sqlite"
_STOP_REQUEST = "stop-request.json"
_STOP_NOTE = "The researcher stopped the run. No finding was written."


class Phase(str, Enum):
    """Where a run is paused. Intermediate work is not a phase."""

    NEW = "new"
    AWAIT_APPROVAL = "await_approval"
    HOLD = "hold"
    READY_FOR_SYNTHESIS = "ready_for_synthesis"
    REPORTED = "reported"
    ESCALATED = "escalated"


class _MeteredLLM(LLMClient):
    """Count model calls, meter their cost, and write the per-call log.

    The call count is the run's token meter for tests and caps. Before each
    call the run meter checks the cost and wall-clock ceilings and raises
    :class:`BudgetExceeded` when one is reached, so no call starts past it.
    After the call, success or failure, the per-call log records one line
    when its mode is summary or full. The log scrubs secrets. It does not
    store the API key.
    """

    def __init__(
        self,
        inner: LLMClient,
        ticks: list[int],
        spec: ModelSpec | None = None,
        meter: RunMeter | None = None,
        role: str = "",
        call_log: CallLog | None = None,
    ) -> None:
        self.inner = inner
        self.ticks = ticks
        self.spec = spec
        self.meter = meter
        self.role = role
        self.call_log = call_log

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        if self.meter is not None:
            self.meter.check()
        self.ticks[0] += 1
        started = time.perf_counter()
        try:
            response = self.inner.complete(
                prompt, system=system, temperature=temperature, output_schema=output_schema
            )
        except Exception as exc:
            self._log_call(
                prompt=prompt,
                system=system,
                response="",
                outcome="timeout" if isinstance(exc, HttpTimeout) else "error",
                error=str(exc),
                duration=time.perf_counter() - started,
                response_obj=None,
            )
            if isinstance(exc, HttpError):
                # Name the agent and model so a timeout or provider error is
                # diagnosable from the CLI message alone. No retry: a second
                # attempt after a long timeout doubles the wait and the spend.
                # Scrub the message so a key that reached the error text is
                # not printed.
                model = self.spec.model if self.spec is not None else "unknown model"
                message = redact_text(f"{self.role or 'model'} ({model}): {exc}")
                raise type(exc)(message, status=exc.status, detail=redact_text(exc.detail)) from None
            raise
        self._log_call(
            prompt=prompt,
            system=system,
            response=response.text,
            outcome="ok",
            error=None,
            duration=time.perf_counter() - started,
            response_obj=response,
        )
        return response

    def _log_call(
        self,
        *,
        prompt: str,
        system: str | None,
        response: str,
        outcome: str,
        error: str | None,
        duration: float,
        response_obj: LLMResponse | None,
    ) -> None:
        tokens_in = 0
        tokens_out = 0
        cost = 0.0
        if response_obj is not None and self.meter is not None and self.spec is not None:
            tokens_in, tokens_out, cost, _estimated = priced_usage(
                self.spec, response_obj, prompt=prompt, system=system
            )
            self.meter.record(self.spec, response_obj, prompt=prompt, system=system)
        elif response_obj is not None:
            tokens_in = response_obj.input_tokens or 0
            tokens_out = response_obj.output_tokens or 0
        if self.call_log is None:
            return
        model = response_obj.model if response_obj is not None else (
            self.spec.model if self.spec is not None else "unknown"
        )
        self.call_log.record(
            agent=self.role or "model",
            model=model,
            prompt=prompt,
            system=system,
            response=response,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=cost,
            duration_seconds=duration,
            outcome=outcome,
            error=None if error is None else redact_text(error)[:200],
        )


class _SessionClock:
    """Replay clock. A resumed process peeks once so engine setup does not move it."""

    def __init__(self, instant: datetime, *, skip_first: bool) -> None:
        self._clock = DeterministicClock(instant)
        self._skip_first = skip_first

    def now(self) -> str:
        """Return the next stamp. The first call on resume does not advance."""
        if self._skip_first:
            self._skip_first = False
            return self._clock.peek()
        return self._clock.now()

    def pending(self) -> str:
        """The next stamp a real call would issue."""
        return self._clock.peek()

    def jump_past(self, stamp: str) -> None:
        """Move the next stamp to just after ``stamp`` when the log is ahead."""
        self._clock.jump_past(_parse_instant(stamp))


@dataclass
class ShurikenController:
    """One run directory. Construct it with :func:`open_session`."""

    run_dir: Path
    engine: GovernanceEngine
    researcher: Researcher
    critic: Critic
    extractor: ExtractorEvaluator
    synthesizer: Synthesizer
    adapters: list[SourceAdapter]
    policy: Policy
    clock: _SessionClock
    id_source: SequenceIds
    max_steps: int
    step_grant: int
    phase: Phase = Phase.NEW
    question: str = ""
    steps: int = 0
    plan: dict[str, object] | None = None
    cards: list[DecisionCard] = field(default_factory=list)
    actions: list[dict[str, object]] = field(default_factory=list)
    handoff: dict[str, object] | None = None
    carries_finding: bool = False
    completed_queries: set[str] = field(default_factory=set)
    skipped_queries: dict[str, str] = field(default_factory=dict)
    adapter_failures: tuple[AdapterFailure, ...] = ()
    extracted: set[str] = field(default_factory=set)
    texts: dict[str, str] = field(default_factory=dict)
    follow_up_rounds: dict[str, int] = field(default_factory=dict)
    revisions: int = 0
    accepted_draft: dict[str, object] | None = None
    draft_candidate: dict[str, object] | None = None
    critic_accepted: bool = False
    human_edited: bool = False
    # Every Critic draft review this run has recorded. Persisted. The report
    # reads this list. Independent of the per-call log mode.
    critic_reviews: list[dict[str, object]] = field(default_factory=list)
    report_name: str | None = None
    llm_mode: str = "mock"
    token_box: list[int] = field(default_factory=lambda: [0])
    fixtures_path: str | None = None
    scripts_path: str | None = None
    policy_path: str | None = None
    meter: RunMeter = field(default_factory=RunMeter)
    halt_code: str | None = None
    resume_phase: str | None = None
    extracted_pairs: set[str] = field(default_factory=set)
    model_pairs: set[str] = field(default_factory=set)
    # Claim/source pairs whose extractor call failed in the provider or the
    # transport. They are not treated as rejected output, and a later resume
    # or reextract may call the model again, inside the budget meter.
    retryable_pairs: set[str] = field(default_factory=set)
    notice: str = ""
    # Tests inject these. Live runs use the OpenAlex adapter and Crossref.
    abstract_fetcher: Callable[[Source], str] | None = None
    work_resolver: Callable[[Source], ResolvedWork | None] | None = None
    # Reason codes from the last rejected draft. Not persisted: a rerun starts
    # a fresh loop at revision 0.
    _last_draft_reasons: tuple[str, ...] = ()
    # Critic reviews from the synthesis cycle in progress. The decision card
    # shows this cycle. The full history is critic_reviews.
    _cycle_reviews: list[dict[str, object]] = field(default_factory=list)
    call_log_mode: str = "summary"
    call_logger: CallLog | None = None
    # Granted at plan approval. None keeps the previous rule: every revision waits.
    envelope: dict[str, object] | None = None
    stopped: bool = False

    @property
    def tokens(self) -> int:
        """Model calls recorded for this run."""
        return self.token_box[0]

    def start(self, question: str) -> RunView:
        """Plan, then wait. Retrieval does not run here."""
        if self.phase is not Phase.NEW:
            raise GovernanceError("This run has already started")
        self.question = question.strip()
        if not self.question:
            raise GovernanceError("A run needs a question")
        self.llm_mode = llm_mode()
        self.engine.emit("goal", actor="human", question=self.question, lane=Lane.PASS_AND_LOG.value)
        self.engine.emit(
            "models",
            researcher=self.policy.models.researcher.model,
            extractor=self.policy.models.extractor_evaluator.model,
            critic=self.policy.models.critic.model,
            synthesizer=self.policy.models.synthesizer.model,
            critic_family=self.policy.models.critic.family,
            generator_family=self.policy.critic.generator_model_family,
            llm_mode=self.llm_mode,
            # Roles whose model rejects a temperature run at the provider's
            # default. Logged once so the determinism claim stays honest.
            no_temperature_roles=self._no_temperature_roles(),
            structured_output={
                "researcher": self.policy.models.researcher.structured_output,
                "extractor_evaluator": self.policy.models.extractor_evaluator.structured_output,
                "critic": self.policy.models.critic.structured_output,
                "synthesizer": self.policy.models.synthesizer.structured_output,
            },
            effort={
                "researcher": self.policy.models.researcher.effort,
                "extractor_evaluator": self.policy.models.extractor_evaluator.effort,
                "critic": self.policy.models.critic.effort,
                "synthesizer": self.policy.models.synthesizer.effort,
            },
            call_log=self.call_log_mode,
            lane=Lane.PASS_AND_LOG.value,
        )
        self._emit_adapter_failures()
        if text_out_of_scope(self.question):
            self.phase = Phase.HOLD
            self._open_card(
                Trigger.AMBIGUOUS_OR_OUT_OF_SCOPE,
                mode=CardMode.WAIT,
                blocking=True,
                uncertainty="The question asks for personal, licensed, or confidential material.",
                options=("clarify", "narrow", "cancel"),
            )
            self._save()
            return self.view()
        if scan_untrusted(self.question).suspect:
            self.engine.emit("injection_ignored", where="question", lane=Lane.FLAG.value)
        try:
            self._guarded(self._plan)
        finally:
            self._save()
        return self.view()

    def _no_temperature_roles(self) -> list[str]:
        models = self.policy.models
        roles = {
            "researcher": models.researcher,
            "extractor_evaluator": models.extractor_evaluator,
            "critic": models.critic,
            "synthesizer": models.synthesizer,
        }
        return [name for name, spec in roles.items() if not spec.supports_temperature]

    def _plan(self) -> None:
        if not self._spend("plan"):
            return
        self._search_and_freeze()

    def approve(
        self,
        reason: str,
        *,
        made_by: str = "human",
        allow_follow_ups: int | None = None,
        follow_up_budget: float | None = None,
    ) -> RunView:
        """Record approval, then retrieve. An agent cannot approve.

        ``allow_follow_ups`` and ``follow_up_budget`` grant a follow-up
        envelope for this approval. Omit both to use the policy, which ships
        with the envelope off. Pass ``allow_follow_ups=0`` to opt out of a
        policy grant. The recorded action stores the resolved numbers so a
        replay does not depend on a later policy edit.
        """
        self._require_human(made_by)
        self._require_reason(reason)
        self._require_open()
        if self.phase is not Phase.AWAIT_APPROVAL or self.plan is None:
            raise GovernanceError("There is no frozen plan waiting for approval")
        if self.plan["approved"]:
            raise GovernanceError("The frozen plan is already approved")
        rounds, budget = resolve_grant(
            self.policy,
            allow_follow_ups=allow_follow_ups,
            follow_up_budget=follow_up_budget,
        )
        self._require_configured_sources()
        self.actions.append(
            {
                "op": "approve",
                "reason": reason,
                "allow_follow_ups": rounds,
                "follow_up_budget": budget,
            }
        )
        self._record_human(reason, choice="approve", claim_id=None)
        try:
            self._guarded(lambda: self._complete_approval(reason, rounds, budget))
        finally:
            self._save()
        return self.view()

    def stop(self, reason: str, *, made_by: str = "human") -> RunView:
        """End the run at the researcher's request. No finding is written.

        Also writes ``stop-request.json`` so a command that is already inside
        a follow-up sees the request before the next auto-approval.
        """
        self._require_human(made_by)
        self._require_reason(reason)
        if self.phase is Phase.REPORTED:
            raise GovernanceError("The report is already written. It cannot be stopped.")
        if self.stopped:
            raise GovernanceError("The run is already stopped")
        self._write_stop_request(reason)
        self.actions.append({"op": "stop", "reason": reason})
        self._finish_stop(reason)
        self._save()
        return self.view()

    def resume(self) -> RunView:
        """Reconcile ``state.json`` with the log and the store, then continue.

        Resolved cards and the id counter are taken from the event log and the
        store, so a crash cannot reuse an id or reopen a decision that was
        already written. Routing then continues and stops at a blocking card,
        the same way ``decide`` does. Provider failures are eligible for
        another extractor call, inside the budget meter.
        """
        self.notice = ""
        if self.phase is Phase.REPORTED:
            self.notice = "The report is already written."
            return self.view()
        self._require_open()
        self._reconcile()
        if self._blocking_open():
            self.notice = "Open blocking cards remain. Resolve them with krios decide."
            self._save()
            return self.view()
        try:
            self._guarded(self._continue)
        finally:
            self._save()
        if self._blocking_open():
            self.notice = "Resumed, then stopped at an open blocking card."
        elif not self.notice:
            self.notice = "Resumed from the event log and the store."
        return self.view()

    def reextract(self) -> RunView:
        """Retry extractor calls that failed in the provider or the transport.

        Rejected model output is not retried. The call still goes through the
        budget meter, so a spent run stops at a budget card instead of calling
        the model.
        """
        self.notice = ""
        self._require_open()
        if self.phase is Phase.REPORTED:
            self.notice = "The report is already written."
            return self.view()
        self._reconcile()
        if not self.retryable_pairs:
            self.notice = "No provider failures to retry."
            self._save()
            return self.view()
        try:
            self._guarded(lambda: self._extract())
        finally:
            self._save()
        if self._blocking_open(Trigger.BUDGET_OR_CAP):
            self.notice = "Reextract stopped at the budget meter."
        elif self.retryable_pairs:
            self.notice = "Some extractor calls still failed at the provider."
        else:
            self.notice = "Retried extractor calls that failed at the provider."
        return self.view()

    def decide(
        self,
        card_id: str,
        choice: str,
        reason: str,
        *,
        made_by: str = "human",
        scope: str | None = None,
        tier: str | None = None,
        allow_follow_ups: int | None = None,
        follow_up_budget: float | None = None,
        edit_mode: str | None = None,
        draft: object | None = None,
    ) -> RunView:
        """Resolve one card. The reason is required and is logged as a human decision.

        ``draft`` is the replacement draft for ``human_edit`` on a
        ``draft_review_failed`` card: a JSON object, or JSON text, in the
        Synthesizer's draft schema. It must pass the same code checks as a
        model draft before the card is resolved. A draft that fails leaves the
        card open and raises with the reasons.

        Envelope flags are accepted only when the choice approves a plan.
        They mean the same thing as on ``approve``. ``edit_mode`` is ``text``
        or ``replan`` and applies only to a plan-approval edit. Omit it to
        replan when the scope changes.
        """
        self._require_human(made_by)
        self._require_reason(reason)
        self._require_open()
        self.notice = ""
        card = self._card_by_id(card_id)
        if card is None:
            raise GovernanceError(f"No decision card {card_id}")
        if card.status != "open":
            self.notice = f"Card {card_id} is already resolved. Nothing was changed."
            return self.view()
        if (allow_follow_ups is not None or follow_up_budget is not None) and not (
            card.trigger == Trigger.PLAN_APPROVAL.value and choice == "approve"
        ):
            raise GovernanceError("Follow-up envelope flags apply only when approving a plan")
        if choice not in card.options:
            joined = ", ".join(card.options)
            raise GovernanceError(f"choice must be one of: {joined}")
        self._require_choice_args(card, choice, scope=scope, tier=tier)
        human_draft = self._human_draft(card, choice, draft)
        resolved_edit = self._resolve_edit_mode(card, choice, edit_mode)
        action: dict[str, object] = {
            "op": "decide",
            "card": card_id,
            "choice": choice,
            "reason": reason,
            "scope": scope,
            "tier": tier,
        }
        if resolved_edit is not None:
            action["edit_mode"] = resolved_edit
        if human_draft is not None:
            action["draft"] = human_draft.model_dump()
        self.actions.append(action)
        card.status = "resolved"
        card.choice = choice
        card.reason = reason
        try:
            self._guarded(
                lambda: self._apply_decision(
                    card,
                    choice,
                    reason,
                    scope=scope,
                    tier=tier,
                    allow_follow_ups=allow_follow_ups,
                    follow_up_budget=follow_up_budget,
                    edit_mode=resolved_edit,
                    human_draft=human_draft,
                )
            )
        finally:
            self._save()
        return self.view()

    def _human_draft(self, card: DecisionCard, choice: str, draft: object | None) -> SynthesisDraft | None:
        """Parse and check a hand-edited draft before any state changes.

        Only ``human_edit`` on a ``draft_review_failed`` card takes a draft.
        The draft goes through ``assess_draft``, the same citation, grade,
        spelling, privacy, and source-accounting checks a model draft gets.
        """
        is_edit = card.trigger == Trigger.DRAFT_REVIEW_FAILED.value and choice == "human_edit"
        if not is_edit:
            if draft is not None:
                raise GovernanceError("A replacement draft applies only to human_edit on a draft_review_failed card")
            return None
        if draft is None:
            raise GovernanceError("human_edit needs a replacement draft (--draft-file or --draft-text)")
        payload = draft
        if isinstance(draft, str):
            try:
                payload = json.loads(draft)
            except json.JSONDecodeError as exc:
                raise GovernanceError("The replacement draft is not valid JSON") from exc
        if not isinstance(payload, dict):
            raise GovernanceError("The replacement draft must be a JSON object")
        payload = dict(payload)
        payload["draft_id"] = f"human-edit-{card.id}"
        try:
            parsed = SynthesisDraft.model_validate(payload)
        except Exception as exc:  # pydantic ValidationError
            raise GovernanceError(f"The replacement draft does not match the draft schema: {exc}") from exc
        if self.plan is None:
            raise GovernanceError("human_edit needs a plan")
        claim_ids = [str(item) for item in self.plan["claim_ids"]]
        assessment = assess_draft(self.engine, parsed, claim_ids)
        if not assessment.accepted:
            reasons = ", ".join(dict.fromkeys(assessment.reasons))
            self.engine.emit(
                "human_draft_rejected",
                actor="code",
                card_id=card.id,
                reasons=list(assessment.reasons),
                lane=Lane.HOLD_FOR_REVIEW.value,
                checkpoint="output",
            )
            raise GovernanceError(f"The replacement draft failed code checks: {reasons}. The card is still open.")
        return parsed

    def _guarded(self, body: Callable[[], None]) -> None:
        """Run controller work under the wall clock. A budget halt pauses, not crashes."""
        self.meter.budget = self.policy.budget
        self.meter.begin()
        try:
            body()
        except BudgetExceeded as exc:
            self._halt(exc)
        finally:
            self.meter.end()
            # An LLM error used to escape before this write, so state.json
            # lagged the event log and the store. Save on the way out, including
            # when the body raises.
            self._save()

    def view(self) -> RunView:
        """Projection for the CLI."""
        plan = self.plan or {}
        grades: list[dict[str, object]] = []
        for claim_id in plan.get("claim_ids", []):
            claim = self.engine.store.get_claim(str(claim_id))
            if claim is None:
                continue
            grades.append(
                {
                    "id": claim.id,
                    "grade": claim.grade,
                    "contested": claim.contested,
                    "flagged": claim.flagged,
                    "carries_finding": claim.carries_finding,
                }
            )
        note = ""
        if self.handoff is not None:
            note = str(self.handoff.get("note", ""))
        return RunView(
            phase=self.phase.value,
            question=self.question,
            plan_version=plan.get("version") if plan else None,  # type: ignore[arg-type]
            plan_approved=bool(plan.get("approved", False)),
            plan_hash=str(plan["content_hash"]) if plan.get("content_hash") else None,
            plan_scope=str(plan["scope"]) if plan.get("scope") else None,
            steps=self.steps,
            carries_finding=self.carries_finding,
            cards=[card.to_dict() for card in self.cards],
            grades=grades,
            handoff_note=note,
            report=self.report_name or "",
            envelope_lines=tuple(envelope_status_lines(self.envelope, cost_usd=self.meter.cost_usd)),
            stopped=self.stopped,
            notice=self.notice,
        )

    def projection(self) -> dict[str, object]:
        """Governance projection of this run, for replay."""
        events = read_events(self.run_dir / _EVENTS)
        return project_run(self.engine.store, events)

    def _search_and_freeze(self) -> None:
        self._save()
        self.researcher.question = self.question
        result = search_plans(self.researcher, self.critic, self.policy, run_log=self.engine.log)
        frozen = result.frozen
        if frozen is None:
            self.phase = Phase.ESCALATED
            self.carries_finding = False
            self.handoff = {"ready": False, "note": "No candidate plan reached the acceptance threshold."}
            self._open_card(
                Trigger.BUDGET_OR_CAP,
                mode=CardMode.STOP,
                blocking=True,
                uncertainty="No candidate plan reached the acceptance threshold. No finding was written.",
                options=("end",),
            )
            return
        draft = self.researcher.draft_for(frozen.plan_id)
        if draft is None:
            raise GovernanceError("The frozen plan has no validated draft")
        dumped = draft.model_dump()
        plan: dict[str, object] = {
            "version": frozen.version,
            "approved": False,
            "score": frozen.score,
            "depth": frozen.depth,
            "change_reason": "",
            "draft": dumped,
            "claim_ids": self._upsert_claims(dumped),
            "scope": draft.scope,
            "uncovered_question_parts": list(frozen.uncovered_question_parts),
        }
        plan["content_hash"] = plan_content_hash(plan)
        self.plan = plan
        self.phase = Phase.AWAIT_APPROVAL
        self.engine.emit(
            "plan_frozen",
            plan_id=draft.plan_id,
            version=plan["version"],
            content_hash=plan["content_hash"],
            score=frozen.score,
            approved=False,
            scope=draft.scope,
            lane=Lane.HOLD_FOR_REVIEW.value,
            **self._missing_adapter_fields(),
        )
        self._open_plan_card(
            "The frozen plan is waiting for approval. No search runs until you approve it."
        )

    def _complete_approval(self, reason: str, rounds: int, budget: float) -> None:
        """Mark the frozen plan approved and, when asked, grant an envelope."""
        self._require_configured_sources()
        if self.plan is None:
            raise GovernanceError("There is no frozen plan waiting for approval")
        self.plan["approved"] = True
        self._resolve_trigger(Trigger.PLAN_APPROVAL, "approve", reason)
        self._emit_plan_approved(reason)
        if rounds > 0:
            self._grant_envelope(rounds, budget, reason)
        self._advance()

    def _grant_envelope(self, rounds: int, budget: float, reason: str) -> None:
        """Record the grant. The hash does not include later counters."""
        if self.plan is None:
            raise GovernanceError("There is no frozen plan to bind an envelope to")
        adapters = sorted({item.adapter for item in self._plan_queries()})
        plan_hash = str(self.plan["content_hash"])
        scope = str(self.plan["scope"])
        content_hash = envelope_content_hash(
            rounds=rounds,
            budget_usd=budget,
            scope=scope,
            question=self.question,
            adapters=adapters,
            approver="human",
            reason=reason,
            plan_hash=plan_hash,
        )
        self.envelope = {
            "rounds": rounds,
            "budget_usd": budget,
            "scope": scope,
            "question": self.question,
            "adapters": adapters,
            "approver": "human",
            "reason": reason,
            "plan_hash": plan_hash,
            "content_hash": content_hash,
            "rounds_used": 0,
            "follow_up_rounds_run": 0,
            "follow_up_cost_usd": None,
            "auto_approvals": [],
        }
        self.engine.emit(
            "envelope_granted",
            actor="human",
            approver="human",
            envelope_hash=content_hash,
            rounds=rounds,
            budget_usd=budget,
            scope=scope,
            adapters=adapters,
            plan_hash=plan_hash,
            lane=Lane.PASS_AND_LOG.value,
        )

    def _advance(self) -> None:
        """Run until the next human gate. Assumes the plan is already approved."""
        if self._halt_if_stopped():
            return
        if self.phase in {Phase.ESCALATED, Phase.READY_FOR_SYNTHESIS, Phase.REPORTED}:
            return
        if self.plan is None or not self.plan["approved"]:
            self.phase = Phase.AWAIT_APPROVAL
            return
        assert_subqueries_allowed(self._frozen())
        if not self._retrieve(self._plan_queries()):
            return
        if not self._extract():
            return
        if not self._challenge():
            return
        if not self._resolve_conflicts():
            return
        self._route()

    def _route(self) -> None:
        if self._halt_if_stopped():
            return
        if self._blocking_open(Trigger.GENUINE_CONTRADICTION) or self._blocking_open(Trigger.DISPUTED_TIER):
            self.phase = Phase.HOLD
            self.carries_finding = False
            return
        grades = self._grade_all()
        # A claim kept contested by a recorded decision is not waiting on a
        # card. Only a contest that no human has decided holds the run.
        if any(item.contested and not item.decision_recorded for item in grades):
            self.phase = Phase.HOLD
            self.carries_finding = False
            return
        if grades and all(item.sufficient for item in grades):
            self._mark_ready(grades)
            return
        for grade in grades:
            if grade.sufficient or self._settled_by_decision(grade):
                continue
            cap = self.policy.loops.max_follow_up_rounds
            if self.follow_up_rounds.get(grade.claim_id, 0) < cap:
                if self._follow_up(grade.claim_id):
                    self._route()
                return
            self._mark_insufficient(grade)
            return
        self._mark_ready(grades)

    def _settled_by_decision(self, grade: GradeResult) -> bool:
        """A decided, still-contested claim that more searching cannot lift.

        It already has the independent sources the gate needs. Only the
        contest keeps it below High, and that is the researcher's recorded
        call, so a follow-up round would spend money without changing it.
        """
        return grade.decision_recorded and (
            grade.independent_sources >= self.policy.sufficiency.min_independent_sources
        )

    def _follow_up(self, claim_id: str) -> bool:
        """Return True when the gate should run again. False when the run paused."""
        if self._halt_if_stopped():
            return False
        if not self._spend("follow_up"):
            return False
        claim = self.engine.store.get_claim(claim_id)
        if claim is None or self.plan is None:
            raise GovernanceError("follow-up needs a stored claim and a plan")
        next_round = self.follow_up_rounds.get(claim_id, 0) + 1
        self._save()
        draft = self.plan["draft"]
        assert isinstance(draft, dict)
        self._note_follow_up_baseline()
        if self._follow_up_over_budget():
            self._pause_follow_up_budget(claim_id)
            return False
        self._open_envelope_window()
        try:
            return self._run_follow_up(claim_id, next_round)
        except BudgetExceeded as exc:
            if exc.code != ENVELOPE_BUDGET:
                raise
            self._close_envelope_window()
            self.engine.emit(
                "envelope_boundary_stop",
                claim_id=claim_id,
                round=next_round,
                spend_usd=round(self._follow_up_spend(), 4),
                budget_usd=float(self.envelope["budget_usd"]) if self.envelope else 0.0,
                lane=Lane.HOLD_FOR_REVIEW.value,
            )
            self._stop_at_envelope_boundary(claim_id)
            return False
        finally:
            self._close_envelope_window()

    def _run_follow_up(self, claim_id: str, next_round: int) -> bool:
        """One follow-up round inside an open envelope window."""
        claim = self.engine.store.get_claim(claim_id)
        if claim is None or self.plan is None:
            raise GovernanceError("follow-up needs a stored claim and a plan")
        draft = self.plan["draft"]
        assert isinstance(draft, dict)
        proposal = self.researcher.propose_follow_up(
            claim.text,
            scope=str(self.plan["scope"]),
            round_n=next_round,
            plan_id=str(draft["plan_id"]),
        )
        if self._halt_if_stopped():
            return False
        if proposal is not None and self._follow_up_needs_revision(proposal):
            reason = "Follow-up query leaves the approved scope. " + proposal.reason
            approved = self._revise(
                reason=reason,
                scope=self._revision_scope(proposal),
                queries=[item.model_dump() for item in proposal.queries],
                follow_up=True,
            )
            if not approved:
                return False
            self.follow_up_rounds[claim_id] = next_round
            return self._finish_follow_up(claim_id, next_round, proposal.queries, proposal.queries[0].query)
        if self._follow_up_over_budget():
            self._pause_follow_up_budget(claim_id)
            return False
        self.follow_up_rounds[claim_id] = next_round
        if proposal is None:
            self.engine.emit(
                "follow_up_rejected",
                claim_id=claim_id,
                round=next_round,
                lane=Lane.FLAG.value,
                outcome=DecisionOutcome.CONTINUE.value,
            )
            return True
        return self._finish_follow_up(claim_id, next_round, proposal.queries, proposal.queries[0].query)

    def _finish_follow_up(self, claim_id: str, round_n: int, queries: list[AdapterQuery], query: str) -> bool:
        """Log the round and retrieve it. The plan is already approved."""
        fields: dict[str, object] = {}
        if self.envelope is not None:
            fields["envelope_hash"] = self.envelope["content_hash"]
            self.envelope["follow_up_rounds_run"] = int(self.envelope.get("follow_up_rounds_run") or 0) + 1
            fields["envelope_round"] = self.envelope["follow_up_rounds_run"]
        self.engine.emit(
            "follow_up",
            claim_id=claim_id,
            round=round_n,
            query=query,
            lane=Lane.FLAG.value,
            outcome=DecisionOutcome.CONTINUE.value,
            **fields,
        )
        if not self._retrieve(queries):
            return False
        if not self._extract():
            return False
        if not self._challenge():
            return False
        if not self._resolve_conflicts():
            return False
        return True

    def _changes_scope(self, proposal: FollowUpProposal) -> bool:
        """True only when the proposal leaves the public scholarly scope.

        A different scope string is not, by itself, a departure. Follow-up
        rounds were rewriting the approved scope into a narrower sentence and
        then waiting for approval, so each round studied a smaller topic. The
        approved scope stays. Code holds the plan when the proposal asks for
        licensed, confidential, or other out-of-scope material.
        """
        if self.plan is None:
            return True
        if text_out_of_scope(proposal.scope):
            return True
        return any(text_out_of_scope(item.query) for item in proposal.queries)

    def _follow_up_needs_revision(self, proposal: FollowUpProposal) -> bool:
        """True when this follow-up cannot stay on the approved plan.

        A same-or-narrower scope sentence does not replace the approved scope.
        A wider sentence is not adopted either: the approved scope stays, and
        the queries still run if they are public. A revision is opened when
        the text leaves the public scope, or when an active envelope does not
        include a query's source adapter.
        """
        if self._changes_scope(proposal):
            return True
        if self.envelope is None or self.plan is None:
            return False
        allowed = {str(item) for item in self.envelope.get("adapters", [])}  # type: ignore[union-attr]
        return any(item.adapter not in allowed for item in proposal.queries)

    def _revision_scope(self, proposal: FollowUpProposal) -> str:
        """Scope stored on a follow-up revision.

        Keep the approved scope when the proposal is the same or a narrowing,
        so a restatement cannot shrink the plan. Use the proposal's scope when
        it fails that check, so a person can see the widening or the
        non-public wording before anything is searched.
        """
        approved = str(self.plan["scope"]) if self.plan else proposal.scope
        if scope_within_envelope(approved, proposal.scope, self.question):
            return approved
        return proposal.scope

    def _retrieve(self, queries: list[AdapterQuery]) -> bool:
        pending = [item for item in queries if self._query_key(item) not in self.completed_queries]
        if not pending:
            return True
        if not self._spend("retrieve"):
            return False
        by_name = {adapter.name: adapter for adapter in self.adapters}
        for item in pending:
            key = self._query_key(item)
            if self._near_duplicate_query(item):
                # A near-duplicate of a query that already ran is finished.
                # A query skipped because its adapter was missing stays out of
                # completed_queries so a later retrieve can retry it.
                self.completed_queries.add(key)
                self.skipped_queries.pop(key, None)
                self.engine.emit(
                    "retrieve_skipped",
                    adapter=item.adapter,
                    query=item.query,
                    reason="near_duplicate_query",
                    lane=Lane.PASS_AND_LOG.value,
                )
                continue
            adapter = by_name.get(item.adapter)
            if adapter is None:
                reason = self._skip_reason(item.adapter)
                if self.skipped_queries.get(key) != reason:
                    self.engine.emit(
                        "retrieve_skipped",
                        adapter=item.adapter,
                        query=item.query,
                        reason=reason,
                        lane=Lane.FLAG.value,
                    )
                self.skipped_queries[key] = reason
                continue
            self.skipped_queries.pop(key, None)
            self.completed_queries.add(key)
            works = sorted(adapter.search(item.query, limit=10), key=lambda work: work.source.id)
            self.engine.store.log_search(
                SearchLog(
                    query=item.query,
                    tool=item.adapter,
                    result_count=len(works),
                    id=self.engine.ids(),
                    run_at=self.engine.clock.now(),
                )
            )
            self.engine.emit(
                "retrieve",
                adapter=item.adapter,
                query=item.query,
                count=len(works),
                lane=Lane.PASS_AND_LOG.value,
            )
            for work in works:
                self._admit(work)
        return True

    def _admit(self, work: RetrievedWork) -> None:
        if self.engine.store.get_source(work.source.id) is not None:
            return
        text = work.text or ""
        if not text.strip():
            text = self._fetch_abstract(work.source)
            if text.strip():
                self.engine.emit(
                    "abstract_fetched",
                    source_id=work.source.id,
                    lane=Lane.PASS_AND_LOG.value,
                )
        self.texts[work.source.id] = text
        result = self.engine.admit_source(work.source, text=text or None)
        source = result.source
        if source.status == "pending" and result.decision.reason_code == ReasonCode.UNVERIFIABLE.value:
            source = self._resolve_unverifiable(source)
        reason = result.decision.reason_code
        if source.status == "admitted" and reason == ReasonCode.UNVERIFIABLE.value:
            reason = None
        # Retraction, licensing, injection, and duplicates keep their own codes.
        # Anything else that shares no distinctive term with the approved scope
        # is off topic. The row stays, with OFF_TOPIC, and the model is not called.
        # Empty text is fetched above. If the title is still off topic, that is
        # OFF_TOPIC. A source that is on topic but still has no text is held
        # later as NO_TEXT, not excluded here.
        if reason not in {"SUSPECT_CONTENT", "RETRACTED", "NOT_PUBLIC", "DUPLICATE"}:
            if source.status != "pending" and not on_topic(source.title, self.texts.get(source.id, ""), self._plan_scope()):
                self.engine.exclude_off_topic(source.id, note="relevance_below_cutoff")
                return
        if reason == "SUSPECT_CONTENT":
            self._open_card(
                Trigger.SUSPECT_CONTENT,
                mode=CardMode.REVIEW_QUEUE,
                blocking=False,
                source_id=work.source.id,
                uncertainty="Retrieved text matched the untrusted-content scan and was quarantined.",
                options=("release", "exclude"),
            )
        elif reason == "NOT_PUBLIC":
            self._open_card(
                Trigger.POLICY_OR_PRIVACY,
                mode=CardMode.REVIEW_QUEUE,
                blocking=False,
                source_id=work.source.id,
                uncertainty="Licensed or non-public material was excluded.",
                options=("remove", "confirm_public"),
            )
        elif reason == "RETRACTED":
            self._open_card(
                Trigger.RETRACTION_AFTER_USE,
                mode=CardMode.REVIEW_QUEUE,
                blocking=False,
                source_id=work.source.id,
                uncertainty="A retracted source was excluded before tiering.",
                options=("regrade",),
            )

    def _extract(self) -> bool:
        fresh = self._fresh_sources()
        if not fresh:
            return True
        if self.plan is None:
            return False
        # Classify first. A budget halt must not mark a pair done before the
        # model ran, and a source with no lexical bearing must not be billed.
        planned: list[tuple[Claim, list[tuple[Source, str]]]] = []
        skips: list[tuple[str, str, str]] = []
        for claim_id in self.plan["claim_ids"]:
            claim = self.engine.store.get_claim(str(claim_id))
            if claim is None:
                continue
            batch: list[tuple[Source, str]] = []
            for source in fresh:
                pair = f"{claim_id}\t{source.id}"
                if pair in self.extracted_pairs:
                    continue
                text = self._ensure_text(source)
                note = self._prefilter_note(source, text, claim.text)
                if note:
                    skips.append((pair, source.id, note))
                    continue
                batch.append((source, text))
            if batch:
                planned.append((claim, batch))
        if planned and not self._spend("extract"):
            return False
        if planned:
            self._save()
        skipped_notes: dict[str, str] = {}
        for pair, source_id, note in skips:
            self.extracted_pairs.add(pair)
            self.retryable_pairs.discard(pair)
            skipped_notes[source_id] = note
            self.engine.emit(
                "extractor_skipped",
                source_id=source_id,
                claim_id=pair.split("\t", 1)[0],
                reason="NO_TEXT" if note == "no_extractable_text" else "OFF_TOPIC",
                note=note,
                lane=Lane.HOLD_FOR_REVIEW.value if note == "no_extractable_text" else Lane.FLAG.value,
            )
        for claim, batch in planned:
            try:
                results = self.extractor.extract(claim, batch)
            except BudgetExceeded as exc:
                partial = getattr(exc, "partial_results", None)
                if partial:
                    self._keep_paid_results(claim, batch, partial, code=exc.code)
                raise
            for (source, _text), result in zip(batch, results, strict=True):
                pair = f"{claim.id}\t{source.id}"
                if result.reason == "provider_error":
                    # Record the pair as done for this pass so follow-up does not
                    # immediately call the provider again. resume and reextract
                    # put it back in the queue.
                    self.retryable_pairs.add(pair)
                    self.extracted_pairs.add(pair)
                    continue
                self.retryable_pairs.discard(pair)
                self.extracted_pairs.add(pair)
                self.model_pairs.add(pair)
        retryable_sources = {pair.split("\t", 1)[1] for pair in self.retryable_pairs}
        for source in fresh:
            self.extracted.add(source.id)
            if source.id in retryable_sources:
                continue
            if self._source_was_modeled(source.id):
                continue
            note = skipped_notes.get(source.id)
            if not note:
                continue
            current = self.engine.store.get_source(source.id)
            if current is None or current.status != "admitted":
                continue
            if note == "no_extractable_text":
                self.engine.hold_no_text(source.id, note=note)
            else:
                self.engine.exclude_off_topic(source.id, note=note)
        return True

    def _keep_paid_results(
        self,
        claim: Claim,
        batch: list[tuple[Source, str]],
        results: list[ExtractionResult],
        *,
        code: str,
    ) -> None:
        """Record the pairs a halted batch already paid for.

        Before this, a budget halt mid-batch dropped every reply in the batch,
        including the ones that were already billed, and a later pass paid for
        them again. Their evidence is now written by the extractor, and the
        pairs are marked done here. Pairs the meter refused stay unread.
        """
        kept = 0
        refused = 0
        for (source, _text), result in zip(batch, results, strict=True):
            pair = f"{claim.id}\t{source.id}"
            if result.reason == BUDGET_HALT:
                refused += 1
                continue
            if result.reason == "provider_error":
                self.retryable_pairs.add(pair)
                self.extracted_pairs.add(pair)
                continue
            self.retryable_pairs.discard(pair)
            self.extracted_pairs.add(pair)
            self.model_pairs.add(pair)
            kept += 1
        self.engine.emit(
            "budget_halt_kept_results",
            claim_id=claim.id,
            code=code,
            kept_pairs=kept,
            refused_pairs=refused,
            lane=Lane.PASS_AND_LOG.value,
        )

    def _prefilter_note(self, source: Source, text: str, claim: str) -> str | None:
        """Why this pair should not be sent to the model, or None to send it."""
        if not text or not text.strip():
            return "no_extractable_text"
        if not bears_on_claim(source.title, text, claim):
            return "deterministic_prefilter"
        return None

    def _source_was_modeled(self, source_id: str) -> bool:
        suffix = "\t" + source_id
        return any(pair.endswith(suffix) for pair in self.model_pairs)

    def _plan_scope(self) -> str:
        if not self.plan:
            return ""
        return str(self.plan.get("scope") or "")

    def _near_duplicate_query(self, item: AdapterQuery) -> bool:
        prefix = f"{item.adapter}\t"
        for previous in self.completed_queries:
            if not previous.startswith(prefix):
                continue
            earlier = previous[len(prefix):]
            if queries_near_duplicate(earlier, item.query):
                return True
        return False

    def _fresh_sources(self) -> list[Source]:
        found: list[Source] = []
        for source in self.engine.store.sources():
            if source.status != "admitted" or source.id in self.extracted:
                continue
            if source.id not in self.texts:
                continue
            found.append(source)
        return sorted(found, key=lambda source: source.id)

    def _challenge(self) -> bool:
        sources = self._load_bearing()
        if not sources:
            return True
        if not self._spend("tier_challenge"):
            return False
        self._save()
        raised: list[str] = []
        for source_id in sources:
            source = self.engine.store.get_source(source_id)
            if source is None or source.tier is None or source.tier_ceiling is None:
                continue
            excerpts = self._excerpt_ids(source_id)
            verdict = self.critic.challenge_tier(
                source_id=source_id,
                ceiling=source.tier_ceiling,
                current=source.tier,
                excerpt_ids=excerpts,
            )
            if verdict.rejected or verdict.discarded:
                self.engine.emit(
                    "critic_rating_discarded",
                    source_id=source_id,
                    lane=Lane.FLAG.value,
                )
                continue
            if verdict.action == "keep":
                continue
            if verdict.action == "flag":
                self.engine.emit(
                    "tier_flagged",
                    source_id=source_id,
                    lane=Lane.FLAG.value,
                )
                continue
            proposed = verdict.proposed_tier or source.tier
            raised_above = tier_rank(proposed) > tier_rank(source.tier) or exceeds_ceiling(
                proposed, source.tier_ceiling
            )
            if raised_above:
                self.engine.emit(
                    "tier_raise_rejected",
                    source_id=source_id,
                    proposed=proposed,
                    tier=source.tier,
                    ceiling=source.tier_ceiling,
                    lane=Lane.BLOCK_OR_STOP.value,
                )
                raised.append(source_id)
                continue
            if tier_rank(proposed) == tier_rank(source.tier):
                continue
            self.engine.propose_tier(
                source_id,
                proposed,
                made_by="agent",
                excerpt_ids=list(verdict.excerpt_ids),
            )
        if raised:
            grades = {item.claim_id: item for item in self._grade_all()}
            for source_id in raised:
                claim_id = self._claim_for_source(source_id)
                grade = grades.get(claim_id) if claim_id else None
                self._open_card(
                    Trigger.DISPUTED_TIER,
                    mode=CardMode.REVIEW_QUEUE,
                    blocking=True,
                    source_id=source_id,
                    claim_id=claim_id,
                    grade=None if grade is None else grade.grade.value,
                    uncertainty="The Critic proposed a tier the code rejected.",
                    options=("confirm", "reverse"),
                    evidence_ids=tuple(self._excerpt_ids(source_id)),
                )
            self.phase = Phase.HOLD
            self.carries_finding = False
            return False
        return True

    def _resolve_conflicts(self) -> bool:
        """Mechanical pairs are settled in code. One substantive pair gets one brief.

        A pair the researcher already resolved, for the same claim and the same
        two sources, is not briefed again. A new contradicting source is. That
        card names the earlier decision.
        """
        if self.plan is None:
            return True
        held = False
        briefed = False
        for claim_id in self.plan["claim_ids"]:
            claim_key = str(claim_id)
            mechanical, substantive = self._split_pairs(claim_key)
            for left, right in mechanical:
                self.engine.resolve_conflict(claim_key, left, right, critic=None)
            resolved = self._resolved_source_pairs(claim_key)
            open_pairs = self._open_conflict_pairs(claim_key)
            settled_contradictors = self._resolved_contradicting_sources(claim_key)
            remaining = []
            for left, right in substantive:
                if self._pair_excluded(left, right):
                    continue
                sources = frozenset({self._source_of(left).id, self._source_of(right).id})
                # `right` is the contradicting evidence. A new support against a
                # source the researcher already settled does not reopen the card.
                # A contradicting source that was not part of that decision does.
                if self._source_of(right).id in settled_contradictors:
                    continue
                if sources in resolved or sources in open_pairs:
                    continue
                remaining.append((left, right))
            if not remaining:
                continue
            batched: list[tuple[str, str]] = []
            prior_note = self._prior_decision(claim_key)
            if self.policy.loops.settled_contradictions == "qualify" and prior_note:
                if self._has_open(Trigger.GENUINE_CONTRADICTION, claim_key):
                    held = True
                    continue
                material = self._triage_settled_pairs(claim_key, remaining, settled_contradictors, prior_note)
                if not material:
                    continue
                remaining = material
                batched = material[1:]
            if not briefed:
                self._save()
                briefed = True
            left, right = remaining[0]
            result = self.engine.resolve_conflict(
                claim_key,
                left,
                right,
                critic=self._brief_caller(claim_key, left, right),
            )
            if result.brief is None:
                continue
            for extra_left, extra_right in batched:
                self.engine.add_batched_contradiction(claim_key, extra_left, extra_right)
            grade = self.engine.grade_claim(claim_key).grade.value if batched else (
                result.grade.grade.value if result.grade is not None else None
            )
            prior = self._prior_decision(claim_key)
            uncertainty = "Two credible sources conflict. This brief does not decide the conflict."
            if prior:
                uncertainty = f"{uncertainty} An earlier decision on this claim recorded: {prior}"
            if batched:
                uncertainty = (
                    f"{uncertainty} This card also carries {len(batched)} other materially new "
                    "pair(s) on the same claim; one decision covers them all."
                )
            payload = _brief_payload(result.brief)
            if prior:
                payload["prior_decision"] = prior
            self._open_card(
                Trigger.GENUINE_CONTRADICTION,
                mode=CardMode.REVIEW_QUEUE,
                blocking=True,
                claim_id=claim_key,
                grade=grade,
                uncertainty=uncertainty,
                options=("record_decision",),
                evidence_ids=(left, right, *[item for pair in batched for item in pair]),
                excerpts=self._excerpts((left, right, *[item for pair in batched for item in pair])),
                brief=payload,
                prior_decision=prior,
            )
            held = True
        if held:
            self.phase = Phase.HOLD
            self.carries_finding = False
            return False
        return True

    def _triage_settled_pairs(
        self,
        claim_id: str,
        pairs: list[tuple[str, str]],
        settled_contradictors: set[str],
        prior_note: str,
    ) -> list[tuple[str, str]]:
        """Apply the settled-contradiction rule. Return the materially new pairs.

        The claim already has a recorded human decision. A new pair is
        materially new when (a) its contradicting source outranks, by tier,
        every contradicting source that decision covered, or (b) the claim's
        unsettled contradicting T1 or T2 independence groups reach
        ``min_independent_sources``, so the weight of evidence could flip.
        Every other pair is attached as a qualifier under the decision (one
        row per contradicting source), logged, and shown in the report.
        """
        settled_rank = 0
        for source_id in settled_contradictors:
            source = self.engine.store.get_source(source_id)
            if source is not None:
                settled_rank = max(settled_rank, tier_rank(source.tier or "T3"))
        unsettled_groups: set[str] = set()
        for _left, right in pairs:
            source = self._source_of(right)
            if source.status == "admitted" and source.tier in {"T1", "T2"}:
                unsettled_groups.add(source.independence_group or source.id)
        flips = len(unsettled_groups) >= self.policy.sufficiency.min_independent_sources
        material: list[tuple[str, str]] = []
        qualified_sources: set[str] = set()
        for left, right in pairs:
            contradictor = self._source_of(right)
            outranks = tier_rank(contradictor.tier or "T3") > settled_rank
            if flips or outranks:
                material.append((left, right))
                continue
            if contradictor.id in qualified_sources:
                continue
            qualified_sources.add(contradictor.id)
            self.engine.attach_qualifier(
                claim_id,
                left,
                right,
                note=f"Attached as a qualifier under the earlier decision on this claim: {prior_note}",
            )
        return material

    def _brief_caller(self, claim_id: str, left: str, right: str):
        positions = self._brief_positions(claim_id, left, right)

        def call():
            return self.critic.write_brief(claim_id, [left, right], positions=positions)

        return call

    def _brief_positions(self, claim_id: str, left: str, right: str) -> str:
        """Excerpt text and source metadata for both sides of one conflict."""
        claim = self.engine.store.get_claim(claim_id)
        lines = [f"Claim: {claim.text if claim is not None else claim_id}"]
        for evidence_id in (left, right):
            record = self.engine.store.get_evidence(evidence_id)
            source = self._source_of(evidence_id)
            lines.append(
                "\n".join(
                    [
                        f"Evidence-Id: {evidence_id}",
                        f"Source-Id: {source.id}",
                        f"Title: {source.title}",
                        f"Author: {source.author or ''}",
                        f"Published: {source.published_at or ''}",
                        f"Venue: {source.venue or ''}",
                        f"DOI: {source.doi or ''}",
                        f"URL: {source.url}",
                        f"Stance: {record.stance.value if record is not None else ''}",
                        f"Locator: {record.locator if record is not None else ''}",
                        f"Excerpt: {record.excerpt if record is not None else ''}",
                    ]
                )
            )
        return "\n\n".join(lines)

    def _apply_decision(
        self,
        card: DecisionCard,
        choice: str,
        reason: str,
        *,
        scope: str | None,
        tier: str | None,
        allow_follow_ups: int | None = None,
        follow_up_budget: float | None = None,
        edit_mode: str | None = None,
        human_draft: SynthesisDraft | None = None,
    ) -> None:
        trigger = Trigger(card.trigger)
        if trigger is Trigger.PLAN_APPROVAL and choice == "approve":
            if self.plan is None:
                raise GovernanceError("There is no frozen plan waiting for approval")
            rounds, budget = resolve_grant(
                self.policy,
                allow_follow_ups=allow_follow_ups,
                follow_up_budget=follow_up_budget,
            )
            self.actions[-1]["allow_follow_ups"] = rounds
            self.actions[-1]["follow_up_budget"] = budget
            self._record_human(reason, choice=choice, claim_id=None)
            self._complete_approval(reason, rounds, budget)
            return
        if trigger is Trigger.PLAN_APPROVAL and choice == "edit":
            if not scope:
                raise GovernanceError("editing a plan requires a scope")
            self._record_human(reason, choice=choice, claim_id=None)
            # A human edit is a new approval. It is not a follow-up, so the
            # envelope does not auto-approve it. text keeps the queries.
            mode = edit_mode or "replan"
            current = str(self.plan["scope"]) if self.plan else ""
            if mode == "text" or not scopes_materially_differ(current, scope):
                self._revise(reason=reason, scope=scope, queries=None)
                return
            self._replan(reason=reason, scope=scope)
            return
        if trigger is Trigger.PLAN_APPROVAL and choice == "reject":
            self._stop_without_finding(reason, choice)
            return
        if trigger is Trigger.AMBIGUOUS_OR_OUT_OF_SCOPE:
            self._stop_without_finding(reason, choice)
            return
        if trigger is Trigger.GENUINE_CONTRADICTION and card.claim_id:
            unresolved = self.engine.store.contradictions(card.claim_id, unresolved_only=True)
            self.engine.resolve_contested_claim(card.claim_id, note=reason)
            if unresolved and not self._decision_event_logged(card.id):
                self.engine.emit(
                    "researcher_decision",
                    actor="human",
                    card_id=card.id,
                    choice=choice,
                    reason=reason,
                    claim_id=card.claim_id,
                    lane=Lane.PASS_AND_LOG.value,
                )
            self.phase = Phase.HOLD
            self._route()
            return
        if trigger is Trigger.INSUFFICIENT_EVIDENCE and choice == "accept_flagged":
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            self._mark_ready(self._grade_all(), carries=False)
            return
        if trigger is Trigger.INSUFFICIENT_EVIDENCE and choice == "widen":
            if not scope:
                raise GovernanceError("widening a plan requires a scope")
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            if self._halt_if_stopped():
                return
            if self._revise(reason=reason, scope=scope, queries=None, follow_up=True):
                self._advance()
            return
        if trigger is Trigger.INSUFFICIENT_EVIDENCE and choice == "drop":
            self._stop_without_finding(reason, choice, claim_id=card.claim_id)
            return
        if trigger is Trigger.DISPUTED_TIER and choice == "confirm":
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            self.phase = Phase.HOLD
            self._route()
            return
        if trigger is Trigger.DISPUTED_TIER and choice == "reverse":
            if card.source_id is None or tier is None:
                raise GovernanceError("reversing a tier requires the source and the tier to set")
            self.engine.apply_human_decision(card.source_id, new_status="admitted", note=reason, tier=tier)
            self.engine.emit(
                "researcher_decision",
                actor="human",
                card_id=card.id,
                choice=choice,
                reason=reason,
                lane=Lane.PASS_AND_LOG.value,
            )
            self.phase = Phase.HOLD
            self._route()
            return
        if trigger is Trigger.BUDGET_OR_CAP and choice == "resume":
            self._record_human(reason, choice=choice, claim_id=None)
            self.max_steps += self.step_grant
            halted_by, resume_phase = self.halt_code, self.resume_phase
            self.halt_code = None
            self.resume_phase = None
            fields: dict[str, object] = {"max_steps": self.max_steps}
            if halted_by is not None:
                # A cost or time halt grants one more ceiling of each.
                if halted_by not in {STEP_CAP, CALL_CEILING}:
                    self.meter.grants += 1
                fields["halt_code"] = halted_by
                fields["grants"] = self.meter.grants
            self.engine.emit(
                "budget_resumed",
                actor="human",
                lane=Lane.PASS_AND_LOG.value,
                **fields,
            )
            if resume_phase == Phase.READY_FOR_SYNTHESIS.value and self.plan and self.plan["approved"]:
                self.phase = Phase.READY_FOR_SYNTHESIS
                self._synthesize()
            elif self.plan and self.plan["approved"]:
                self.phase = Phase.HOLD
                self._advance()
            elif self.plan:
                self.phase = Phase.AWAIT_APPROVAL
            elif resume_phase == Phase.NEW.value:
                # Halted during plan search: plan again from the question.
                self.phase = Phase.NEW
                self._plan()
            return
        if trigger is Trigger.BUDGET_OR_CAP and choice == "end":
            self._stop_without_finding(reason, choice)
            return
        if trigger is Trigger.DRAFT_REVIEW_FAILED and choice == "accept_flagged":
            if not self.draft_candidate:
                self._stop_without_finding(reason, choice, claim_id=card.claim_id)
                return
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            self._release(SynthesisDraft.model_validate(self.draft_candidate), critic_accepted=False)
            return
        if trigger is Trigger.DRAFT_REVIEW_FAILED and choice == "human_edit":
            if human_draft is None:
                raise GovernanceError("human_edit needs a replacement draft")
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            self.engine.emit(
                "human_edited_draft",
                actor="human",
                card_id=card.id,
                draft_id=human_draft.draft_id,
                sentences=len(human_draft.sentences),
                evidence_ids=[
                    citation.evidence_id for sentence in human_draft.sentences for citation in sentence.citations
                ],
                lane=Lane.FLAG.value,
                checkpoint="output",
            )
            self._release(human_draft, critic_accepted=False, human_edited=True)
            return
        if trigger is Trigger.DRAFT_REVIEW_FAILED and choice in {"end", "edit"}:
            # ``end`` stops with no finding. ``edit`` is the same choice under
            # its old name: cards opened before human_edit existed still offer
            # it, and it never edited any text.
            self._stop_without_finding(reason, choice, claim_id=card.claim_id)
            return
        if trigger is Trigger.DRAFT_REVIEW_FAILED and choice == "rerun":
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            self.phase = Phase.READY_FOR_SYNTHESIS
            self._synthesize()
            return
        if trigger is Trigger.SUSPECT_CONTENT and card.source_id and choice == "release":
            self.engine.apply_human_decision(card.source_id, new_status="admitted", note=reason)
            self.engine.emit(
                "researcher_decision",
                actor="human",
                card_id=card.id,
                choice=choice,
                reason=reason,
                lane=Lane.PASS_AND_LOG.value,
            )
            return
        if trigger is Trigger.SUSPECT_CONTENT and card.source_id and choice == "exclude":
            self.engine.apply_human_decision(card.source_id, new_status="excluded", note=reason)
            return
        if trigger in {Trigger.POLICY_OR_PRIVACY, Trigger.RETRACTION_AFTER_USE}:
            self._record_human(reason, choice=choice, claim_id=card.claim_id)
            if choice == "regrade":
                self._grade_all()
            return
        self._record_human(reason, choice=choice, claim_id=card.claim_id)

    def _revise(
        self,
        *,
        reason: str,
        scope: str | None,
        queries: list[dict[str, object]] | None,
        follow_up: bool = False,
    ) -> bool:
        """Revise the plan. Return True when the new version is auto-approved.

        ``follow_up`` is set for a follow-up proposal and for an
        insufficient-evidence widen. An edit of the plan is never a follow-up,
        so it always waits. With no envelope, a follow-up revision waits too.
        """
        if follow_up and self._halt_if_stopped():
            return False
        if self.plan is None:
            raise GovernanceError("There is no plan to revise")
        draft = dict(self.plan["draft"])  # type: ignore[arg-type]
        assert isinstance(draft, dict)
        current_queries = tuple(str(item["query"]) for item in draft["queries"])
        new_scope = str(draft["scope"] if scope is None else scope)
        new_query_strings = current_queries if queries is None else tuple(str(item["query"]) for item in queries)
        frozen = self._frozen()
        revised = revise_plan(frozen, reason=reason, scope=new_scope, queries=new_query_strings)
        if revised.version == frozen.version:
            raise GovernanceError("A plan change requires a different scope or different queries")
        draft["scope"] = revised.scope
        if queries is not None:
            draft["queries"] = queries
        self.plan["draft"] = draft
        self.plan["version"] = revised.version
        self.plan["approved"] = False
        self.plan["change_reason"] = reason
        self.plan["scope"] = revised.scope
        self.plan["content_hash"] = plan_content_hash(self.plan)
        self.phase = Phase.AWAIT_APPROVAL
        self.engine.emit(
            "plan_revised",
            version=revised.version,
            reason=reason,
            content_hash=self.plan["content_hash"],
            scope=revised.scope,
            lane=Lane.HOLD_FOR_REVIEW.value,
            **self._missing_adapter_fields(),
        )
        uncertainty = "The plan changed, so it needs approval again. No search runs until you approve it."
        if follow_up:
            verdict = revision_within_envelope(
                self.envelope,
                scope=str(self.plan["scope"]),
                queries=[(item.adapter, item.query) for item in self._plan_queries()],
                spend_usd=self._follow_up_spend(),
            )
            if verdict is not None and verdict.allowed:
                self._auto_approve_under_envelope()
                return True
            if verdict is not None:
                uncertainty = verdict.detail
                self.engine.emit(
                    "envelope_refused",
                    actor="code",
                    code=verdict.code,
                    envelope_hash=self.envelope["content_hash"] if self.envelope else "",
                    version=self.plan["version"],
                    lane=Lane.HOLD_FOR_REVIEW.value,
                )
        self._open_plan_card(uncertainty)
        return False

    def _replan(self, *, reason: str, scope: str) -> None:
        """Run the Researcher again under ``scope`` and freeze that plan.

        The new plan is a new version and a new hash. It is not approved.
        A follow-up envelope does not apply: a person has to approve the
        edit. A rejected payload keeps the previous queries and still waits.
        """
        if self.plan is None:
            raise GovernanceError("There is no plan to revise")
        old_hash = str(self.plan["content_hash"])
        if not self._spend("plan"):
            return
        self._save()
        self.researcher.question = self.question
        self.researcher.required_scope = scope
        try:
            draft = self.researcher.plan_under_scope(scope)
        finally:
            self.researcher.required_scope = ""
        if draft is None or not draft.queries:
            self.engine.emit(
                "plan_replan_failed",
                actor="code",
                reason=reason,
                scope=scope,
                old_hash=old_hash,
                lane=Lane.FLAG.value,
            )
            self._revise(reason=reason, scope=scope, queries=None)
            return
        self._install_replanned(draft, reason=reason, scope=scope, old_hash=old_hash)

    def _install_replanned(
        self,
        draft: ResearchPlanDraft,
        *,
        reason: str,
        scope: str,
        old_hash: str,
    ) -> None:
        """Replace the frozen plan with a Researcher draft and wait again."""
        if self.plan is None:
            raise GovernanceError("There is no plan to revise")
        data = draft.model_dump()
        data["scope"] = scope
        queries = tuple(str(item["query"]) for item in data["queries"])
        frozen = self._frozen()
        revised = revise_plan(frozen, reason=reason, scope=scope, queries=queries)
        if revised.version == frozen.version:
            raise GovernanceError("A plan change requires a different scope or different queries")
        stored = ResearchPlanDraft.model_validate(data)
        coverage = assess_coverage(self.question, stored)
        node = PlanNode(
            id=stored.plan_id,
            queries=queries,
            code_score=code_score_for(stored, available=self.researcher.available_adapters),
            scope=scope,
            elements=element_ids(stored),
            coverage_ratio=coverage.ratio,
            uncovered_parts=coverage.uncovered,
        )
        rating = self.critic.score_plan(node)
        score, _used, _fallback = score_node(node, rating, self.policy)
        self.plan = {
            "version": revised.version,
            "approved": False,
            "score": score,
            "depth": frozen.depth,
            "change_reason": reason,
            "draft": data,
            "claim_ids": self._upsert_claims(data),
            "scope": scope,
            "uncovered_question_parts": list(coverage.uncovered),
        }
        self.plan["content_hash"] = plan_content_hash(self.plan)
        self.phase = Phase.AWAIT_APPROVAL
        new_hash = str(self.plan["content_hash"])
        self.engine.emit(
            "plan_replanned",
            actor="code",
            old_hash=old_hash,
            new_hash=new_hash,
            reason=reason,
            version=revised.version,
            scope=scope,
            lane=Lane.HOLD_FOR_REVIEW.value,
        )
        self.engine.emit(
            "plan_revised",
            version=revised.version,
            reason=reason,
            content_hash=new_hash,
            scope=scope,
            lane=Lane.HOLD_FOR_REVIEW.value,
            **self._missing_adapter_fields(),
        )
        self._open_plan_card(
            "The scope changed, so the Researcher planned again. "
            "The new plan needs approval. No search runs until you approve it."
        )

    def _open_plan_card(self, base: str) -> None:
        """Open the plan-approval card, including any uncovered question parts."""
        self._open_card(
            Trigger.PLAN_APPROVAL,
            mode=CardMode.WAIT,
            blocking=True,
            uncertainty=self._approval_uncertainty(base),
            options=("approve", "edit", "reject"),
            uncovered_question_parts=self._uncovered_parts(),
        )

    def _upsert_claims(self, draft: dict[str, object]) -> list[str]:
        """Store key claims for a plan. An existing id is updated, not inserted again."""
        plan_id = str(draft["plan_id"])
        claims = draft.get("key_claims", [])
        if not isinstance(claims, list):
            return []
        claim_ids: list[str] = []
        for index, text in enumerate(claims):
            claim_id = f"claim-{plan_id}-{index}"
            existing = self.engine.store.get_claim(claim_id)
            if existing is None:
                self.engine.add_claim(Claim(text=str(text), is_key=True, id=claim_id))
            elif existing.text != text:
                existing.text = str(text)
                existing.is_key = True
                self.engine.store.update_claim(existing)
            claim_ids.append(claim_id)
        return claim_ids

    def _uncovered_parts(self) -> tuple[str, ...]:
        if self.plan is None:
            return ()
        raw = self.plan.get("uncovered_question_parts", [])
        if not isinstance(raw, list):
            return ()
        return tuple(str(item) for item in raw if str(item).strip())

    def _report_notes(self) -> tuple[str, ...]:
        notes = list(
            report_governance_notes(
                self.envelope,
                stopped=self.stopped,
                stop_note=str((self.handoff or {}).get("note", "")) if self.stopped else None,
            )
        )
        parts = self.plan.get("uncovered_question_parts") if self.plan else ()
        notes.extend(uncovered_question_notes(parts))
        return tuple(notes)

    def _resolve_edit_mode(self, card: DecisionCard, choice: str, edit_mode: str | None) -> str | None:
        """``replan`` is the default for a plan edit. Other cards reject the flag."""
        plan_edit = choice == "edit" and card.trigger == Trigger.PLAN_APPROVAL.value
        if not plan_edit:
            if edit_mode is not None:
                raise GovernanceError("edit-mode applies only when editing a plan")
            return None
        mode = edit_mode or "replan"
        if mode not in {"text", "replan"}:
            raise GovernanceError("edit-mode must be text or replan")
        return mode

    def _auto_approve_under_envelope(self) -> None:
        """Approve the revised plan in code, under the original grant."""
        if self.envelope is None or self.plan is None:
            raise GovernanceError("There is no envelope to approve under")
        phrase = envelope_phrase(str(self.envelope["content_hash"]))
        self.plan["approved"] = True
        self.phase = Phase.HOLD
        self.envelope["rounds_used"] = int(self.envelope["rounds_used"]) + 1
        record = {
            "version": self.plan["version"],
            "plan_hash": self.plan["content_hash"],
            "reason": phrase,
            "approver": self.envelope["approver"],
        }
        approvals = self.envelope["auto_approvals"]
        if not isinstance(approvals, list):
            approvals = []
            self.envelope["auto_approvals"] = approvals
        approvals.append(record)
        self.engine.emit(
            "plan_approved",
            actor="code",
            approver=str(self.envelope["approver"]),
            version=self.plan["version"],
            content_hash=self.plan["content_hash"],
            envelope_hash=self.envelope["content_hash"],
            reason=phrase,
            lane=Lane.PASS_AND_LOG.value,
        )

    def _mark_ready(self, grades: list[GradeResult], *, carries: bool | None = None) -> None:
        if self._halt_if_stopped():
            return
        if carries is None:
            carries = bool(grades) and all(item.carries_finding for item in grades)
        self.phase = Phase.READY_FOR_SYNTHESIS
        self.carries_finding = bool(carries)
        self.handoff = {
            "ready": True,
            "claim_ids": [item.claim_id for item in grades],
            "grades": [item.grade.value for item in grades],
            "carries_finding": self.carries_finding,
            "note": HANDOFF_NOTE,
        }
        lane = Lane.PASS_AND_LOG if self.carries_finding else Lane.FLAG
        self.engine.emit(
            "ready_for_synthesis",
            carries_finding=self.carries_finding,
            lane=lane.value,
        )
        self._synthesize()

    def _synthesize(self) -> None:
        """Draft, review, and either write the report or open one decision card.

        A mock with no synthesis script leaves the run at the handoff. A draft
        the code rejects, or a Critic review that does not accept it, counts
        toward the revision cap. The cap is two revisions after the original.
        """
        if self.plan is None or self.phase is Phase.ESCALATED:
            return
        self._account_before_synthesis()
        packet = self._packet()
        cap = self.policy.loops.max_draft_revisions
        revision = 0
        candidate: SynthesisDraft | None = None
        self._last_draft_reasons = ()
        self._cycle_reviews = []
        while True:
            if self._halt_if_stopped():
                return
            self.revisions = revision
            self._save()
            attempt = self.synthesizer.compose(packet, revision=revision, feedback=self._last_draft_reasons)
            if attempt.status == "unavailable":
                self.engine.emit(
                    "synthesis_unavailable",
                    revision=revision,
                    lane=Lane.FLAG.value,
                    checkpoint="output",
                )
                # No script at all leaves the handoff in place. A gap after a
                # real draft still counts toward the revision cap.
                if revision == 0 and candidate is None:
                    return
                if revision >= cap:
                    self._escalate_draft(candidate)
                    return
                revision += 1
                continue
            released, code_ok = self._consider_draft(attempt.draft, revision)
            if released:
                return
            if code_ok and attempt.draft is not None:
                candidate = attempt.draft
            if revision >= cap:
                self._escalate_draft(candidate)
                return
            revision += 1

    def _account_before_synthesis(self) -> None:
        """Give every admitted, uncited-able source a visible reason before drafting.

        Two cases used to break the output checkpoint:

        - A source whose every committed excerpt on the plan's claims is
          ``neutral`` was excluded here as ``OFF_TOPIC``, silently and with no
          note, even when it had a T2 tier. It was not off topic: the
          Extractor-Evaluator read it and found no stance. It now stays
          admitted with its tier, and code records ``NO_STANCE`` with the
          neutral excerpt ids so the report lists it. Its excerpts are left out
          of the synthesis packet, as before.
        - A source with no committed excerpt at all (every extractor reply was
          rejected, for example ``claim_mismatch``) sat admitted with no
          reason, so every draft failed as ``unaccounted_sources`` and no
          revision could fix it. It is now held as pending ``UNVERIFIABLE``
          with the note ``no_committed_excerpt``. A source waiting on a
          provider retry is left alone; ``krios reextract`` handles it.

        Both changes are logged as status changes and summarized in one
        ``synthesis_accounting`` event.
        """
        if self.plan is None:
            return
        claim_ids = {str(item) for item in self.plan["claim_ids"]}
        retryable = {pair.split("\t", 1)[1] for pair in self.retryable_pairs}
        by_source: dict[str, list] = {}
        for record in self.engine.store.evidence():
            if record.claim_id in claim_ids and record.committed and not record.branch_pruned:
                by_source.setdefault(record.source_id, []).append(record)
        no_stance: list[str] = []
        held: list[str] = []
        for source in sorted(self.engine.store.sources(), key=lambda item: item.id):
            if source.status != "admitted":
                continue
            records = by_source.get(source.id, [])
            if not records:
                if source.id in retryable:
                    continue
                decision = self.engine.hold_unextracted(source.id)
                if decision.summary.startswith("Source held"):
                    held.append(source.id)
                continue
            if any(record.stance is not Stance.NEUTRAL for record in records):
                continue
            decision = self.engine.mark_no_stance(source.id, excerpt_ids=[record.id for record in records])
            if decision.summary.startswith("Source read"):
                no_stance.append(source.id)
        if no_stance or held:
            self.engine.emit(
                "synthesis_accounting",
                no_stance=len(no_stance),
                held_no_excerpt=len(held),
                held_source_ids=held,
                lane=Lane.FLAG.value,
                checkpoint="output",
            )

    def _no_stance_sources(self) -> set[str]:
        """Admitted sources disclosed as NO_STANCE. Their excerpts stay out of the packet."""
        found: set[str] = set()
        for source in self.engine.store.sources():
            if source.status != "admitted":
                continue
            changes = self.engine.store.status_changes(source_id=source.id)
            if changes and changes[-1].reason_code == ReasonCode.NO_STANCE.value:
                found.add(source.id)
        return found

    def _consider_draft(self, draft: SynthesisDraft | None, revision: int) -> tuple[bool, bool]:
        """Return ``(report_written, passed_code_checks)``."""
        if self.plan is None:
            return False, False
        if draft is None:
            self.engine.emit(
                "synthesis_output_rejected",
                revision=revision,
                lane=Lane.FLAG.value,
                checkpoint="output",
            )
            return False, False
        self.engine.emit(
            "synthesis_draft",
            actor="agent",
            revision=revision,
            draft_id=draft.draft_id,
            claim_ids=[sentence.claim_id for sentence in draft.sentences],
            evidence_ids=[
                citation.evidence_id for sentence in draft.sentences for citation in sentence.citations
            ],
            lane=Lane.PASS_AND_LOG.value,
        )
        claim_ids = [str(item) for item in self.plan["claim_ids"]]
        assessment = assess_draft(self.engine, draft, claim_ids)
        self._last_draft_reasons = tuple(assessment.reasons)
        if not assessment.accepted:
            self.engine.emit(
                "draft_rejected",
                revision=revision,
                lane=assessment.lane.value,
                reasons=list(assessment.reasons),
                checkpoint="output",
            )
            return False, False
        verdict = self._review_draft(draft, revision)
        review = self._cycle_reviews[-1] if self._cycle_reviews else {}
        if verdict is None or not verdict.accept:
            self.engine.emit(
                "draft_review",
                revision=revision,
                outcome=DecisionOutcome.CONTINUE.value,
                accept=False,
                verdict=review.get("verdict", "decline"),
                reasons=review.get("reasons", []),
                issues=review.get("issues", []),
                lane=Lane.FLAG.value,
                checkpoint="output",
            )
            return False, True
        self.engine.emit(
            "draft_review",
            revision=revision,
            outcome=DecisionOutcome.CONTINUE.value,
            accept=True,
            verdict=review.get("verdict", "accept"),
            reasons=review.get("reasons", []),
            issues=review.get("issues", []),
            cited=list(verdict.excerpt_ids),
            lane=Lane.PASS_AND_LOG.value,
            checkpoint="output",
        )
        self._release(draft, critic_accepted=True)
        return True, True

    def _review_draft(self, draft: SynthesisDraft, revision: int) -> DraftReviewVerdict | None:
        """Ask the Critic. An uncited or unparsed review is discarded.

        The verdict, its reasons, and its issues are written to the run log
        before that discard. This event is recorded whether or not the
        per-call log is on.
        """
        allowed: list[str] = []
        for sentence in draft.sentences:
            allowed.append(sentence.claim_id)
            allowed.extend(citation.evidence_id for citation in sentence.citations)
        for block in draft.contested:
            allowed.append(block.claim_id)
            allowed.extend(block.evidence_ids)
        text = "\n".join(sentence.text for sentence in draft.sentences)
        self._save()
        verdict = self.critic.review_draft(
            draft.draft_id,
            list(dict.fromkeys(allowed)),
            draft_text=text,
        )
        self._record_critic_verdict(draft.draft_id, revision, verdict)
        if verdict.rejected or verdict.discarded:
            self.engine.emit(
                "critic_rating_discarded",
                draft_id=draft.draft_id,
                lane=Lane.FLAG.value,
                checkpoint="output",
                discarded=verdict.discarded,
                rejected=verdict.rejected,
            )
            return None
        return verdict

    def _record_critic_verdict(self, draft_id: str, revision: int, verdict: DraftReviewVerdict) -> None:
        """Store one Critic draft review and append it to the run log."""
        record = _critic_review_record(revision, draft_id, verdict)
        self.critic_reviews.append(record)
        self._cycle_reviews.append(record)
        lane = Lane.PASS_AND_LOG if record["accept"] else Lane.FLAG
        self.engine.emit(
            "critic_draft_verdict",
            actor="agent",
            revision=record["revision"],
            draft_id=record["draft_id"],
            accept=record["accept"],
            verdict=record["verdict"],
            reasons=record["reasons"],
            issues=record["issues"],
            cited=record["cited"],
            lane=lane.value,
            checkpoint="output",
        )

    def _release(self, draft: SynthesisDraft, *, critic_accepted: bool, human_edited: bool = False) -> None:
        """Write the report from a code-valid draft. ``human_edited`` labels a hand-edited release."""
        if self.plan is None:
            return
        text = render_report(
            question=self.question,
            plan_version=int(self.plan["version"]),
            plan_hash=str(self.plan["content_hash"]),
            draft=draft,
            store=self.engine.store,
            policy=self.policy,
            run_id=run_identifier(self.question),
            critic_accepted=critic_accepted,
            llm_mode=self.llm_mode,
            critic_reasons=() if critic_accepted else critic_reason_lines(self.critic_reviews),
            skipped_queries=dict(self.skipped_queries),
            governance_notes=self._report_notes(),
            human_edited=human_edited,
        )
        (self.run_dir / REPORT_FILENAME).write_text(text, encoding="utf-8")
        self.accepted_draft = draft.model_dump()
        self.draft_candidate = None
        self.critic_accepted = critic_accepted
        self.human_edited = bool(human_edited) and not critic_accepted
        self.report_name = REPORT_FILENAME
        self.phase = Phase.REPORTED
        if not critic_accepted:
            self.carries_finding = False
        handoff = dict(self.handoff or {})
        handoff["ready"] = True
        handoff["report"] = REPORT_FILENAME
        handoff["note"] = REPORT_NOTE
        self.handoff = handoff
        self.engine.emit(
            "report_written",
            carries_finding=self.carries_finding,
            critic_accepted=critic_accepted,
            human_edited=self.human_edited,
            report=REPORT_FILENAME,
            lane=Lane.PASS_AND_LOG.value if critic_accepted else Lane.FLAG.value,
            checkpoint="output",
        )

    def _escalate_draft(self, candidate: SynthesisDraft | None) -> None:
        """Stop the revision loop. The card is the only way forward."""
        self.draft_candidate = None if candidate is None else candidate.model_dump()
        self.phase = Phase.HOLD
        self.carries_finding = False
        handoff = dict(self.handoff or {})
        handoff["ready"] = False
        handoff["note"] = DRAFT_HOLD_NOTE
        self.handoff = handoff
        evidence_ids: list[str] = []
        if candidate is not None:
            evidence_ids = [
                citation.evidence_id for sentence in candidate.sentences for citation in sentence.citations
            ]
        self._open_card(
            Trigger.DRAFT_REVIEW_FAILED,
            mode=CardMode.REVIEW_QUEUE,
            blocking=True,
            uncertainty=f"{DRAFT_HOLD_NOTE} {DRAFT_HOLD_OPTIONS}",
            options=("human_edit", "accept_flagged", "rerun", "end"),
            evidence_ids=tuple(dict.fromkeys(evidence_ids)),
            critic_reviews=tuple(self._cycle_reviews),
        )
        self.engine.emit(
            "draft_review",
            outcome=DecisionOutcome.ESCALATE.value,
            revisions=self.revisions,
            lane=Lane.HOLD_FOR_REVIEW.value,
            checkpoint="output",
        )

    def _packet(self) -> SynthesisPacket:
        """Committed, admitted evidence only. Excluded records stay out."""
        if self.plan is None:
            raise GovernanceError("synthesis needs a plan")
        claims: list[ClaimView] = []
        evidence: list[EvidenceView] = []
        contests: list[ContestView] = []
        no_stance = self._no_stance_sources()
        for raw_id in self.plan["claim_ids"]:
            claim = self.engine.store.get_claim(str(raw_id))
            if claim is None or not claim.grade:
                continue
            codes = tuple(
                dict.fromkeys(
                    change.reason_code
                    for change in self.engine.store.status_changes(claim_id=claim.id)
                    if change.reason_code
                )
            )
            claims.append(
                ClaimView(
                    claim_id=claim.id,
                    text=claim.text,
                    grade=claim.grade,
                    contested=claim.contested,
                    flagged=claim.flagged,
                    carries_finding=claim.carries_finding,
                    reason_codes=codes,
                )
            )
            admitted: list[EvidenceView] = []
            for record in self._evidence_for(claim.id):
                source = self.engine.store.get_source(record.source_id)
                if source is None or source.status != "admitted":
                    continue
                if source.id in no_stance:
                    continue
                view = EvidenceView(
                    evidence_id=record.id,
                    claim_id=record.claim_id,
                    source_id=record.source_id,
                    tier=source.tier or "unset",
                    stance=record.stance.value,
                    locator=record.locator,
                    excerpt=record.excerpt,
                )
                evidence.append(view)
                admitted.append(view)
            # Same rule as the output checkpoint. A human decision alone (such
            # as accepting a Low claim as flagged) is not a contest.
            if claim_needs_contest(self.engine.store, claim.id):
                decision = claim_decision(self.engine.store, claim.id)
                contests.append(
                    ContestView(
                        claim_id=claim.id,
                        support_ids=tuple(
                            item.evidence_id for item in admitted if item.stance == Stance.SUPPORTS.value
                        ),
                        contradict_ids=tuple(
                            item.evidence_id for item in admitted if item.stance == Stance.CONTRADICTS.value
                        ),
                        human_decision=decision,
                    )
                )
        return SynthesisPacket(
            question=self.question,
            plan_version=int(self.plan["version"]),
            plan_hash=str(self.plan["content_hash"]),
            claims=tuple(claims),
            evidence=tuple(evidence),
            contests=tuple(contests),
        )

    def _mark_insufficient(self, grade: GradeResult, *, uncertainty: str | None = None) -> None:
        records = self._evidence_for(grade.claim_id)
        # Supporting excerpts first, then contradicting, then neutral, so the
        # card does not read as if every listed source counted toward the gate.
        order = {Stance.SUPPORTS: 0, Stance.CONTRADICTS: 1, Stance.NEUTRAL: 2}
        records = sorted(records, key=lambda record: (order.get(record.stance, 3), record.id))
        base = uncertainty or (
            "The claim is short of three independent T1 or T2 sources after the follow-up cap."
        )
        self._open_card(
            Trigger.INSUFFICIENT_EVIDENCE,
            mode=CardMode.REVIEW_QUEUE,
            blocking=True,
            claim_id=grade.claim_id,
            grade=grade.grade.value,
            uncertainty=f"{base} {self._sufficiency_breakdown(grade, records)}",
            options=("accept_flagged", "widen", "drop"),
            evidence_ids=tuple(record.id for record in records),
            excerpts=tuple(record.excerpt for record in records),
        )
        self.phase = Phase.HOLD
        self.carries_finding = False
        self.handoff = {"ready": False, "note": "The claim is not sufficient. No finding was written."}

    def _sufficiency_breakdown(self, grade: GradeResult, records: list) -> str:
        """Say what the gate counted, so a card's source list is not misread.

        Only a supporting excerpt from an admitted T1 or T2 source at or above
        the credibility cutoff counts, and sources in one independence group
        count once. Contradicting and neutral excerpts are listed on the card
        for context but never count toward the three-source rule.
        """
        by_stance: dict[Stance, set[str]] = {Stance.SUPPORTS: set(), Stance.CONTRADICTS: set(), Stance.NEUTRAL: set()}
        strong_support: set[str] = set()
        for record in records:
            by_stance.setdefault(record.stance, set()).add(record.source_id)
            if record.stance is not Stance.SUPPORTS:
                continue
            source = self.engine.store.get_source(record.source_id)
            if source is not None and source.status == "admitted" and source.tier in {None, "T1", "T2"}:
                strong_support.add(source.id)
        need = self.policy.sufficiency.min_independent_sources
        return (
            f"Counted toward the gate: {grade.independent_sources} independent supporting T1 or T2 "
            f"source group(s) of {need} needed ({len(strong_support)} admitted T1 or T2 supporting "
            f"source(s) before independence grouping and the credibility cutoff). "
            f"Listed for context and not counted: {len(by_stance[Stance.CONTRADICTS])} contradicting "
            f"and {len(by_stance[Stance.NEUTRAL])} neutral source(s)."
        )

    def _stop_without_finding(self, reason: str, choice: str, claim_id: str | None = None) -> None:
        self._record_human(reason, choice=choice, claim_id=claim_id)
        self.phase = Phase.ESCALATED
        self.carries_finding = False
        self.handoff = {"ready": False, "note": "The run ended without a finding."}
        self.engine.emit(
            "run_ended",
            actor="human",
            choice=choice,
            carries_finding=False,
            lane=Lane.HOLD_FOR_REVIEW.value,
            outcome=DecisionOutcome.ESCALATE.value,
        )

    def _spend(self, name: str) -> bool:
        if self._budget_blocked():
            return False
        self.steps += 1
        self.engine.emit("step", step=self.steps, name=name, lane=Lane.PASS_AND_LOG.value)
        return True

    def _budget_blocked(self) -> bool:
        self.meter.budget = self.policy.budget
        over = self.meter.exceeded()
        if over is not None:
            self._halt(over)
            return True
        outcome = judge_budget(
            sufficient=False,
            steps=self.steps,
            max_steps=self.max_steps,
            policy=self.policy,
            tokens=self.tokens,
        )
        if outcome is not DecisionOutcome.ESCALATE:
            return False
        if self.steps >= self.max_steps:
            self._halt(BudgetExceeded(STEP_CAP, "The run reached its step cap."))
        else:
            self._halt(BudgetExceeded(CALL_CEILING, "The run reached its model-call ceiling."))
        return True

    def _halt(self, exc: BudgetExceeded) -> None:
        """Pause at a budget card. State stays resumable; no finding is written."""
        if self.phase is not Phase.ESCALATED:
            self.resume_phase = self.phase.value
        self.halt_code = exc.code
        if not self._has_open(Trigger.BUDGET_OR_CAP, None):
            uncertainty = BUDGET_NOTE if exc.code in {STEP_CAP, CALL_CEILING} else f"{BUDGET_NOTE} {exc.message}"
            self._open_card(
                Trigger.BUDGET_OR_CAP,
                mode=CardMode.STOP,
                blocking=True,
                uncertainty=uncertainty,
                options=("end", "resume"),
            )
        self.phase = Phase.ESCALATED
        self.carries_finding = False
        self.handoff = {"ready": False, "note": BUDGET_NOTE, "halt_code": exc.code, "message": exc.message}
        fields: dict[str, object] = {}
        if exc.code not in {STEP_CAP, CALL_CEILING}:
            # Cost is deterministic for the same usage. Elapsed time is not, so
            # the event names the ceiling, not the seconds measured.
            fields["cost_usd"] = round(self.meter.cost_usd, 4)
            fields["cost_ceiling_usd"] = self.meter.cost_ceiling()
            fields["wall_clock_ceiling_seconds"] = self.meter.clock_ceiling()
        self.engine.emit(
            "budget_escalated",
            outcome=DecisionOutcome.ESCALATE.value,
            halt_code=exc.code,
            steps=self.steps,
            tokens=self.tokens,
            carries_finding=False,
            lane=Lane.BLOCK_OR_STOP.value,
            **fields,
        )

    def _grade_all(self) -> list[GradeResult]:
        if self.plan is None:
            return []
        return [self.engine.grade_claim(str(claim_id)) for claim_id in self.plan["claim_ids"]]

    def _plan_queries(self) -> list[AdapterQuery]:
        if self.plan is None:
            return []
        draft = self.plan["draft"]
        assert isinstance(draft, dict)
        return [AdapterQuery.model_validate(item) for item in draft["queries"]]

    def _frozen(self) -> FrozenPlan:
        if self.plan is None:
            raise GovernanceError("There is no frozen plan")
        draft = self.plan["draft"]
        assert isinstance(draft, dict)
        queries = tuple(str(item["query"]) for item in draft["queries"])
        return FrozenPlan(
            plan_id=str(draft["plan_id"]),
            queries=queries,
            scope=str(self.plan["scope"]),
            score=float(self.plan["score"]),
            version=int(self.plan["version"]),
            approved=bool(self.plan["approved"]),
            depth=int(self.plan["depth"]),
            change_reason=str(self.plan["change_reason"]),
        )

    def _load_bearing(self) -> list[str]:
        found: list[str] = []
        for source in self.engine.store.sources():
            if source.status != "admitted" or source.tier not in {"T1", "T2"}:
                continue
            if self._excerpt_ids(source.id):
                found.append(source.id)
        return sorted(found)

    def _excerpt_ids(self, source_id: str) -> list[str]:
        return sorted(
            record.id
            for record in self.engine.store.evidence()
            if record.source_id == source_id and record.committed and not record.branch_pruned
        )

    def _evidence_for(self, claim_id: str):
        records = [
            record
            for record in self.engine.store.evidence_for_claim(claim_id)
            if record.committed and not record.branch_pruned
        ]
        return sorted(records, key=lambda record: record.id)

    def _pairs(self, claim_id: str) -> list[tuple[str, str]]:
        records = self._evidence_for(claim_id)
        supports = [record.id for record in records if record.stance is Stance.SUPPORTS]
        contradicts = [record.id for record in records if record.stance is Stance.CONTRADICTS]
        return [(left, right) for left in supports for right in contradicts]

    def _split_pairs(self, claim_id: str) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
        mechanical: list[tuple[str, str]] = []
        substantive: list[tuple[str, str]] = []
        for left, right in self._pairs(claim_id):
            if self._pair_excluded(left, right):
                continue
            if self._is_mechanical(left, right):
                mechanical.append((left, right))
            else:
                substantive.append((left, right))
        return mechanical, substantive

    def _is_mechanical(self, left: str, right: str) -> bool:
        return self.engine.mechanical_conflict(self._source_of(left), self._source_of(right)) is not None

    def _pair_excluded(self, left: str, right: str) -> bool:
        return self._source_of(left).status == "excluded" or self._source_of(right).status == "excluded"

    def _resolved_contradicting_sources(self, claim_id: str) -> set[str]:
        """Sources that already contradicted a claim the researcher settled.

        A later support against one of these sources is the same conflict.
        Only a contradicting source that is not in this set can open a new card.
        """
        found: set[str] = set()
        evidence_ids: list[str] = []
        for item in self.engine.store.contradictions(claim_id):
            if item.resolved:
                evidence_ids.extend((item.evidence_a_id, item.evidence_b_id))
        for card in self.cards:
            if card.status != "resolved" or card.trigger != Trigger.GENUINE_CONTRADICTION.value:
                continue
            if card.claim_id == claim_id:
                evidence_ids.extend(card.evidence_ids)
        for evidence_id in evidence_ids:
            record = self.engine.store.get_evidence(evidence_id)
            if record is not None and record.stance is Stance.CONTRADICTS:
                found.add(record.source_id)
        return found

    def _resolved_source_pairs(self, claim_id: str) -> set[frozenset[str]]:
        """Source pairs already settled for ``claim_id``."""
        found: set[frozenset[str]] = set()
        for item in self.engine.store.contradictions(claim_id):
            if not item.resolved:
                continue
            pair = self._source_pair(item.evidence_a_id, item.evidence_b_id)
            if pair is not None:
                found.add(pair)
        for card in self.cards:
            if card.status != "resolved" or card.trigger != Trigger.GENUINE_CONTRADICTION.value:
                continue
            if card.claim_id != claim_id or len(card.evidence_ids) < 2:
                continue
            pair = self._source_pair(card.evidence_ids[0], card.evidence_ids[1])
            if pair is not None:
                found.add(pair)
        return found

    def _open_conflict_pairs(self, claim_id: str) -> set[frozenset[str]]:
        found: set[frozenset[str]] = set()
        for card in self.cards:
            if card.status != "open" or card.trigger != Trigger.GENUINE_CONTRADICTION.value:
                continue
            if card.claim_id != claim_id or len(card.evidence_ids) < 2:
                continue
            pair = self._source_pair(card.evidence_ids[0], card.evidence_ids[1])
            if pair is not None:
                found.add(pair)
        return found

    def _source_pair(self, left: str, right: str) -> frozenset[str] | None:
        try:
            return frozenset({self._source_of(left).id, self._source_of(right).id})
        except GovernanceError:
            return None

    def _prior_decision(self, claim_id: str) -> str | None:
        note = ""
        for card in self.cards:
            if card.trigger != Trigger.GENUINE_CONTRADICTION.value or card.claim_id != claim_id:
                continue
            if card.status == "resolved" and card.reason and card.reason.strip():
                note = card.reason.strip()
        if note:
            return note
        for item in self.engine.store.contradictions(claim_id):
            if item.resolved and item.resolution_note.strip():
                note = item.resolution_note.strip()
        return note or None

    def _continue(self) -> None:
        """Keep routing after a resume. Stop when a blocking card is open."""
        if self._halt_if_stopped() or self._blocking_open():
            return
        if self.phase is Phase.REPORTED:
            return
        if self.plan is None:
            if self.question:
                self._plan()
            return
        if not self.plan.get("approved"):
            self.phase = Phase.AWAIT_APPROVAL
            return
        if self.phase is Phase.READY_FOR_SYNTHESIS:
            self._synthesize()
            return
        if self.phase is Phase.ESCALATED:
            return
        self.phase = Phase.HOLD
        self._advance()

    def _reconcile(self) -> None:
        """Catch state up to the event log and the store."""
        events = read_events(self.run_dir / _EVENTS)
        by_card: dict[str, dict[str, object]] = {}
        latest_ts = ""
        for event in events:
            stamp = event.get("ts")
            if isinstance(stamp, str) and stamp:
                latest_ts = stamp
            if event.get("event") == "researcher_decision" and event.get("card_id"):
                by_card[str(event["card_id"])] = event
        for card in self.cards:
            recorded = by_card.get(card.id)
            if recorded and card.status == "open":
                card.status = "resolved"
                if recorded.get("choice"):
                    card.choice = str(recorded["choice"])
                if recorded.get("reason"):
                    card.reason = str(recorded["reason"])
        self._reconcile_resolved_conflicts()
        self._release_provider_failures(events)
        self.id_source.advance_to(self._highest_issued_id(events))
        if latest_ts:
            self.clock.jump_past(latest_ts)

    def _reconcile_resolved_conflicts(self) -> None:
        for card in self.cards:
            if card.status != "open" or card.trigger != Trigger.GENUINE_CONTRADICTION.value:
                continue
            if not card.claim_id or len(card.evidence_ids) < 2:
                continue
            pair = self._source_pair(card.evidence_ids[0], card.evidence_ids[1])
            if pair is None or pair not in self._resolved_source_pairs(card.claim_id):
                continue
            card.status = "resolved"
            card.choice = card.choice or "record_decision"
            if not card.reason:
                card.reason = self._prior_decision(card.claim_id) or "Recorded decision"

    def _release_provider_failures(self, events: list[dict[str, object]]) -> None:
        """Un-mark pairs whose extractor call failed at the provider."""
        succeeded: set[str] = set()
        failed: set[str] = set()
        for event in events:
            name = event.get("event")
            source_id = event.get("source_id")
            claim_id = event.get("claim_id")
            if not isinstance(source_id, str) or not isinstance(claim_id, str):
                continue
            pair = f"{claim_id}\t{source_id}"
            if name == "extractor_proposal":
                succeeded.add(pair)
            elif name == "extractor_call_failed":
                failed.add(pair)
            elif name == "extractor_output_rejected" and is_provider_failure(str(event.get("error", ""))):
                failed.add(pair)
        for pair in failed - succeeded:
            source_id = pair.split("\t", 1)[1]
            source = self.engine.store.get_source(source_id)
            if source is None or source.status != "admitted":
                continue
            self.retryable_pairs.add(pair)
            self.extracted_pairs.discard(pair)
            self.extracted.discard(source_id)

    def _highest_issued_id(self, events: list[dict[str, object]]) -> int:
        best = self.id_source.issued

        def consider(value: object) -> None:
            nonlocal best
            if isinstance(value, str):
                number = _seq_number(value)
                if number is not None and number > best:
                    best = number
            elif isinstance(value, dict):
                for item in value.values():
                    consider(item)
            elif isinstance(value, list):
                for item in value:
                    consider(item)

        for event in events:
            consider(event)
        for card in self.cards:
            consider(card.to_dict())
        store = self.engine.store
        for row in (
            *store.sources(),
            *store.claims(),
            *store.evidence(),
            *store.contradictions(),
            *store.decisions(),
            *store.status_changes(),
            *store.searches(),
        ):
            consider(row.id)
        return best

    def _decision_event_logged(self, card_id: str) -> bool:
        for event in read_events(self.run_dir / _EVENTS):
            if event.get("event") == "researcher_decision" and str(event.get("card_id")) == card_id:
                return True
        return False

    def _fetch_abstract(self, source: Source) -> str:
        if self.abstract_fetcher is not None:
            try:
                fetched = self.abstract_fetcher(source)
            except (OSError, ValueError, TypeError):
                return ""
            return fetched.strip() if isinstance(fetched, str) else ""
        return fetch_abstract_from_adapters(source, self.adapters)

    def _ensure_text(self, source: Source) -> str:
        current = self.texts.get(source.id, "")
        if current.strip():
            return current
        fetched = self._fetch_abstract(source)
        if not fetched.strip():
            return current
        self.texts[source.id] = fetched
        self.engine.emit("abstract_fetched", source_id=source.id, lane=Lane.PASS_AND_LOG.value)
        return fetched

    def _resolve_unverifiable(self, source: Source) -> Source:
        resolved = self._lookup_work(source)
        if resolved is None or not resolved.usable():
            return source
        if resolved.abstract.strip() and not self.texts.get(source.id, "").strip():
            self.texts[source.id] = resolved.abstract.strip()
            self.engine.emit("abstract_fetched", source_id=source.id, lane=Lane.PASS_AND_LOG.value)
        updated = self.engine.apply_work_resolution(
            source.id,
            doi=resolved.doi,
            openalex_id=resolved.openalex_id,
            arxiv_id=resolved.arxiv_id,
            acl_id=resolved.acl_id,
            author=resolved.author,
            published_at=resolved.published_at,
            url=resolved.url,
        )
        self.engine.emit(
            "identifier_resolved",
            source_id=source.id,
            doi=updated.doi,
            work_id=updated.work_id,
            status=updated.status,
            lane=Lane.PASS_AND_LOG.value,
        )
        return updated

    def _lookup_work(self, source: Source) -> ResolvedWork | None:
        if self.work_resolver is not None:
            try:
                return self.work_resolver(source)
            except (OSError, ValueError, TypeError):
                return None
        return lookup_from_adapters(source, self.adapters)

    def _source_of(self, evidence_id: str) -> Source:
        record = self.engine.store.get_evidence(evidence_id)
        if record is None:
            raise GovernanceError(f"unknown evidence {evidence_id}")
        source = self.engine.store.get_source(record.source_id)
        if source is None:
            raise GovernanceError(f"unknown source for evidence {evidence_id}")
        return source

    def _excerpts(self, evidence_ids: tuple[str, ...]) -> tuple[str, ...]:
        excerpts: list[str] = []
        for evidence_id in evidence_ids:
            record = self.engine.store.get_evidence(evidence_id)
            if record is not None:
                excerpts.append(record.excerpt)
        return tuple(excerpts)

    def _claim_for_source(self, source_id: str) -> str | None:
        if self.plan is None:
            return None
        for claim_id in self.plan["claim_ids"]:
            for record in self._evidence_for(str(claim_id)):
                if record.source_id == source_id:
                    return str(claim_id)
        return None

    def _open_card(
        self,
        trigger: Trigger,
        *,
        mode: CardMode,
        blocking: bool,
        uncertainty: str,
        options: tuple[str, ...],
        claim_id: str | None = None,
        grade: str | None = None,
        evidence_ids: tuple[str, ...] = (),
        excerpts: tuple[str, ...] = (),
        source_id: str | None = None,
        brief: dict[str, object] | None = None,
        critic_reviews: tuple[dict[str, object], ...] = (),
        uncovered_question_parts: tuple[str, ...] = (),
        prior_decision: str | None = None,
    ) -> DecisionCard:
        card = DecisionCard(
            id=self.engine.ids(),
            trigger=trigger.value,
            mode=mode.value,
            uncertainty=uncertainty,
            options=options,
            claim_id=claim_id,
            grade=grade,
            evidence_ids=evidence_ids,
            excerpts=excerpts,
            source_id=source_id,
            brief=brief,
            critic_reviews=critic_reviews,
            blocking=blocking,
            uncovered_question_parts=uncovered_question_parts,
            prior_decision=prior_decision,
        )
        self.cards.append(card)
        lane = _card_lane(card)
        fields: dict[str, object] = {
            "card_id": card.id,
            "trigger": card.trigger,
            "mode": card.mode,
            "blocking": card.blocking,
            "claim_id": claim_id,
            "source_id": source_id,
            "lane": lane,
        }
        if critic_reviews:
            fields["critic_reviews"] = [dict(item) for item in critic_reviews]
        if uncovered_question_parts:
            fields["uncovered_question_parts"] = list(uncovered_question_parts)
        self.engine.emit("decision_card", **fields)
        return card

    def _card_by_id(self, card_id: str) -> DecisionCard | None:
        for card in self.cards:
            if card.id == card_id:
                return card
        return None

    def _open_card_by_id(self, card_id: str) -> DecisionCard:
        for card in self.cards:
            if card.id == card_id and card.status == "open":
                return card
        raise GovernanceError(f"No open decision card {card_id}")

    def _resolve_trigger(self, trigger: Trigger, choice: str, reason: str) -> None:
        for card in self.cards:
            if card.trigger == trigger.value and card.status == "open":
                card.status = "resolved"
                card.choice = choice
                card.reason = reason

    def _has_open(self, trigger: Trigger, claim_id: str | None) -> bool:
        for card in self.cards:
            if card.status != "open" or card.trigger != trigger.value:
                continue
            if claim_id is None or card.claim_id == claim_id:
                return True
        return False

    def _blocking_open(self, trigger: Trigger | None = None) -> bool:
        for card in self.cards:
            if card.status != "open" or not card.blocking:
                continue
            if trigger is None or card.trigger == trigger.value:
                return True
        return False

    def _record_human(self, reason: str, *, choice: str, claim_id: str | None) -> None:
        self.engine.store.add_decision(
            Decision(
                description=reason,
                made_by="human",
                rationale=reason,
                claim_id=claim_id,
                id=self.engine.ids(),
                created_at=self.engine.clock.now(),
            )
        )
        self.engine.emit(
            "researcher_decision",
            actor="human",
            choice=choice,
            reason=reason,
            claim_id=claim_id,
            lane=Lane.PASS_AND_LOG.value,
        )

    def _logged_envelope_rounds(self) -> int:
        """Follow-up events logged under the active envelope, for older runs."""
        if self.envelope is None:
            return 0
        path = self.run_dir / _EVENTS
        if not path.is_file():
            return 0
        envelope_hash = self.envelope.get("content_hash")
        return sum(
            1
            for event in read_events(path)
            if event.get("event") == "follow_up" and event.get("envelope_hash") == envelope_hash
        )

    def _note_follow_up_baseline(self) -> None:
        """Start the envelope spend clock at the first follow-up, not at approval.

        Extraction of the originally approved plan is not follow-up spend.
        """
        if self.envelope is None or self.envelope.get("follow_up_cost_usd") is not None:
            return
        self.envelope["follow_up_cost_usd"] = self.meter.cost_usd

    def _follow_up_spend(self) -> float:
        """Estimated model spend inside follow-up rounds (see ``envelope_spend``)."""
        if self.envelope is None:
            return 0.0
        return envelope_spend(self.envelope, cost_usd=self.meter.cost_usd)

    def _open_envelope_window(self) -> None:
        """Charge the coming round to the envelope and arm the meter at its cap.

        The meter refuses any model call once spend reaches what is left of
        the envelope, so a round stops at the boundary instead of finishing
        and overshooting (one run read $1.57, then $1.82, against $1.50). Calls
        already running in parallel still finish, so the overshoot is at most
        one batch of in-flight calls (``extraction.max_concurrency``).
        """
        if self.envelope is None:
            return
        if self.envelope.get("follow_up_spent_usd") is None:
            # A run saved before this field existed starts from its old reading.
            self.envelope["follow_up_spent_usd"] = round(self._follow_up_spend(), 6)
        remaining = float(self.envelope["budget_usd"]) - float(self.envelope["follow_up_spent_usd"])
        self.envelope["follow_up_window_start_usd"] = self.meter.cost_usd
        self.meter.envelope_ceiling_usd = self.meter.cost_usd + max(0.0, remaining)

    def _close_envelope_window(self) -> None:
        """Book the round's spend and disarm the meter. Safe to call twice."""
        self.meter.envelope_ceiling_usd = None
        if self.envelope is None:
            return
        start = self.envelope.get("follow_up_window_start_usd")
        if start is None:
            return
        spent = float(self.envelope.get("follow_up_spent_usd") or 0.0)
        spent += max(0.0, self.meter.cost_usd - float(start))
        self.envelope["follow_up_spent_usd"] = round(spent, 6)
        self.envelope["follow_up_window_start_usd"] = None

    def _stop_at_envelope_boundary(self, claim_id: str) -> None:
        """A round hit the envelope cap mid-way. Hold what it did not read.

        Replies the round already paid for were written by ``_extract`` (see
        ``_keep_paid_results``), so a source that was read keeps its evidence.
        Sources the round admitted but did not extract are held as pending
        ``UNVERIFIABLE`` (``not_extracted_envelope_budget``) so they are
        visible in the report and are not extracted later outside the
        envelope. Then the run holds on the usual spend card.
        """
        for source in self._fresh_sources():
            self.extracted.add(source.id)
            if self._source_was_modeled(source.id):
                # Paid-for extractions from the cut-off round are kept. The
                # source is not held; synthesis accounting handles a source
                # whose replies were all rejected.
                continue
            current = self.engine.store.get_source(source.id)
            if current is None or current.status != "admitted":
                continue
            self.engine.hold_unextracted(source.id, note="not_extracted_envelope_budget")
        self._pause_follow_up_budget(claim_id)

    def _follow_up_over_budget(self) -> bool:
        """True when an active envelope's follow-up budget is already spent."""
        if self.envelope is None:
            return False
        return self._follow_up_spend() >= float(self.envelope["budget_usd"])

    def _pause_follow_up_budget(self, claim_id: str) -> None:
        """Stop an in-scope follow-up that would pass the envelope spend cap."""
        if self.envelope is not None:
            self.engine.emit(
                "envelope_refused",
                actor="code",
                code="budget",
                envelope_hash=self.envelope["content_hash"],
                claim_id=claim_id,
                lane=Lane.HOLD_FOR_REVIEW.value,
            )
        grade = next((item for item in self._grade_all() if item.claim_id == claim_id), None)
        if grade is None:
            raise GovernanceError("follow-up budget stop needs a graded claim")
        self._mark_insufficient(grade, uncertainty=DETAIL_SPEND_HOLD)

    def _read_stop_request(self) -> str | None:
        path = self.run_dir / _STOP_REQUEST
        if not path.is_file():
            return None
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise GovernanceError("stop-request.json must be a JSON object")
        reason = raw.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise GovernanceError("stop-request.json needs a reason")
        return reason.strip()

    def _write_stop_request(self, reason: str) -> None:
        payload = {"reason": reason.strip()}
        (self.run_dir / _STOP_REQUEST).write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    def _halt_if_stopped(self) -> bool:
        """Honor a stop request before the next follow-up, approval, or draft."""
        if self.stopped or self.phase is Phase.REPORTED:
            return self.stopped
        reason = self._read_stop_request()
        if reason is None:
            return False
        if not any(item.get("op") == "stop" for item in self.actions):
            self.actions.append({"op": "stop", "reason": reason})
        self._finish_stop(reason)
        return True

    def _finish_stop(self, reason: str) -> None:
        if self.stopped:
            return
        self.stopped = True
        self._stop_without_finding(reason, "stop")
        self.handoff = {"ready": False, "note": _STOP_NOTE}
        self.engine.emit(
            "run_stopped",
            actor="human",
            reason=reason,
            carries_finding=False,
            lane=Lane.HOLD_FOR_REVIEW.value,
            outcome=DecisionOutcome.ESCALATE.value,
        )

    def _require_open(self) -> None:
        if self.stopped:
            raise GovernanceError("The run is stopped")

    def _require_human(self, made_by: str) -> None:
        if made_by != "human":
            raise GovernanceError("Only the human researcher can approve a plan or resolve a hold")

    def _require_reason(self, reason: str) -> None:
        if not reason.strip():
            raise GovernanceError("a researcher decision requires a reason")

    def _require_choice_args(
        self,
        card: DecisionCard,
        choice: str,
        *,
        scope: str | None,
        tier: str | None,
    ) -> None:
        if choice in {"edit", "widen"} and card.trigger != Trigger.DRAFT_REVIEW_FAILED.value:
            if not scope:
                raise GovernanceError("editing a plan requires a scope")
            if self.plan is not None and not scopes_materially_differ(str(self.plan["scope"]), scope):
                raise GovernanceError("A plan change requires a different scope or different queries")
        if choice == "reverse" and (tier is None or card.source_id is None):
            raise GovernanceError("reversing a tier requires the source and the tier to set")

    def _query_key(self, item: AdapterQuery) -> str:
        return f"{item.adapter}\t{item.query}"

    def _emit_adapter_failures(self) -> None:
        """Log each adapter that failed to load. The reason has no address."""
        for failure in self.adapter_failures:
            self.engine.emit(
                "adapter_unavailable",
                adapter=failure.name,
                reason=failure.reason,
                lane=Lane.FLAG.value,
            )

    def _skip_reason(self, name: str) -> str:
        for failure in self.adapter_failures:
            if failure.name == name:
                return failure.reason
        return f"{name} is not configured"

    def _missing_planned_adapters(self) -> list[tuple[str, str]]:
        loaded = {adapter.name for adapter in self.adapters}
        missing: list[tuple[str, str]] = []
        seen: set[str] = set()
        for item in self._plan_queries():
            if item.adapter in loaded or item.adapter in seen:
                continue
            seen.add(item.adapter)
            missing.append((item.adapter, self._skip_reason(item.adapter)))
        return missing

    def _missing_adapter_fields(self) -> dict[str, object]:
        names = [name for name, _reason in self._missing_planned_adapters()]
        if not names:
            return {}
        return {"missing_adapters": names}

    def _direct_answer(self) -> DirectAnswer | None:
        """Deterministic check that some key claim answers the question."""
        if self.plan is None:
            return None
        draft = self.plan.get("draft")
        claims = draft.get("key_claims", []) if isinstance(draft, dict) else []
        if not isinstance(claims, list):
            return None
        return assess_direct_answer(self.question, [str(item) for item in claims])

    def _approval_uncertainty(self, base: str) -> str:
        text = base + uncovered_card_sentence(self._uncovered_parts())
        direct = self._direct_answer()
        if direct is not None:
            if not direct.answered:
                self.engine.emit(
                    "plan_check",
                    check="direct_answer",
                    answered=False,
                    best_claim_index=direct.best_index,
                    best_coverage=direct.best_coverage,
                    side_framed=list(direct.side_framed),
                    lane=Lane.FLAG.value,
                )
            text += direct_answer_card_sentence(direct)
        missing = self._missing_planned_adapters()
        if not missing:
            return text
        detail = "; ".join(f"{name} ({reason})" for name, reason in missing)
        warning = (
            f" Warning: this plan names a source that is not configured: {detail}. "
            "Queries for that source cannot run and are not marked completed."
        )
        if self.policy.retrieval.missing_adapter == "block":
            warning += " Approval is blocked until that source is configured. Reject the plan to stop."
        return text + warning

    def _require_configured_sources(self) -> None:
        """Refuse approval when policy says a missing planned adapter blocks the run."""
        if self.policy.retrieval.missing_adapter != "block":
            return
        missing = self._missing_planned_adapters()
        if not missing:
            return
        detail = "; ".join(f"{name}: {reason}" for name, reason in missing)
        raise GovernanceError(
            "The plan cannot be approved because a source adapter is not configured. "
            f"{detail}. Configure the adapter and approve again, or reject the plan."
        )

    def _emit_plan_approved(self, reason: str) -> None:
        if self.plan is None:
            return
        self.engine.emit(
            "plan_approved",
            actor="human",
            approver="human",
            version=self.plan["version"],
            content_hash=self.plan["content_hash"],
            reason=reason,
            lane=Lane.PASS_AND_LOG.value,
            **self._missing_adapter_fields(),
        )

    def _save(self) -> None:
        payload = {
            "phase": self.phase.value,
            "question": self.question,
            "steps": self.steps,
            "max_steps": self.max_steps,
            "step_grant": self.step_grant,
            "tokens": self.tokens,
            "plan": self.plan,
            "cards": [card.to_dict() for card in self.cards],
            "actions": self.actions,
            "handoff": self.handoff,
            "carries_finding": self.carries_finding,
            "completed_queries": sorted(self.completed_queries),
            "skipped_queries": {key: self.skipped_queries[key] for key in sorted(self.skipped_queries)},
            "unavailable_adapters": {item.name: item.reason for item in self.adapter_failures},
            "extracted": sorted(self.extracted),
            "texts": self.texts,
            "follow_up_rounds": self.follow_up_rounds,
            "revisions": self.revisions,
            "accepted_draft": self.accepted_draft,
            "draft_candidate": self.draft_candidate,
            "critic_accepted": self.critic_accepted,
            "human_edited": self.human_edited,
            "critic_reviews": self.critic_reviews,
            "report": self.report_name,
            "call_log": self.call_log_mode,
            "llm_mode": self.llm_mode,
            "clock": self.clock.pending(),
            "id_counter": self.id_source.issued,
            "fixtures": self.fixtures_path,
            "scripts": self.scripts_path,
            "policy": self.policy_path,
            "meter": self.meter.to_dict(),
            "halt_code": self.halt_code,
            "resume_phase": self.resume_phase,
            "extracted_pairs": sorted(self.extracted_pairs),
            "model_pairs": sorted(self.model_pairs),
            "retryable_pairs": sorted(self.retryable_pairs),
            "envelope": self.envelope,
            "stopped": self.stopped,
        }
        if not self.stopped and self.phase is not Phase.REPORTED and self._halt_if_stopped():
            # The stop consumed ids and clock ticks after the payload was copied.
            payload["phase"] = self.phase.value
            payload["handoff"] = self.handoff
            payload["carries_finding"] = self.carries_finding
            payload["actions"] = self.actions
            payload["cards"] = [card.to_dict() for card in self.cards]
            payload["stopped"] = self.stopped
            payload["envelope"] = self.envelope
            payload["id_counter"] = self.id_source.issued
            payload["clock"] = self.clock.pending()
        (self.run_dir / _STATE).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def _restore(self, raw: dict[str, object]) -> None:
        self.phase = Phase(str(raw["phase"]))
        self.question = str(raw.get("question", ""))
        self.steps = int(raw["steps"])
        self.max_steps = int(raw["max_steps"])
        self.step_grant = int(raw["step_grant"])
        self.token_box[0] = int(raw.get("tokens", 0))
        plan = raw.get("plan")
        self.plan = plan if isinstance(plan, dict) else None
        cards = raw.get("cards", [])
        self.cards = [DecisionCard.from_dict(item) for item in cards] if isinstance(cards, list) else []
        actions = raw.get("actions", [])
        self.actions = [item for item in actions if isinstance(item, dict)] if isinstance(actions, list) else []
        handoff = raw.get("handoff")
        self.handoff = handoff if isinstance(handoff, dict) else None
        self.carries_finding = bool(raw.get("carries_finding", False))
        self.completed_queries = set(str(item) for item in raw.get("completed_queries", []))  # type: ignore[union-attr]
        skipped = raw.get("skipped_queries", {})
        self.skipped_queries = (
            {str(key): str(value) for key, value in skipped.items()} if isinstance(skipped, dict) else {}
        )
        self.extracted = set(str(item) for item in raw.get("extracted", []))  # type: ignore[union-attr]
        texts = raw.get("texts", {})
        self.texts = {str(key): str(value) for key, value in texts.items()} if isinstance(texts, dict) else {}
        rounds = raw.get("follow_up_rounds", {})
        self.follow_up_rounds = (
            {str(key): int(value) for key, value in rounds.items()} if isinstance(rounds, dict) else {}
        )
        self.revisions = int(raw.get("revisions", 0))
        accepted = raw.get("accepted_draft")
        self.accepted_draft = accepted if isinstance(accepted, dict) else None
        candidate = raw.get("draft_candidate")
        self.draft_candidate = candidate if isinstance(candidate, dict) else None
        self.critic_accepted = bool(raw.get("critic_accepted", False))
        self.human_edited = bool(raw.get("human_edited", False))
        reviews = raw.get("critic_reviews", [])
        self.critic_reviews = [item for item in reviews if isinstance(item, dict)] if isinstance(reviews, list) else []
        self.report_name = _optional(raw.get("report"))
        stored_mode = raw.get("llm_mode")
        self.llm_mode = str(stored_mode) if stored_mode in {"mock", "live"} else llm_mode()
        self.fixtures_path = _optional(raw.get("fixtures"))
        self.scripts_path = _optional(raw.get("scripts"))
        self.policy_path = _optional(raw.get("policy"))
        self.meter.restore(raw.get("meter"))
        self.halt_code = _optional(raw.get("halt_code"))
        self.resume_phase = _optional(raw.get("resume_phase"))
        pairs = raw.get("extracted_pairs", [])
        self.extracted_pairs = set(str(item) for item in pairs) if isinstance(pairs, list) else set()
        modeled = raw.get("model_pairs", [])
        self.model_pairs = set(str(item) for item in modeled) if isinstance(modeled, list) else set()
        retryable = raw.get("retryable_pairs", [])
        self.retryable_pairs = set(str(item) for item in retryable) if isinstance(retryable, list) else set()
        envelope = raw.get("envelope")
        self.envelope = envelope if isinstance(envelope, dict) else None
        if self.envelope is not None and self.envelope.get("follow_up_rounds_run") is None:
            # A run saved before the counter existed: count the logged rounds
            # that ran under this envelope.
            self.envelope["follow_up_rounds_run"] = self._logged_envelope_rounds()
        self.stopped = bool(raw.get("stopped", False))


def open_session(
    run_dir: str | Path,
    *,
    researcher_client: LLMClient,
    critic_client: LLMClient,
    extractor_client: LLMClient,
    synthesizer_client: LLMClient | None = None,
    adapters: list[SourceAdapter] | None = None,
    adapter_failures: tuple[AdapterFailure, ...] | None = None,
    policy: Policy | None = None,
    max_steps: int = 20,
    fixtures_path: str | None = None,
    scripts_path: str | None = None,
    policy_path: str | None = None,
    call_log: str | None = None,
) -> ShurikenController:
    """Open an existing run directory, or create one.

    ``synthesizer_client`` defaults to the Researcher client. Tests that share
    one mock pass it once. ``call_log`` overrides ``[run_log].call_log`` for
    this command. On resume, omitting it keeps the mode stored with the run.
    """
    directory = Path(run_dir)
    rules = policy or load_policy()
    writer = synthesizer_client or researcher_client
    if (directory / _STATE).is_file():
        return _load_session(
            directory,
            researcher_client=researcher_client,
            critic_client=critic_client,
            extractor_client=extractor_client,
            synthesizer_client=writer,
            adapters=list(adapters or []),
            adapter_failures=tuple(adapter_failures or ()),
            policy=rules,
            call_log=call_log,
        )
    return _new_session(
        directory,
        researcher_client=researcher_client,
        critic_client=critic_client,
        extractor_client=extractor_client,
        synthesizer_client=writer,
        adapters=list(adapters or []),
        adapter_failures=tuple(adapter_failures or ()),
        policy=rules,
        max_steps=max_steps,
        fixtures_path=fixtures_path,
        scripts_path=scripts_path,
        policy_path=policy_path,
        call_log=call_log,
    )


def replay_run(
    source: str | Path,
    dest: str | Path,
    *,
    researcher_client: LLMClient,
    critic_client: LLMClient,
    extractor_client: LLMClient,
    adapters: list[SourceAdapter],
    synthesizer_client: LLMClient | None = None,
    policy: Policy | None = None,
    adapter_failures: tuple[AdapterFailure, ...] | None = None,
) -> bool:
    """Re-execute ``source`` into ``dest`` and compare the governance projection."""
    source_dir = Path(source)
    raw = json.loads((source_dir / _STATE).read_text(encoding="utf-8"))
    rules = policy or load_policy()
    stored_log = raw.get("call_log")
    session = _new_session(
        Path(dest),
        researcher_client=researcher_client,
        critic_client=critic_client,
        extractor_client=extractor_client,
        synthesizer_client=synthesizer_client or researcher_client,
        adapters=adapters,
        adapter_failures=tuple(adapter_failures or ()),
        policy=rules,
        max_steps=int(raw["step_grant"]),
        fixtures_path=_optional(raw.get("fixtures")),
        scripts_path=_optional(raw.get("scripts")),
        policy_path=_optional(raw.get("policy")),
        call_log=stored_log if isinstance(stored_log, str) else None,
    )
    session.start(str(raw.get("question", "")))
    for action in raw.get("actions", []):
        if not isinstance(action, dict):
            continue
        if action.get("op") == "approve":
            # A run recorded before envelopes existed has no keys. That is off,
            # not "read today's policy", so a later policy edit cannot change it.
            session.approve(
                str(action["reason"]),
                allow_follow_ups=_recorded_int(action, "allow_follow_ups"),
                follow_up_budget=_recorded_float(action, "follow_up_budget"),
            )
        elif action.get("op") == "decide":
            edit_mode = None
            if action.get("edit_mode") is not None:
                edit_mode = str(action["edit_mode"])
            elif action.get("choice") == "edit" and action.get("scope") and "edit_mode" not in action:
                # A plan edit recorded before replanning only replaced the scope text.
                edit_mode = "text"
            session.decide(
                str(action["card"]),
                str(action["choice"]),
                str(action["reason"]),
                scope=_optional(action.get("scope")),
                tier=_optional(action.get("tier")),
                allow_follow_ups=_recorded_int(action, "allow_follow_ups")
                if "allow_follow_ups" in action
                else None,
                follow_up_budget=_recorded_float(action, "follow_up_budget")
                if "follow_up_budget" in action
                else None,
                edit_mode=edit_mode,
                draft=action.get("draft") if isinstance(action.get("draft"), dict) else None,
            )
        elif action.get("op") == "stop":
            session.stop(str(action["reason"]))
    original_store = EvidenceStore(source_dir / _STORE)
    try:
        original = project_run(original_store, read_events(source_dir / _EVENTS))
    finally:
        original_store.close()
    return original == session.projection()


def _new_session(
    directory: Path,
    *,
    researcher_client: LLMClient,
    critic_client: LLMClient,
    extractor_client: LLMClient,
    synthesizer_client: LLMClient,
    adapters: list[SourceAdapter],
    adapter_failures: tuple[AdapterFailure, ...],
    policy: Policy,
    max_steps: int,
    fixtures_path: str | None,
    scripts_path: str | None,
    policy_path: str | None,
    call_log: str | None = None,
) -> ShurikenController:
    if (directory / _STATE).exists():
        raise GovernanceError("A run already exists in this directory")
    directory.mkdir(parents=True, exist_ok=True)
    clock = _SessionClock(ORIGIN, skip_first=False)
    ids = SequenceIds()
    token_box = [0]
    engine = _engine(directory, policy, clock, ids)
    mode = _resolve_call_log(call_log, stored=None, policy=policy)
    return _assemble(
        directory,
        engine=engine,
        clock=clock,
        ids=ids,
        token_box=token_box,
        researcher_client=researcher_client,
        critic_client=critic_client,
        extractor_client=extractor_client,
        synthesizer_client=synthesizer_client,
        adapters=adapters,
        adapter_failures=adapter_failures,
        policy=policy,
        max_steps=max_steps,
        step_grant=max_steps,
        fixtures_path=fixtures_path,
        scripts_path=scripts_path,
        policy_path=policy_path,
        call_log=mode,
    )


def _load_session(
    directory: Path,
    *,
    researcher_client: LLMClient,
    critic_client: LLMClient,
    extractor_client: LLMClient,
    synthesizer_client: LLMClient,
    adapters: list[SourceAdapter],
    adapter_failures: tuple[AdapterFailure, ...],
    policy: Policy,
    call_log: str | None = None,
) -> ShurikenController:
    raw = json.loads((directory / _STATE).read_text(encoding="utf-8"))
    clock = _SessionClock(_parse_instant(str(raw["clock"])), skip_first=True)
    ids = SequenceIds(start=int(raw["id_counter"]))
    token_box = [int(raw.get("tokens", 0))]
    engine = _engine(directory, policy, clock, ids)
    mode = _resolve_call_log(call_log, stored=raw.get("call_log"), policy=policy)
    session = _assemble(
        directory,
        engine=engine,
        clock=clock,
        ids=ids,
        token_box=token_box,
        researcher_client=researcher_client,
        critic_client=critic_client,
        extractor_client=extractor_client,
        synthesizer_client=synthesizer_client,
        adapters=adapters,
        adapter_failures=adapter_failures,
        policy=policy,
        max_steps=int(raw["max_steps"]),
        step_grant=int(raw["step_grant"]),
        fixtures_path=_optional(raw.get("fixtures")),
        scripts_path=_optional(raw.get("scripts")),
        policy_path=_optional(raw.get("policy")),
        call_log=mode,
    )
    session._restore(raw)
    return session


def _assemble(
    directory: Path,
    *,
    engine: GovernanceEngine,
    clock: _SessionClock,
    ids: SequenceIds,
    token_box: list[int],
    researcher_client: LLMClient,
    critic_client: LLMClient,
    extractor_client: LLMClient,
    synthesizer_client: LLMClient,
    adapters: list[SourceAdapter],
    adapter_failures: tuple[AdapterFailure, ...],
    policy: Policy,
    max_steps: int,
    step_grant: int,
    fixtures_path: str | None,
    scripts_path: str | None,
    policy_path: str | None,
    call_log: str,
) -> ShurikenController:
    meter = RunMeter(budget=policy.budget)
    logger = CallLog(directory, call_log)
    researcher = Researcher(
        _MeteredLLM(
            researcher_client, token_box, policy.models.researcher, meter, role="researcher", call_log=logger
        ),
        policy.models.researcher,
        emit=engine.emit,
    )
    researcher.available_adapters = tuple(sorted({adapter.name for adapter in adapters}))
    critic = Critic(
        _MeteredLLM(critic_client, token_box, policy.models.critic, meter, role="critic", call_log=logger),
        policy.models.critic,
        generator_family=policy.critic.generator_model_family,
        emit=engine.emit,
    )
    extractor = ExtractorEvaluator.from_policy(
        engine,
        _MeteredLLM(
            extractor_client,
            token_box,
            policy.models.extractor_evaluator,
            meter,
            role="extractor_evaluator",
            call_log=logger,
        ),
        policy,
    )
    extractor.trace_mismatch = logger is not None and logger.mode == "full"
    synthesizer = Synthesizer(
        _MeteredLLM(
            synthesizer_client, token_box, policy.models.synthesizer, meter, role="synthesizer", call_log=logger
        ),
        policy.models.synthesizer,
        emit=engine.emit,
    )
    return ShurikenController(
        run_dir=directory,
        engine=engine,
        researcher=researcher,
        critic=critic,
        extractor=extractor,
        synthesizer=synthesizer,
        adapters=adapters,
        adapter_failures=adapter_failures,
        policy=policy,
        clock=clock,
        id_source=ids,
        max_steps=max_steps,
        step_grant=step_grant,
        token_box=token_box,
        fixtures_path=fixtures_path,
        scripts_path=scripts_path,
        policy_path=policy_path,
        meter=meter,
        call_log_mode=call_log,
        call_logger=logger,
    )


def _engine(directory: Path, policy: Policy, clock: _SessionClock, ids: SequenceIds) -> GovernanceEngine:
    store = EvidenceStore(directory / _STORE)
    log = RunLog(directory / _EVENTS, clock=clock.now, redact=policy.run_log.redact)
    return GovernanceEngine(store, policy=policy, run_log=log, clock=clock, ids=ids)


def _brief_payload(brief: ContradictionBrief) -> dict[str, object]:
    return {
        "competing_claims": list(brief.competing_claims),
        "likely_reasons": list(brief.likely_reasons),
        "settling_evidence": brief.settling_evidence,
        "excerpt_ids": list(brief.excerpt_ids),
        "disclaimer": brief.disclaimer or BRIEF_DISCLAIMER,
    }


def _card_lane(card: DecisionCard) -> str:
    if card.mode == CardMode.STOP.value or card.trigger in {
        Trigger.SUSPECT_CONTENT.value,
        Trigger.POLICY_OR_PRIVACY.value,
        Trigger.RETRACTION_AFTER_USE.value,
    }:
        return Lane.BLOCK_OR_STOP.value
    if card.blocking or card.mode == CardMode.WAIT.value:
        return Lane.HOLD_FOR_REVIEW.value
    return Lane.FLAG.value


def _parse_instant(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def _seq_number(value: str) -> int | None:
    """Return the integer in an ``id-0007`` token, or None."""
    if not value.startswith("id-"):
        return None
    tail = value[3:]
    if not tail.isdigit():
        return None
    return int(tail)


def _optional(value: object) -> str | None:
    if value is None:
        return None
    return str(value)


def _recorded_int(action: dict[str, object], key: str) -> int:
    """Envelope rounds stored on an action. Missing means the grant was off."""
    value = action.get(key)
    if value is None:
        return 0
    return int(value)


def _recorded_float(action: dict[str, object], key: str) -> float:
    """Envelope budget stored on an action. Missing means the grant was off."""
    value = action.get(key)
    if value is None:
        return 0.0
    return float(value)


def _resolve_call_log(override: str | None, *, stored: object, policy: Policy) -> str:
    """Pick the per-call log mode. A command flag wins, then the saved run, then policy."""
    if override is not None:
        chosen = override
    elif isinstance(stored, str) and stored in CALL_LOG_MODES:
        chosen = stored
    else:
        chosen = policy.run_log.call_log
    if chosen not in CALL_LOG_MODES:
        raise GovernanceError("call_log must be off, summary, or full")
    return chosen


def _critic_review_record(revision: int, draft_id: str, verdict: DraftReviewVerdict) -> dict[str, object]:
    """Structured Critic verdict. Reasons and issues are what the researcher sees."""
    issues = [item.strip() for item in verdict.issues if item.strip()]
    note = verdict.note.strip()
    if verdict.rejected:
        name = "rejected"
        accept = False
        reasons = ["The review could not be parsed."]
    elif verdict.discarded:
        name = "discarded"
        accept = False
        reasons = ["The review cited no evidence record id or claim id."]
        if note:
            reasons.append(note)
    elif verdict.accept:
        name = "accept"
        accept = True
        reasons = [note] if note else []
    else:
        name = "decline"
        accept = False
        reasons = [note] if note else ["The Critic declined the draft."]
    return {
        "revision": revision,
        "draft_id": draft_id,
        "accept": accept,
        "verdict": name,
        "reasons": reasons,
        "issues": issues,
        "cited": list(verdict.excerpt_ids),
    }

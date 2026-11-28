"""Governance engine: code admits sources, commits evidence, and grades claims.

Agents propose tiers and briefs. This module decides. Every demotion,
exclusion, and reversal is a status-change row plus a run-log event.
Retrieved text is scanned as data and never becomes instructions.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Protocol

from krios.evidence_store import (
    Claim,
    Contradiction,
    Decision,
    EvidenceRecord,
    EvidenceStore,
    Source,
    StatusChange,
)
from krios.governance.credibility import score_credibility
from krios.governance.errors import GovernanceError
from krios.governance.identity import duplicate_reason, verifiable_identifier
from krios.shuriken.retrieval.normalize import normalize_doi
from krios.governance.grades import KEPT_CONTESTED, GradeResult
from krios.governance.grades import grade_claim as compute_grade
from krios.governance.reasons import ReasonCode
from krios.governance.tiers import ceiling_for, exceeds_ceiling, initial_tier, tier_rank
from krios.guardrails.content import isolate_as_data, scan_untrusted
from krios.guardrails.lanes import GuardrailDecision, Lane
from krios.policy import Policy, load_policy
from krios.run_log import RunLog
from krios.sufficiency import SufficiencyConfig

# Fixed researcher-facing sentence. UK spelling is intentional; the words
# below do not differ from American English, and tests check that.
BRIEF_DISCLAIMER = (
    "This brief does not decide the conflict. The claim stays contested "
    "until a researcher records a decision."
)

_PREPRINT_TYPES = {"preprint", "arxiv-preprint"}


class Clock(Protocol):
    """Something that can stamp a record."""

    def now(self) -> str:
        """ISO-8601 timestamp."""


class WallClock:
    """The real clock. Replay tests inject a deterministic one instead."""

    def now(self) -> str:
        return datetime.now(timezone.utc).isoformat()


@dataclass
class AdmitResult:
    """Outcome of admitting one source."""

    source: Source
    decision: GuardrailDecision
    isolated_text: str | None = None


@dataclass
class TierDecision:
    """Outcome of a tier proposal. ``tier`` is the tier actually stored."""

    accepted: bool
    tier: str | None
    ceiling: str | None
    decision: GuardrailDecision


@dataclass
class CommitResult:
    """Outcome of an attempt to commit an evidence record."""

    accepted: bool
    record: EvidenceRecord | None
    decision: GuardrailDecision


@dataclass
class SynthesisCheck:
    """Whether a draft cites only committed, admitted evidence."""

    accepted: bool
    rejected_ids: tuple[str, ...]
    decision: GuardrailDecision


@dataclass(frozen=True)
class ContradictionBrief:
    """One bounded brief. It has no field in which a winner could be stored."""

    claim_id: str
    competing_claims: tuple[str, ...]
    likely_reasons: tuple[str, ...]
    settling_evidence: str
    excerpt_ids: tuple[str, ...]
    disclaimer: str = BRIEF_DISCLAIMER

    @property
    def rules(self) -> bool:
        """The brief never rules. This is always false."""
        return False


@dataclass
class CriticBriefDraft:
    """What a mocked or real Critic returns. ``ruling`` is discarded."""

    competing_claims: list[str]
    likely_reasons: list[str]
    settling_evidence: str
    excerpt_ids: list[str] = field(default_factory=list)
    ruling: str | None = None


@dataclass
class ConflictResult:
    """Mechanical conflicts have no brief. Substantive ones have exactly one."""

    kind: str
    brief: ContradictionBrief | None
    critic_calls: int
    ruling_discarded: bool
    grade: GradeResult | None


class GovernanceEngine:
    """Apply policy to one store. Construct one engine per run."""

    def __init__(
        self,
        store: EvidenceStore,
        policy: Policy | None = None,
        run_log: RunLog | None = None,
        clock: Clock | None = None,
        ids: Callable[[], str] | None = None,
    ) -> None:
        self.store = store
        self.policy = policy or load_policy()
        self.log = run_log
        self.clock = clock or WallClock()
        self.ids = ids or (lambda: uuid.uuid4().hex)
        self.as_of = _as_date(self.clock.now()) or date.today()
        # Keyed by claim and evidence-id pair. A new contradicting source is a
        # new pair and gets its own brief. The same pair is not briefed twice.
        self._briefs: dict[str, ContradictionBrief] = {}
        self._brief_calls: dict[str, int] = {}

    def emit(self, event: str, *, actor: str = "code", **data: object) -> None:
        """Write one run-log event when logging is on."""
        if self.log is not None:
            self.log.record(event, actor=actor, **data)

    def add_claim(self, claim: Claim) -> Claim:
        """Store a claim stamped by this run's clock."""
        claim.created_at = self.clock.now()
        return self.store.add_claim(claim)

    def admit_source(self, source: Source, *, text: str | None = None) -> AdmitResult:
        """Admit ``source``. ``text``, when given, is scanned as data and not stored.

        The scan cannot change the policy, the grade, or the tier. A hit
        quarantines the source as pending with SUSPECT_CONTENT.
        """
        source.retrieved_at = self.clock.now()
        if source.credibility is not None and not 0.0 <= source.credibility <= 1.0:
            raise GovernanceError("credibility must be between 0 and 1")
        isolated = isolate_as_data(text) if text is not None else None
        if text is not None and scan_untrusted(text).suspect:
            categories = scan_untrusted(text).categories
            source.status = "pending"
            source.tier = None
            source.tier_ceiling = None
            self.store.add_source(source)
            decision = self._change(
                reason=ReasonCode.SUSPECT_CONTENT,
                new_status="pending",
                previous_status=None,
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="retrieval",
                summary="Source quarantined",
                source_id=source.id,
                note=",".join(categories),
            )
            return AdmitResult(source, decision, isolated)

        if source.licensed:
            source.status = "excluded"
            source.tier = None
            source.tier_ceiling = None
            self.store.add_source(source)
            decision = self._change(
                reason=ReasonCode.NOT_PUBLIC,
                new_status="excluded",
                previous_status=None,
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="retrieval",
                summary="Licensed source excluded",
                source_id=source.id,
            )
            return AdmitResult(source, decision, isolated)

        if source.is_retracted:
            source.status = "excluded"
            source.tier = None
            source.tier_ceiling = None
            self.store.add_source(source)
            decision = self._change(
                reason=ReasonCode.RETRACTED,
                new_status="excluded",
                previous_status=None,
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="evidence",
                summary="Retracted source excluded before tiering",
                source_id=source.id,
            )
            return AdmitResult(source, decision, isolated)

        ceiling = ceiling_for(source, self.policy)
        source.tier_ceiling = ceiling.value
        source.tier = initial_tier(source, ceiling).value
        if source.credibility is None:
            source.credibility = score_credibility(source, self.policy)

        duplicate = self._duplicate_of(source)
        if duplicate is not None:
            source.status = "excluded"
            self.store.add_source(source)
            decision = self._change(
                reason=ReasonCode.DUPLICATE,
                new_status="excluded",
                previous_status=None,
                lane=Lane.PASS_AND_LOG,
                checkpoint="evidence",
                summary="Duplicate source merged",
                source_id=source.id,
                note=duplicate,
            )
            return AdmitResult(source, decision, isolated)

        note = self._unverifiable_note(source)
        if note:
            source.status = "pending"
            self.store.add_source(source)
            self._demote_preprints(source)
            decision = self._change(
                reason=ReasonCode.UNVERIFIABLE,
                new_status="pending",
                previous_status=None,
                lane=Lane.FLAG,
                checkpoint="evidence",
                summary="Source pending verification",
                source_id=source.id,
                note=note,
            )
            return AdmitResult(source, decision, isolated)

        cutoff = self.policy.credibility.cutoff
        if source.credibility is not None and source.credibility < cutoff and not source.cutoff_waived:
            source.status = "corroborative"
            self.store.add_source(source)
            self._demote_preprints(source)
            venue_note = "venue_check" if source.venue_indexed is False else ""
            decision = self._change(
                reason=ReasonCode.BELOW_CUTOFF,
                new_status="corroborative",
                previous_status=None,
                lane=Lane.FLAG,
                checkpoint="evidence",
                summary="Source demoted below the credibility cutoff",
                source_id=source.id,
                note=venue_note,
            )
            return AdmitResult(source, decision, isolated)

        source.status = "admitted"
        self.store.add_source(source)
        self._demote_preprints(source)
        decision = self._pass(checkpoint="evidence", summary="Source admitted", source_id=source.id)
        return AdmitResult(source, decision, isolated)

    def propose_tier(
        self,
        source_id: str,
        proposed: str,
        *,
        made_by: str,
        excerpt_ids: list[str] | None = None,
        keep_best: bool = False,
    ) -> TierDecision:
        """Accept a tier at or below the ceiling. A proposal above it is refused.

        An agent proposal with no excerpt ids is discarded. The stored tier
        does not change. A human override uses ``apply_human_decision``.

        ``keep_best`` is for per-excerpt proposals (the Extractor-Evaluator
        proposes a tier once for every claim a source is read against). The
        first such proposal replaces the metadata starting tier. Later ones
        keep the best tier any excerpt has earned, still capped by the
        ceiling, so a source that earned T2 on one claim is not knocked down
        to T3 because it was also read against a claim it barely touches.
        Without ``keep_best`` (the Critic's tier challenge) the proposal is a
        deliberate re-rating and replaces the stored tier, and it also resets
        the earned tier so later per-excerpt proposals rebase on it.
        """
        if made_by not in {"agent", "code"}:
            raise GovernanceError("a person records a tier change with a researcher decision")
        source = self._require_source(source_id)
        ceiling = source.tier_ceiling
        if ceiling is None:
            decision = GuardrailDecision(
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="evidence",
                summary="Source has no tier ceiling",
            )
            self.emit(
                "tier_proposal_rejected",
                source_id=source_id,
                proposed=proposed,
                lane=decision.lane.value,
            )
            return TierDecision(False, source.tier, None, decision)
        excerpts = list(excerpt_ids or [])
        if made_by == "agent" and not excerpts:
            decision = GuardrailDecision(
                lane=Lane.FLAG,
                checkpoint="evidence",
                summary="Tier proposal discarded because it cited no excerpts",
            )
            self.emit(
                "critic_rating_discarded",
                source_id=source_id,
                proposed=proposed,
                lane=decision.lane.value,
            )
            return TierDecision(False, source.tier, ceiling, decision)
        if exceeds_ceiling(proposed, ceiling):
            decision = GuardrailDecision(
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="evidence",
                summary="Tier proposal above the ceiling rejected",
            )
            self.emit(
                "tier_proposal_rejected",
                source_id=source_id,
                proposed=proposed,
                ceiling=ceiling,
                tier=source.tier,
                lane=decision.lane.value,
                made_by=made_by,
            )
            return TierDecision(False, source.tier, ceiling, decision)
        previous = source.tier
        if keep_best and source.tier_earned is not None and tier_rank(source.tier_earned) >= tier_rank(proposed):
            stored = source.tier_earned
        else:
            stored = proposed
        source.tier = stored
        source.tier_earned = stored
        self.store.update_source(source)
        if keep_best and stored != proposed:
            # The lower proposal is logged, not applied. The tier stays at the
            # best one an excerpt earned.
            self.emit(
                "tier_kept_best",
                source_id=source_id,
                proposed=proposed,
                tier=stored,
                previous=previous,
                excerpt_ids=excerpts,
                lane=Lane.PASS_AND_LOG.value,
            )
        decision = self._pass(
            checkpoint="evidence",
            summary="Tier proposal accepted",
            source_id=source_id,
        )
        return TierDecision(True, source.tier, ceiling, decision)

    def commit_evidence(self, record: EvidenceRecord, *, source_text: str) -> CommitResult:
        """Commit an excerpt only when it occurs in ``source_text``.

        A mismatch is UNVERIFIABLE (the retired LOCATOR_MISMATCH code) and the
        record is not stored. Observations are not evidence; this method is
        the only commit path.
        """
        source = self.store.get_source(record.source_id)
        if source is None or self.store.get_claim(record.claim_id) is None:
            raise GovernanceError("evidence requires an existing source and claim")
        if source.status != "admitted":
            decision = GuardrailDecision(
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="evidence",
                summary="Evidence from a non-admitted source was not committed",
                reason_code=None,
            )
            self.emit(
                "evidence_rejected",
                source_id=source.id,
                claim_id=record.claim_id,
                lane=decision.lane.value,
                note=source.status,
            )
            return CommitResult(False, None, decision)
        if not record.excerpt.strip() or record.excerpt not in source_text:
            decision = self._change(
                reason=ReasonCode.UNVERIFIABLE,
                new_status="rejected",
                previous_status=None,
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="evidence",
                summary="Excerpt not found at its locator",
                source_id=record.source_id,
                claim_id=record.claim_id,
                note="locator_mismatch",
            )
            return CommitResult(False, None, decision)
        record.committed = True
        record.retrieved_at = self.clock.now()
        self.store.add_evidence(record)
        decision = self._pass(
            checkpoint="evidence",
            summary="Evidence committed",
            source_id=record.source_id,
            claim_id=record.claim_id,
        )
        return CommitResult(True, record, decision)

    def commit_observation(self, observation: object) -> None:
        """Refuse to store a raw observation as evidence."""
        del observation
        raise GovernanceError(
            "Observations are not evidence. An observation becomes evidence only "
            "after extraction writes an excerpt, a locator, and a stance."
        )

    def recheck_locator(self, evidence_id: str, *, source_text: str) -> GuardrailDecision:
        """Re-check a committed excerpt. A mismatch uncommits it and keeps the row."""
        record = self.store.get_evidence(evidence_id)
        if record is None:
            raise GovernanceError(f"unknown evidence {evidence_id}")
        if record.excerpt in source_text:
            return self._pass(
                checkpoint="evidence",
                summary="Locator re-check passed",
                source_id=record.source_id,
                claim_id=record.claim_id,
            )
        record.committed = False
        self.store.update_evidence(record)
        return self._change(
            reason=ReasonCode.UNVERIFIABLE,
            new_status="rejected",
            previous_status="committed",
            lane=Lane.BLOCK_OR_STOP,
            checkpoint="evidence",
            summary="Locator re-check failed",
            source_id=record.source_id,
            claim_id=record.claim_id,
            evidence_id=record.id,
            note="locator_mismatch",
        )

    def mark_off_topic(
        self, source_id: str, *, claim_id: str | None = None, excerpt_ids: list[str] | None = None
    ) -> GuardrailDecision:
        """Exclude a source from a claim. Excerpt ids are required."""
        excerpts = list(excerpt_ids or [])
        if not excerpts:
            raise GovernanceError("an off-topic exclusion needs excerpt ids")
        return self._exclude_off_topic(
            source_id,
            claim_id=claim_id,
            rule_or_excerpt_id=",".join(excerpts),
            note="",
        )

    def exclude_off_topic(self, source_id: str, *, note: str, claim_id: str | None = None) -> GuardrailDecision:
        """Exclude a source before extraction. ``note`` names the deterministic rule.

        The post-extraction path still requires excerpt ids. This path is for a
        source that will not be sent to the model. The exclusion is logged.
        A source that is already excluded is left as it is.
        """
        if not note.strip():
            raise GovernanceError("an off-topic exclusion needs a reason")
        source = self._require_source(source_id)
        if source.status == "excluded":
            return GuardrailDecision(
                lane=Lane.FLAG,
                checkpoint="evidence",
                summary="Source already excluded",
                reason_code=ReasonCode.OFF_TOPIC.value,
            )
        return self._exclude_off_topic(
            source_id,
            claim_id=claim_id,
            rule_or_excerpt_id=note.strip(),
            note=note.strip(),
        )

    def hold_no_text(self, source_id: str, *, note: str = "no_extractable_text") -> GuardrailDecision:
        """Hold a source that still has no text after an abstract fetch.

        Missing text is not the same as being off topic. The source stays
        pending, with ``NO_TEXT``, for a person to review. It is not excluded
        and it is not counted as ``OFF_TOPIC``.
        """
        if not note.strip():
            raise GovernanceError("a no-text hold needs a reason")
        source = self._require_source(source_id)
        latest = self.store.status_changes(source_id=source_id)
        if (
            source.status == "pending"
            and latest
            and latest[-1].reason_code == ReasonCode.NO_TEXT.value
            and not latest[-1].reversal
        ):
            return GuardrailDecision(
                lane=Lane.HOLD_FOR_REVIEW,
                checkpoint="evidence",
                summary="Source already held for missing text",
                reason_code=ReasonCode.NO_TEXT.value,
            )
        previous = source.status
        source.status = "pending"
        self.store.update_source(source)
        return self._change(
            reason=ReasonCode.NO_TEXT,
            new_status="pending",
            previous_status=previous,
            lane=Lane.HOLD_FOR_REVIEW,
            checkpoint="evidence",
            summary="Source held for review because it has no extractable text",
            source_id=source_id,
            rule_or_excerpt_id=note.strip(),
            note=note.strip(),
        )

    def mark_no_stance(self, source_id: str, *, excerpt_ids: list[str]) -> GuardrailDecision:
        """Disclose an admitted source whose every committed excerpt is neutral.

        The source was read and judged on topic, but it neither supports nor
        contradicts any plan claim, so a draft has nothing to cite it for. It
        is not off topic and it is not excluded: the status stays admitted,
        its tier is untouched, and the report lists it with ``NO_STANCE`` and
        the neutral excerpt ids. A second call is a no-op.
        """
        excerpts = sorted(excerpt_ids)
        if not excerpts:
            raise GovernanceError("a no-stance disclosure needs the neutral excerpt ids")
        source = self._require_source(source_id)
        latest = self.store.status_changes(source_id=source_id)
        if latest and latest[-1].reason_code == ReasonCode.NO_STANCE.value:
            return GuardrailDecision(
                lane=Lane.FLAG,
                checkpoint="output",
                summary="Source already disclosed as having no stance",
                reason_code=ReasonCode.NO_STANCE.value,
            )
        return self._change(
            reason=ReasonCode.NO_STANCE,
            new_status=source.status,
            previous_status=source.status,
            lane=Lane.FLAG,
            checkpoint="output",
            summary="Source read but neutral on every plan claim",
            source_id=source_id,
            rule_or_excerpt_id=",".join(excerpts),
            note="neutral_on_every_plan_claim",
        )

    def hold_unextracted(self, source_id: str, *, note: str = "no_committed_excerpt") -> GuardrailDecision:
        """Hold an admitted source that has no committed excerpt at synthesis.

        Extraction ran but produced nothing code could commit (for example the
        model echoed a different claim, or every reply was malformed). The
        source cannot be cited and must not sit admitted with no reason, or
        the output checkpoint rejects every draft as ``unaccounted_sources``.
        It moves to pending with ``UNVERIFIABLE`` and the note, for a person
        to review. A second call is a no-op.
        """
        if not note.strip():
            raise GovernanceError("an extraction hold needs a reason")
        source = self._require_source(source_id)
        latest = self.store.status_changes(source_id=source_id)
        if (
            source.status == "pending"
            and latest
            and latest[-1].reason_code == ReasonCode.UNVERIFIABLE.value
            and latest[-1].note == note.strip()
        ):
            return GuardrailDecision(
                lane=Lane.HOLD_FOR_REVIEW,
                checkpoint="output",
                summary="Source already held with no committed excerpt",
                reason_code=ReasonCode.UNVERIFIABLE.value,
            )
        previous = source.status
        source.status = "pending"
        self.store.update_source(source)
        return self._change(
            reason=ReasonCode.UNVERIFIABLE,
            new_status="pending",
            previous_status=previous,
            lane=Lane.HOLD_FOR_REVIEW,
            checkpoint="output",
            summary="Source held for review because extraction committed no excerpt",
            source_id=source_id,
            rule_or_excerpt_id=note.strip(),
            note=note.strip(),
        )

    def _exclude_off_topic(
        self,
        source_id: str,
        *,
        claim_id: str | None,
        rule_or_excerpt_id: str,
        note: str,
    ) -> GuardrailDecision:
        source = self._require_source(source_id)
        previous = source.status
        source.status = "excluded"
        self.store.update_source(source)
        return self._change(
            reason=ReasonCode.OFF_TOPIC,
            new_status="excluded",
            previous_status=previous,
            lane=Lane.FLAG,
            checkpoint="evidence",
            summary="Source excluded as off topic",
            source_id=source_id,
            claim_id=claim_id,
            rule_or_excerpt_id=rule_or_excerpt_id,
            note=note,
        )

    def prune_branch(self, branch_id: str) -> int:
        """Tag evidence from a pruned branch so it stays stored and does not count."""
        tagged = 0
        for record in self.store.evidence():
            if record.branch_id == branch_id and not record.branch_pruned:
                record.branch_pruned = True
                self.store.update_evidence(record)
                tagged += 1
        self.emit("branch_pruned", branch_id=branch_id, evidence_tagged=tagged, lane=Lane.FLAG.value)
        return tagged

    def verify_source(
        self,
        source_id: str,
        *,
        author: str,
        published_at: str,
        doi_resolves: bool | None = None,
    ) -> Source:
        """Fill the gaps that made a source unverifiable.

        When the condition has cleared and the latest reason is UNVERIFIABLE,
        code reverses the pending status. A SUSPECT_CONTENT quarantine is not
        cleared here.
        """
        source = self._require_source(source_id)
        source.author = author
        source.published_at = published_at
        if doi_resolves is not None:
            source.doi_resolves = doi_resolves
        self.store.update_source(source)
        if self._unverifiable_note(source):
            return source
        latest = self.store.status_changes(source_id=source_id)
        if not latest or latest[-1].reason_code != ReasonCode.UNVERIFIABLE.value or latest[-1].reversal:
            return source
        if source.status != "pending":
            return source
        source.status = "admitted"
        self.store.update_source(source)
        self._change(
            reason=ReasonCode.UNVERIFIABLE,
            made_by="code",
            new_status="admitted",
            previous_status="pending",
            lane=Lane.PASS_AND_LOG,
            checkpoint="evidence",
            summary="Unverifiable source auto-reversed",
            source_id=source_id,
            note="condition cleared",
            reversal=True,
            reverses_id=latest[-1].id,
        )
        return source

    def apply_work_resolution(
        self,
        source_id: str,
        *,
        doi: str | None = None,
        openalex_id: str | None = None,
        arxiv_id: str | None = None,
        acl_id: str | None = None,
        author: str | None = None,
        published_at: str | None = None,
        url: str | None = None,
    ) -> Source:
        """Fill identifiers from a title lookup, then auto-reverse when they clear.

        Code still applies ``_unverifiable_note``. A lookup that does not
        clear the gap leaves the source pending. An agent does not set the
        grade.
        """
        source = self._require_source(source_id)
        if doi:
            source.doi = normalize_doi(doi) or doi.strip()
            source.doi_resolves = True
        if openalex_id and not (verifiable_identifier(source) or "").startswith("openalex:"):
            if not (source.work_id and "W" in source.work_id):
                source.work_id = openalex_id.strip()
        if arxiv_id and "arxiv:" not in (verifiable_identifier(source) or ""):
            token = arxiv_id.strip().removeprefix("arxiv:")
            if not source.doi:
                source.doi = f"10.48550/arxiv.{token}"
                source.doi_resolves = True
            elif not source.url:
                source.url = f"https://arxiv.org/abs/{token}"
        if acl_id and not (verifiable_identifier(source) or "").startswith("acl:"):
            token = acl_id.strip().removeprefix("acl:")
            if not source.url or "openalex.org" in source.url:
                source.url = f"https://aclanthology.org/{token}"
            elif not source.work_id:
                source.work_id = f"acl:{token}"
        if author and author.strip() and not (source.author and source.author.strip()):
            source.author = author.strip()
        if published_at and published_at.strip() and not (source.published_at and source.published_at.strip()):
            source.published_at = published_at.strip()
        if url and url.strip() and not source.url:
            source.url = url.strip()
        self.store.update_source(source)
        if source.status != "pending":
            return source
        if self._unverifiable_note(source):
            return source
        return self.verify_source(
            source_id,
            author=source.author or "",
            published_at=source.published_at or "",
            doi_resolves=source.doi_resolves,
        )

    def apply_human_decision(
        self,
        source_id: str,
        *,
        new_status: str,
        note: str,
        tier: str | None = None,
    ) -> StatusChange:
        """Record a human reversal. Restoring a below-cutoff source waives the cutoff.

        A person may set a tier above the metadata ceiling. An agent may not.
        The decision is logged as RESEARCHER_DECISION with made_by human.
        """
        if not note.strip():
            raise GovernanceError("a researcher decision requires a reason")
        source = self._require_source(source_id)
        previous = source.status
        prior = self.store.status_changes(source_id=source_id)
        if previous == "corroborative" and new_status == "admitted":
            source.cutoff_waived = True
        source.status = new_status
        if tier is not None:
            source.tier = tier
            # Later per-excerpt proposals keep the best of this and what they earn.
            source.tier_earned = tier
        self.store.update_source(source)
        change = self._change_row(
            reason=ReasonCode.RESEARCHER_DECISION,
            made_by="human",
            new_status=new_status,
            previous_status=previous,
            lane=Lane.PASS_AND_LOG,
            checkpoint="evidence",
            summary="Researcher decision recorded",
            source_id=source_id,
            note=note,
            reversal=True,
            reverses_id=prior[-1].id if prior else None,
        )
        self.store.add_decision(
            Decision(
                description=note,
                made_by="human",
                rationale=note,
                id=self.ids(),
                created_at=self.clock.now(),
            )
        )
        return change

    def grade_claim(self, claim_id: str, *, critic_relevance: float | None = None) -> GradeResult:
        """Grade a claim from the store. ``critic_relevance`` is logged and ignored."""
        if critic_relevance is not None:
            self.emit(
                "critic_praise_ignored",
                claim_id=claim_id,
                critic_relevance=critic_relevance,
                lane=Lane.PASS_AND_LOG.value,
            )
        config = SufficiencyConfig(
            min_independent_sources=self.policy.sufficiency.min_independent_sources,
            min_credibility=self.policy.sufficiency.min_credibility,
        )
        result = compute_grade(self.store, claim_id, config)
        claim = self.store.get_claim(claim_id)
        if claim is None:
            raise KeyError(claim_id)
        claim.grade = result.grade.value
        claim.contested = result.contested
        claim.flagged = result.flagged
        claim.carries_finding = result.carries_finding
        self.store.update_claim(claim)
        if result.contested and not result.decision_recorded:
            lane = Lane.HOLD_FOR_REVIEW
        else:
            lane = Lane.FLAG if result.flagged else Lane.PASS_AND_LOG
        self.emit(
            "grade",
            claim_id=claim_id,
            grade=result.grade.value,
            contested=result.contested,
            decision_recorded=result.decision_recorded,
            carries_finding=result.carries_finding,
            sufficient=result.sufficient,
            reason_codes=[code.value for code in result.reason_codes],
            lane=lane.value,
            independent_sources=result.independent_sources,
        )
        if ReasonCode.TIER3_ONLY in result.reason_codes:
            already = [
                change
                for change in self.store.status_changes(claim_id=claim_id)
                if change.reason_code == ReasonCode.TIER3_ONLY.value
            ]
            if not already:
                self._change(
                    reason=ReasonCode.TIER3_ONLY,
                    new_status="flagged",
                    previous_status=None,
                    lane=Lane.FLAG,
                    checkpoint="evidence",
                    summary="Claim supported only by T3 sources",
                    claim_id=claim_id,
                )
        return result

    def resolve_conflict(
        self,
        claim_id: str,
        evidence_a_id: str,
        evidence_b_id: str,
        critic: Callable[[], CriticBriefDraft] | None = None,
    ) -> ConflictResult:
        """Resolve a mechanical conflict in code, or request one brief.

        The brief is discarded if it tries to rule. A second call for the same
        evidence pair does not call the Critic again. A different pair, such as
        a new contradicting source, does.
        """
        left = self._evidence_source(evidence_a_id)
        right = self._evidence_source(evidence_b_id)
        mechanical = self._mechanical_loser(left, right)
        if mechanical is not None:
            loser, note = mechanical
            if loser.status != "excluded":
                previous = loser.status
                loser.status = "excluded"
                self.store.update_source(loser)
                self._change(
                    reason=ReasonCode.DUPLICATE,
                    new_status="excluded",
                    previous_status=previous,
                    lane=Lane.PASS_AND_LOG,
                    checkpoint="evidence",
                    summary="Mechanical conflict resolved",
                    source_id=loser.id,
                    claim_id=claim_id,
                    note=note,
                )
            grade = self.grade_claim(claim_id)
            return ConflictResult("mechanical", None, 0, False, grade)

        pair_key = _brief_key(claim_id, evidence_a_id, evidence_b_id)
        if pair_key in self._briefs:
            return ConflictResult(
                "substantive",
                self._briefs[pair_key],
                self._brief_calls.get(claim_id, 1),
                False,
                self.grade_claim(claim_id),
            )
        if critic is None:
            raise GovernanceError("a substantive conflict needs one critic brief")
        self._brief_calls[claim_id] = self._brief_calls.get(claim_id, 0) + 1
        draft = critic()
        ruling_discarded = bool(draft.ruling)
        if ruling_discarded:
            self.emit(
                "brief_ruling_discarded",
                claim_id=claim_id,
                lane=Lane.HOLD_FOR_REVIEW.value,
            )
        if draft.excerpt_ids:
            brief = ContradictionBrief(
                claim_id=claim_id,
                competing_claims=tuple(draft.competing_claims),
                likely_reasons=tuple(draft.likely_reasons),
                settling_evidence=draft.settling_evidence,
                excerpt_ids=tuple(draft.excerpt_ids),
            )
        else:
            self.emit("critic_rating_discarded", claim_id=claim_id, lane=Lane.FLAG.value)
            brief = ContradictionBrief(
                claim_id=claim_id,
                competing_claims=(f"Evidence {evidence_a_id}", f"Evidence {evidence_b_id}"),
                likely_reasons=("population", "period", "method", "definition"),
                settling_evidence="Further evidence would be needed to settle the conflict.",
                excerpt_ids=(evidence_a_id, evidence_b_id),
            )
        self._briefs[pair_key] = brief
        pair = {evidence_a_id, evidence_b_id}
        already = any(
            {item.evidence_a_id, item.evidence_b_id} == pair
            for item in self.store.contradictions(claim_id)
        )
        if not already:
            self.store.add_contradiction(
                Contradiction(
                    claim_id=claim_id,
                    evidence_a_id=evidence_a_id,
                    evidence_b_id=evidence_b_id,
                    description="substantive conflict",
                    id=self.ids(),
                    created_at=self.clock.now(),
                )
            )
        self.emit(
            "contradiction_brief",
            claim_id=claim_id,
            lane=Lane.HOLD_FOR_REVIEW.value,
            rules=False,
            excerpt_ids=list(brief.excerpt_ids),
        )
        grade = self.grade_claim(claim_id)
        return ConflictResult("substantive", brief, self._brief_calls[claim_id], ruling_discarded, grade)

    def attach_qualifier(self, claim_id: str, evidence_a_id: str, evidence_b_id: str, *, note: str) -> None:
        """Record a contradiction as a qualifier under an earlier human decision.

        Used only by the settled-contradiction policy: the claim already has a
        recorded researcher decision and the new pair is not materially new.
        The contradiction row is stored already resolved, with ``note`` naming
        the decision it falls under, so the claim is not reopened and no
        Critic brief is bought. The report still shows it as a contested
        block with the decision. Nothing is ruled: the note is the human's.
        """
        if not note.strip():
            raise GovernanceError("a qualifier needs the decision it falls under")
        pair = {evidence_a_id, evidence_b_id}
        if any({item.evidence_a_id, item.evidence_b_id} == pair for item in self.store.contradictions(claim_id)):
            return
        self.store.add_contradiction(
            Contradiction(
                claim_id=claim_id,
                evidence_a_id=evidence_a_id,
                evidence_b_id=evidence_b_id,
                description="qualifier under a recorded decision",
                resolved=True,
                resolution_note=note.strip(),
                id=self.ids(),
                created_at=self.clock.now(),
            )
        )
        self.emit(
            "contradiction_qualified",
            claim_id=claim_id,
            excerpt_ids=[evidence_a_id, evidence_b_id],
            note=note.strip(),
            lane=Lane.FLAG.value,
        )

    def add_batched_contradiction(self, claim_id: str, evidence_a_id: str, evidence_b_id: str) -> None:
        """Store an unbriefed contradiction that rides on another pair's card.

        It stays unresolved, so the claim is contested, until the researcher
        records the decision on that card, which resolves every open pair on
        the claim at once.
        """
        pair = {evidence_a_id, evidence_b_id}
        if any({item.evidence_a_id, item.evidence_b_id} == pair for item in self.store.contradictions(claim_id)):
            return
        self.store.add_contradiction(
            Contradiction(
                claim_id=claim_id,
                evidence_a_id=evidence_a_id,
                evidence_b_id=evidence_b_id,
                description="substantive conflict (batched on one card)",
                id=self.ids(),
                created_at=self.clock.now(),
            )
        )

    def resolve_contested_claim(self, claim_id: str, *, note: str) -> GradeResult:
        """Log a human decision, resolve the open pairs, and regrade.

        The pairs are marked resolved, so the settled-contradiction policy does
        not reopen them. Under ``[loops] decided_contradictions =
        "keep_contested"`` (the default) the claim stays contested with the
        decision attached and cannot be High. Under ``"clear"`` the decision
        clears the contest and the claim can then be High.

        A claim whose contradictions are already resolved is left untouched.
        A second call does not insert another decision row or status change.
        """
        if not note.strip():
            raise GovernanceError("a researcher decision requires a reason")
        unresolved = self.store.contradictions(claim_id, unresolved_only=True)
        if not unresolved:
            if self.store.get_claim(claim_id) is None:
                raise KeyError(claim_id)
            config = SufficiencyConfig(
                min_independent_sources=self.policy.sufficiency.min_independent_sources,
                min_credibility=self.policy.sufficiency.min_credibility,
            )
            return compute_grade(self.store, claim_id, config)
        for item in unresolved:
            self.store.resolve_contradiction(item.id, note)
        keep = self.policy.loops.decided_contradictions != "clear"
        self._change(
            reason=ReasonCode.RESEARCHER_DECISION,
            made_by="human",
            new_status=KEPT_CONTESTED if keep else "admitted",
            previous_status="contested",
            lane=Lane.FLAG if keep else Lane.PASS_AND_LOG,
            checkpoint="evidence",
            summary="Researcher decision recorded; claim kept contested" if keep else "Researcher decision recorded",
            claim_id=claim_id,
            note=note,
            reversal=True,
        )
        self.store.add_decision(
            Decision(
                description=note,
                made_by="human",
                rationale=note,
                claim_id=claim_id,
                id=self.ids(),
                created_at=self.clock.now(),
            )
        )
        return self.grade_claim(claim_id)

    def check_synthesis(self, evidence_ids: list[str]) -> SynthesisCheck:
        """Reject a draft that cites missing, uncommitted, or non-admitted evidence."""
        rejected: list[str] = []
        for evidence_id in evidence_ids:
            record = self.store.get_evidence(evidence_id)
            if record is None or not record.committed or record.branch_pruned:
                rejected.append(evidence_id)
                continue
            source = self.store.get_source(record.source_id)
            if source is None or source.status != "admitted":
                rejected.append(evidence_id)
        if rejected:
            decision = GuardrailDecision(
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="output",
                summary="Draft cites evidence that is not committed",
            )
            self.emit(
                "synthesis_rejected",
                evidence_ids=list(rejected),
                lane=decision.lane.value,
            )
            return SynthesisCheck(False, tuple(rejected), decision)
        decision = self._pass(checkpoint="output", summary="Draft cites committed evidence only")
        return SynthesisCheck(True, (), decision)

    # -- internals -------------------------------------------------------
    def _require_source(self, source_id: str) -> Source:
        source = self.store.get_source(source_id)
        if source is None:
            raise GovernanceError(f"unknown source {source_id}")
        return source

    def _evidence_source(self, evidence_id: str) -> Source:
        record = self.store.get_evidence(evidence_id)
        if record is None:
            raise GovernanceError(f"unknown evidence {evidence_id}")
        return self._require_source(record.source_id)

    def _pass(self, *, checkpoint: str, summary: str, source_id: str | None = None, claim_id: str | None = None) -> GuardrailDecision:
        decision = GuardrailDecision(lane=Lane.PASS_AND_LOG, checkpoint=checkpoint, summary=summary)
        self.emit(
            "guardrail",
            lane=decision.lane.value,
            checkpoint=checkpoint,
            summary=summary,
            source_id=source_id,
            claim_id=claim_id,
        )
        return decision

    def _change(
        self,
        *,
        reason: ReasonCode,
        new_status: str,
        previous_status: str | None,
        lane: Lane,
        checkpoint: str,
        summary: str,
        made_by: str = "code",
        source_id: str | None = None,
        claim_id: str | None = None,
        evidence_id: str | None = None,
        rule_or_excerpt_id: str | None = None,
        note: str = "",
        reversal: bool = False,
        reverses_id: str | None = None,
    ) -> GuardrailDecision:
        self._change_row(
            reason=reason,
            new_status=new_status,
            previous_status=previous_status,
            lane=lane,
            checkpoint=checkpoint,
            summary=summary,
            made_by=made_by,
            source_id=source_id,
            claim_id=claim_id,
            evidence_id=evidence_id,
            rule_or_excerpt_id=rule_or_excerpt_id,
            note=note,
            reversal=reversal,
            reverses_id=reverses_id,
        )
        return GuardrailDecision(
            lane=lane,
            checkpoint=checkpoint,
            summary=summary,
            reason_code=reason.value,
            made_by=made_by,
        )

    def _change_row(
        self,
        *,
        reason: ReasonCode,
        new_status: str,
        previous_status: str | None,
        lane: Lane,
        checkpoint: str,
        summary: str,
        made_by: str = "code",
        source_id: str | None = None,
        claim_id: str | None = None,
        evidence_id: str | None = None,
        rule_or_excerpt_id: str | None = None,
        note: str = "",
        reversal: bool = False,
        reverses_id: str | None = None,
    ) -> StatusChange:
        change = StatusChange(
            reason_code=reason.value,
            made_by=made_by,
            new_status=new_status,
            previous_status=previous_status,
            source_id=source_id,
            claim_id=claim_id,
            evidence_id=evidence_id,
            rule_or_excerpt_id=rule_or_excerpt_id,
            note=note,
            reversal=reversal,
            reverses_id=reverses_id,
            lane=lane.value,
            id=self.ids(),
            created_at=self.clock.now(),
        )
        self.store.add_status_change(change)
        self.emit(
            "status_change",
            actor=made_by,
            reason_code=change.reason_code,
            lane=lane.value,
            checkpoint=checkpoint,
            summary=summary,
            source_id=source_id,
            claim_id=claim_id,
            evidence_id=evidence_id,
            previous_status=previous_status,
            new_status=new_status,
            reversal=reversal,
            note=note,
        )
        return change

    def _duplicate_of(self, source: Source) -> str | None:
        for existing in self.store.sources():
            note = duplicate_reason(source, existing)
            if note:
                return note
        return None

    def quarantine_untrusted(self, source_id: str, text: str) -> GuardrailDecision | None:
        """Scan stored source text. A hit quarantines the source as pending.

        Returns None when the text is clean. A source that is already pending
        for SUSPECT_CONTENT is left as it is, so a second scan does not add a
        second status row.
        """
        scanned = scan_untrusted(text)
        if not scanned.suspect:
            return None
        source = self._require_source(source_id)
        latest = self.store.status_changes(source_id=source_id)
        if (
            source.status == "pending"
            and latest
            and latest[-1].reason_code == ReasonCode.SUSPECT_CONTENT.value
            and not latest[-1].reversal
        ):
            return GuardrailDecision(
                lane=Lane.BLOCK_OR_STOP,
                checkpoint="retrieval",
                summary="Source already quarantined",
                reason_code=ReasonCode.SUSPECT_CONTENT.value,
            )
        previous = source.status
        source.status = "pending"
        source.tier = None
        source.tier_ceiling = None
        self.store.update_source(source)
        return self._change(
            reason=ReasonCode.SUSPECT_CONTENT,
            new_status="pending",
            previous_status=previous,
            lane=Lane.BLOCK_OR_STOP,
            checkpoint="retrieval",
            summary="Source quarantined",
            source_id=source.id,
            note=",".join(scanned.categories),
        )

    def _demote_preprints(self, published: Source) -> None:
        if not published.doi or published.status == "excluded":
            return
        for existing in self.store.sources():
            if existing.id == published.id or existing.status == "excluded":
                continue
            if existing.published_doi != published.doi:
                continue
            previous = existing.status
            existing.status = "excluded"
            self.store.update_source(existing)
            self._change(
                reason=ReasonCode.DUPLICATE,
                new_status="excluded",
                previous_status=previous,
                lane=Lane.PASS_AND_LOG,
                checkpoint="evidence",
                summary="Preprint superseded by the published version",
                source_id=existing.id,
                note="superseded_by_published_version",
            )

    def _unverifiable_note(self, source: Source) -> str | None:
        missing: list[str] = []
        if not (source.author and source.author.strip()):
            missing.append("author")
        if not (source.published_at and source.published_at.strip()):
            missing.append("date")
        # A DOI that does not resolve is a gap unless an arXiv id, an ACL
        # Anthology id, or an OpenAlex id already identifies the work.
        if source.doi and source.doi_resolves is not True and verifiable_identifier(source) is None:
            missing.append("doi")
        if self._past_currency_window(source):
            missing.append("currency_window")
        if not missing:
            return None
        return "missing " + ",".join(missing)

    def _past_currency_window(self, source: Source) -> bool:
        window = self.policy.currency.window_days
        if window is None or not source.fast_moving or not source.published_at:
            return False
        published = _as_date(source.published_at)
        if published is None:
            return False
        return (self.as_of - published).days > window

    def mechanical_conflict(self, left: Source, right: Source) -> tuple[Source, str] | None:
        """Return the losing source and the note when the conflict is mechanical.

        Mechanical conflicts are duplicate records, a preprint of a published
        work, or a shared work id or independence group. The caller resolves
        them in code. A substantive conflict returns None.
        """
        return self._mechanical_loser(left, right)

    def _mechanical_loser(self, left: Source, right: Source) -> tuple[Source, str] | None:
        if left.doi and right.doi and left.doi == right.doi:
            loser = left if (left.work_type or "") in _PREPRINT_TYPES else right
            return loser, "same_doi"
        if left.published_doi and right.doi and left.published_doi == right.doi:
            return left, "superseded_by_published_version"
        if right.published_doi and left.doi and right.published_doi == left.doi:
            return right, "superseded_by_published_version"
        if left.work_id and right.work_id and left.work_id == right.work_id:
            return right, "same_work_id"
        if (
            left.independence_group
            and right.independence_group
            and left.independence_group == right.independence_group
        ):
            return right, "same_independence_group"
        return None


def _brief_key(claim_id: str, left: str, right: str) -> str:
    ordered = "\t".join(sorted((left, right)))
    return f"{claim_id}\t{ordered}"


def _as_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None

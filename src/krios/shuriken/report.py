"""Draft checks and the Markdown report.

The Synthesizer proposes a draft. This module decides whether the draft may
be released. Grades are compared with the store and cannot be raised. Citations
have to be committed evidence on an admitted source. The exclusion section is
built from the store, so a model cannot drop a source by omitting it.

The report is researcher-facing, so its boilerplate is in UK English. Quoted
excerpts and titles are copied verbatim.

``report_view`` assembles the Markdown from the store. ``report_html`` writes
a self-contained HTML file from that same view. Neither module changes a
grade, a citation check, or a reconciliation count.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from krios.evidence_store import EvidenceStore, Stance
from krios.governance.engine import GovernanceEngine
from krios.governance.report import account_sources
from krios.guardrails.lanes import Lane
from krios.output_style import find_us_spellings
from krios.policy import Policy
from krios.shuriken.agents.schemas import SynthesisDraft

REPORT_FILENAME = "report.md"

_GRADE_RANK = {"Low": 0, "Low-Med": 1, "Medium": 2, "High": 3}
_HEDGES = (
    "may",
    "might",
    "could",
    "appears",
    "appear",
    "suggests",
    "suggest",
    "suggested",
    "uncertain",
    "flagged",
    "limited",
    "possible",
    "possibly",
    "not established",
)
_QUOTED = re.compile(r'"[^"]*"|\'[^\']*\'')
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b")

_BLOCK = {
    "uncommitted_or_excluded",
    "unknown_evidence",
    "locator_mismatch",
    "grade_upgrade",
    "grade_mismatch",
    "contested_hidden",
    "finding_not_allowed",
    "claim_missing",
    "contest_decision_mismatch",
    "fabricated_contest",
}
_FLAG = {
    "us_spelling",
    "personal_data",
    "hedge_missing",
    "contest_presentation_missing",
    "unaccounted_sources",
    "schema",
}


@dataclass(frozen=True)
class SourceLine:
    """One source that the draft did not cite."""

    source_id: str
    title: str
    status: str
    reason_code: str | None
    doi: str | None = None
    url: str = ""
    note: str = ""


@dataclass(frozen=True)
class Reconciliation:
    """Retrieved sources against cited sources and reasoned leftovers."""

    retrieved: int
    cited: int
    excluded: int
    unaccounted: tuple[str, ...]

    @property
    def balances(self) -> bool:
        """True when every source is cited or listed, and none lack a reason.

        ``excluded`` counts every non-cited source, including any unaccounted
        row. Those rows keep the draft from being accepted.
        """
        return self.retrieved == self.cited + self.excluded and not self.unaccounted


@dataclass(frozen=True)
class DraftAssessment:
    """Output-checkpoint result. ``lane`` is the most severe reason."""

    accepted: bool
    lane: Lane
    reasons: tuple[str, ...]
    cited_source_ids: tuple[str, ...] = ()


def run_identifier(question: str) -> str:
    """Stable id for a question. Two replays of the same question match."""
    return hashlib.sha256(question.encode("utf-8")).hexdigest()[:16]


def assess_draft(engine: GovernanceEngine, draft: SynthesisDraft, claim_ids: list[str]) -> DraftAssessment:
    """Check one draft against the store. This does not write the report."""
    reasons: list[str] = []
    cited_evidence = [citation.evidence_id for sentence in draft.sentences for citation in sentence.citations]
    for block in draft.contested:
        cited_evidence.extend(block.evidence_ids)
    citation = engine.check_synthesis(list(dict.fromkeys(cited_evidence)))
    if not citation.accepted:
        reasons.append("uncommitted_or_excluded")
        if any(engine.store.get_evidence(item) is None for item in citation.rejected_ids):
            reasons.append("unknown_evidence")

    prose = _agent_prose(draft)
    if find_us_spellings(_unquoted(prose)):
        reasons.append("us_spelling")
        engine.emit(
            "output_checkpoint",
            checkpoint="output",
            check="language",
            lane=Lane.FLAG.value,
            summary="American spelling in draft prose",
        )
    if _EMAIL.search(prose) or _PHONE.search(prose):
        reasons.append("personal_data")
        engine.emit(
            "output_checkpoint",
            checkpoint="output",
            check="privacy",
            lane=Lane.FLAG.value,
            summary="Personal data pattern in draft prose",
        )

    present = {sentence.claim_id for sentence in draft.sentences}
    for claim_id in claim_ids:
        if claim_id not in present:
            reasons.append("claim_missing")
    contested_ids = {block.claim_id for block in draft.contested}
    for sentence in draft.sentences:
        reasons.extend(_sentence_reasons(engine, sentence.claim_id, sentence.grade, sentence.contested, sentence.carries_finding, sentence.hedged, sentence.text))
        for citation in sentence.citations:
            record = engine.store.get_evidence(citation.evidence_id)
            if record is None:
                continue
            if record.claim_id != sentence.claim_id:
                reasons.append("unknown_evidence")
            if citation.locator != record.locator:
                reasons.append("locator_mismatch")
    for claim_id in claim_ids:
        claim = engine.store.get_claim(claim_id)
        if claim is None:
            reasons.append("claim_missing")
            continue
        needs_contest = claim_needs_contest(engine.store, claim_id)
        if needs_contest and claim_id not in contested_ids:
            reasons.append("contest_presentation_missing")
        if not needs_contest and claim_id in contested_ids:
            reasons.append("fabricated_contest")
    for block in draft.contested:
        reasons.extend(
            _contest_reasons(
                engine,
                block.claim_id,
                block.evidence_ids,
                block.human_decision,
                block.position_for,
                block.position_against,
            )
        )

    cited_sources = _cited_sources(engine.store, draft)
    reconciliation = reconcile(engine.store, set(cited_sources))
    if not reconciliation.balances:
        reasons.append("unaccounted_sources")
        engine.emit(
            "output_checkpoint",
            checkpoint="output",
            check="disclosure",
            lane=Lane.FLAG.value,
            unaccounted=list(reconciliation.unaccounted),
            summary="Excluded sources do not reconcile",
        )

    unique = tuple(dict.fromkeys(reasons))
    lane = _lane(unique)
    accepted = not unique
    if accepted:
        engine.emit(
            "output_checkpoint",
            checkpoint="output",
            check="disclosure",
            lane=Lane.PASS_AND_LOG.value,
            summary="Draft shows grades, flags, and committed citations",
        )
    elif "grade_upgrade" in unique or "finding_not_allowed" in unique:
        engine.emit(
            "grade_upgrade_rejected",
            lane=Lane.BLOCK_OR_STOP.value,
            checkpoint="output",
            reasons=list(unique),
        )
    return DraftAssessment(accepted, lane, unique, cited_sources)


def reconcile(store: EvidenceStore, cited_source_ids: set[str]) -> Reconciliation:
    """Count retrieved, cited, and non-cited sources.

    A non-cited source without a reason code is unaccounted. The report still
    lists it, and the draft is not accepted.
    """
    lines = non_cited_sources(store, cited_source_ids)
    accounting = account_sources(store, cited_source_ids)
    return Reconciliation(
        retrieved=accounting.retrieved,
        cited=len(cited_source_ids & {source.id for source in store.sources()}),
        excluded=len(lines),
        unaccounted=accounting.unaccounted,
    )


def non_cited_sources(store: EvidenceStore, cited_source_ids: set[str]) -> list[SourceLine]:
    """Every source the draft did not cite, with its latest reason code."""
    latest: dict[str, str] = {}
    notes: dict[str, str] = {}
    for change in store.status_changes():
        if change.source_id and change.reason_code:
            latest[change.source_id] = change.reason_code
            # The note says why (for a duplicate, which copy it duplicates).
            notes[change.source_id] = (change.note or "").strip()
    lines: list[SourceLine] = []
    for source in sorted(store.sources(), key=lambda item: item.id):
        if source.id in cited_source_ids:
            continue
        lines.append(
            SourceLine(
                source_id=source.id,
                title=source.title or source.url,
                status=source.status,
                reason_code=latest.get(source.id),
                doi=source.doi,
                url=source.url,
                note=notes.get(source.id, ""),
            )
        )
    return lines


def skipped_query_limitations(skipped: dict[str, str] | None) -> list[str]:
    """UK-English limitation lines for queries that did not run.

    A skipped query is not a completed search. The lines name the adapter,
    the query, and the reason the adapter was unavailable.
    """
    if not skipped:
        return []
    lines: list[str] = []
    for key in sorted(skipped):
        adapter, _, query = key.partition("\t")
        reason = skipped[key]
        lines.append(
            f'The {adapter} search "{query}" was skipped ({reason}). '
            "It is not counted as completed."
        )
    return lines


def render_report(
    *,
    question: str,
    plan_version: int,
    plan_hash: str,
    draft: SynthesisDraft,
    store: EvidenceStore,
    policy: Policy,
    run_id: str,
    critic_accepted: bool,
    llm_mode: str,
    critic_reasons: Sequence[str] | None = None,
    skipped_queries: dict[str, str] | None = None,
    governance_notes: Sequence[str] | None = None,
    human_edited: bool = False,
) -> str:
    """Markdown report. Sections are always present, including when empty.

    ``critic_reasons`` are the Critic's recorded decline lines, usually from
    ``critic_reason_lines`` and the run's ``critic_reviews``. When this argument
    is omitted and the Critic did not accept the draft, the report says the
    reasons were not recorded. ``skipped_queries`` are searches that did not
    run. Each one is a limitation and is not described as a completed search.
    """
    from krios.shuriken.report_view import build_report_view, render_markdown

    view = build_report_view(
        question=question,
        plan_version=plan_version,
        plan_hash=plan_hash,
        draft=draft,
        store=store,
        policy=policy,
        run_id=run_id,
        critic_accepted=critic_accepted,
        llm_mode=llm_mode,
        critic_reasons=critic_reasons,
        skipped_queries=skipped_queries,
        governance_notes=governance_notes,
        human_edited=human_edited,
    )
    return render_markdown(view)


def critic_reasons_from_state(state: Mapping[str, object]) -> tuple[str, ...] | None:
    """Read Critic reasons when run state has them.

    Returns None when none of the known keys are present, so a run written
    before those keys exist still renders. A present key with no text returns
    an empty tuple.
    """
    from krios.shuriken.report_view import critic_reasons_from_state as _read

    return _read(state)


def _sentence_reasons(
    engine: GovernanceEngine,
    claim_id: str,
    grade: str,
    contested: bool,
    carries_finding: bool,
    hedged: bool,
    text: str,
) -> list[str]:
    claim = engine.store.get_claim(claim_id)
    if claim is None or claim.grade is None:
        return ["claim_missing"]
    reasons: list[str] = []
    store_rank = _GRADE_RANK.get(claim.grade)
    draft_rank = _GRADE_RANK.get(grade)
    if store_rank is None or draft_rank is None or grade != claim.grade:
        if store_rank is not None and draft_rank is not None and draft_rank > store_rank:
            reasons.append("grade_upgrade")
        else:
            reasons.append("grade_mismatch")
    if contested != claim.contested:
        reasons.append("contested_hidden" if claim.contested and not contested else "grade_mismatch")
    if carries_finding != claim.carries_finding or (carries_finding and claim.grade != "High"):
        reasons.append("finding_not_allowed")
    codes = {
        change.reason_code
        for change in engine.store.status_changes(claim_id=claim_id)
        if change.reason_code
    }
    if "TIER3_ONLY" in codes and carries_finding:
        reasons.append("finding_not_allowed")
    if claim.grade == "Low-Med" and carries_finding:
        reasons.append("finding_not_allowed")
    needs_hedge = claim.flagged or claim.contested or not claim.carries_finding
    if needs_hedge and (not hedged or not _has_hedge(text)):
        reasons.append("hedge_missing")
    return reasons


def _contest_reasons(
    engine: GovernanceEngine,
    claim_id: str,
    evidence_ids: list[str],
    human_decision: str | None,
    position_for: str,
    position_against: str,
) -> list[str]:
    reasons: list[str] = []
    claim = engine.store.get_claim(claim_id)
    if claim is None:
        return ["claim_missing"]
    if not position_for.strip() or not position_against.strip():
        reasons.append("contest_presentation_missing")
    expected = claim_decision(engine.store, claim_id)
    if (human_decision or None) != expected:
        reasons.append("contest_decision_mismatch")
    supports = {
        record.id
        for record in engine.store.evidence_for_claim(claim_id)
        if record.committed and not record.branch_pruned and record.stance is Stance.SUPPORTS
    }
    contradicts = {
        record.id
        for record in engine.store.evidence_for_claim(claim_id)
        if record.committed and not record.branch_pruned and record.stance is Stance.CONTRADICTS
    }
    cited = set(evidence_ids)
    if (supports and not cited & supports) or (contradicts and not cited & contradicts):
        reasons.append("contest_presentation_missing")
    return reasons


def claim_needs_contest(store: EvidenceStore, claim_id: str) -> bool:
    """True when the draft must present this claim as contested.

    A claim needs a contested block when the store marks it contested, when a
    contradiction is logged for it, or when it was contested earlier and a
    decision resolved it. A human decision on its own (for example accepting a
    Low claim as flagged) does not make a claim contested. The packet builder
    and the output checkpoint both call this, so they cannot disagree.
    """
    claim = store.get_claim(claim_id)
    if claim is None:
        return False
    if claim.contested or store.contradictions(claim_id):
        return True
    return any(change.previous_status == "contested" for change in store.status_changes(claim_id=claim_id))


def claim_decision(store: EvidenceStore, claim_id: str) -> str | None:
    found = [item for item in store.decisions() if item.claim_id == claim_id and item.made_by == "human"]
    if not found:
        return None
    return found[-1].rationale


def _cited_sources(store: EvidenceStore, draft: SynthesisDraft) -> tuple[str, ...]:
    """Sources named by a sentence citation or by a contested-claim block."""
    evidence_ids: list[str] = []
    for sentence in draft.sentences:
        evidence_ids.extend(citation.evidence_id for citation in sentence.citations)
    for block in draft.contested:
        evidence_ids.extend(block.evidence_ids)
    ids: list[str] = []
    for evidence_id in evidence_ids:
        record = store.get_evidence(evidence_id)
        if record is not None:
            ids.append(record.source_id)
    return tuple(dict.fromkeys(ids))


def _agent_prose(draft: SynthesisDraft) -> str:
    parts = [sentence.text for sentence in draft.sentences]
    parts.extend(draft.limitations)
    for block in draft.contested:
        parts.append(block.position_for)
        parts.append(block.position_against)
    return "\n".join(parts)


def _unquoted(text: str) -> str:
    return _QUOTED.sub(" ", text)


def _has_hedge(text: str) -> bool:
    lowered = text.lower()
    return any(token in lowered for token in _HEDGES)


def _lane(reasons: tuple[str, ...]) -> Lane:
    if any(reason in _BLOCK for reason in reasons):
        return Lane.BLOCK_OR_STOP
    if any(reason in _FLAG for reason in reasons):
        return Lane.FLAG
    return Lane.PASS_AND_LOG


def critic_reason_lines(reviews: object) -> tuple[str, ...]:
    """Lines a report can show for Critic reviews that did not accept.

    ``reviews`` is the list stored on the run and on a ``draft_review_failed``
    card. Accepting reviews are skipped. The wording here is spelling-neutral
    so it can sit in the UK English report beside the Critic's own note.
    """
    if not isinstance(reviews, (list, tuple)):
        return ()
    lines: list[str] = []
    for review in reviews:
        if not isinstance(review, dict) or review.get("accept"):
            continue
        revision = review.get("revision", "")
        verdict = review.get("verdict", "decline")
        reasons = review.get("reasons")
        issues = review.get("issues")
        if isinstance(reasons, list):
            for reason in reasons:
                lines.append(f"Revision {revision} ({verdict}): {reason}")
        if isinstance(issues, list):
            for issue in issues:
                lines.append(f"Revision {revision} issue: {issue}")
    return tuple(dict.fromkeys(str(item) for item in lines))


def _review_line(critic_accepted: bool, human_edited: bool = False) -> str:
    if critic_accepted:
        return "accepted."
    if human_edited:
        return (
            "the researcher replaced the draft text by hand after the Critic declined it. "
            "Code checked the edited draft. The Critic did not review it."
        )
    return "the researcher accepted this draft with flags. The Critic did not accept it."

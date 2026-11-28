"""Claim grades. Code assigns the grade. A critic score cannot change it.

High needs at least ``min_independent_sources`` independent T1 or T2 sources
at or above the credibility cutoff, and no contradiction. T3 never
counts. A contested claim cannot be High, including one whose contradiction a
human decision settled while keeping the claim contested. Legacy sources with no tier still
count, so records written before tiering keep their meaning.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol

from krios.evidence_store import EvidenceStore, Source, Stance
from krios.governance.reasons import ReasonCode


class Thresholds(Protocol):
    """The three numbers the gate reads. ``SufficiencyConfig`` satisfies this."""

    min_independent_sources: int
    min_credibility: float
    allow_unresolved_contradictions: bool


class Grade(str, Enum):
    """Claim confidence. Only High can carry a finding."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    LOW_MED = "Low-Med"


@dataclass
class GradeResult:
    """Grade for one claim, plus the counts the gate used."""

    claim_id: str
    grade: Grade
    independent_sources: int
    unresolved_contradictions: int
    contested: bool
    flagged: bool
    carries_finding: bool
    sufficient: bool
    reasons: list[str] = field(default_factory=list)
    reason_codes: list[ReasonCode] = field(default_factory=list)
    # True when a human decision resolved the contradiction and kept the claim
    # contested. The claim is contested, but no pair is waiting on a card.
    decision_recorded: bool = False


#: Status the engine writes when a decision keeps the claim contested.
KEPT_CONTESTED = "contested"
DECISION_RECORDED_REASON = "contested, decision recorded"


def decision_kept_contested(store: EvidenceStore, claim_id: str) -> bool:
    """True when a human decision on this claim kept it contested.

    The engine records that as a claim-level RESEARCHER_DECISION status change
    from ``contested`` to ``contested``. Status changes are append-only, so the
    flag cannot be lost when the contradiction rows are marked resolved.
    """
    return any(
        change.reason_code == ReasonCode.RESEARCHER_DECISION.value
        and change.made_by == "human"
        and change.source_id is None
        and change.previous_status == "contested"
        and change.new_status == KEPT_CONTESTED
        for change in store.status_changes(claim_id=claim_id)
    )


def grade_claim(store: EvidenceStore, claim_id: str, config: Thresholds) -> GradeResult:
    """Grade one claim from the store. This does not read any critic score."""
    claim = store.get_claim(claim_id)
    if claim is None:
        raise KeyError(claim_id)
    primary, secondary, t3_only = _support_groups(store, claim_id, config)
    unresolved = len(store.contradictions(claim_id=claim_id, unresolved_only=True))
    decided = decision_kept_contested(store, claim_id)
    contested = (unresolved > 0 and not config.allow_unresolved_contradictions) or decided
    contest_reason = (
        f"{unresolved} unresolved contradiction(s)" if unresolved else DECISION_RECORDED_REASON
    )
    codes: list[ReasonCode] = []
    reasons: list[str] = []

    if claim.is_conceptual:
        grade = Grade.LOW
        reasons.append("conceptual claim")
    elif contested and len(primary) >= 2:
        # Three sources with a contradiction, or two, stay below High.
        grade = Grade.MEDIUM
        reasons.append(contest_reason)
    elif contested:
        grade = Grade.LOW
        reasons.append(contest_reason)
    elif len(primary) >= config.min_independent_sources:
        grade = Grade.HIGH
    elif len(primary) >= 2:
        grade = Grade.MEDIUM
        reasons.append(
            f"{len(primary)} independent credible supporting source(s); "
            f"need {config.min_independent_sources}"
        )
    elif len(primary) < 2 and len(primary | secondary) >= 2:
        grade = Grade.LOW_MED
        reasons.append("medium count reached only via forecast or secondary sources")
    else:
        grade = Grade.LOW
        reasons.append(
            f"{len(primary)} independent credible supporting source(s); "
            f"need {config.min_independent_sources}"
        )
        if t3_only and not primary and not secondary:
            codes.append(ReasonCode.TIER3_ONLY)
            reasons.append("supported only by T3 sources")

    # Contested is a flag, not another reason code. The contradiction stays
    # on the claim after a human decision unless the policy says to clear it
    # (``[loops] decided_contradictions = "clear"``).
    carries = grade is Grade.HIGH and not contested
    # A contested claim is never High. The branches above already prevent it.
    if contested and grade is Grade.HIGH:
        grade = Grade.MEDIUM
        carries = False
    flagged = grade is not Grade.HIGH or contested
    sufficient = carries and not reasons
    return GradeResult(
        claim_id=claim_id,
        grade=grade,
        independent_sources=len(primary),
        unresolved_contradictions=unresolved,
        contested=contested,
        flagged=flagged,
        carries_finding=carries,
        sufficient=sufficient,
        reasons=reasons,
        reason_codes=codes,
        decision_recorded=decided,
    )


def _support_groups(
    store: EvidenceStore, claim_id: str, config: Thresholds
) -> tuple[set[str], set[str], bool]:
    """Return primary groups, secondary-or-forecast groups, and whether any T3 supports."""
    primary: set[str] = set()
    secondary: set[str] = set()
    saw_t3 = False
    for record in store.evidence_for_claim(claim_id):
        if record.branch_pruned or not record.committed:
            continue
        if record.stance is not Stance.SUPPORTS:
            continue
        if record.credibility < config.min_credibility:
            continue
        source = store.get_source(record.source_id)
        if source is None or not _source_counts(source, config):
            if source is not None and source.tier == "T3" and source.status == "admitted":
                saw_t3 = True
            continue
        group = source.independence_group or source.id
        if source.contribution in {"secondary", "forecast"}:
            secondary.add(group)
        else:
            primary.add(group)
    return primary, secondary, saw_t3


def _source_counts(source: Source, config: Thresholds) -> bool:
    """True when this source may count toward the three-source rule."""
    if source.status != "admitted":
        return False
    if source.tier == "T3":
        return False
    if source.tier not in {None, "T1", "T2"}:
        return False
    if (
        source.credibility is not None
        and source.credibility < config.min_credibility
        and not source.cutoff_waived
    ):
        return False
    return True

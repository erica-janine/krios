"""Escalation from Shuriken to the human researcher.

An agent does not resolve consequential issues itself. Insufficient evidence,
unresolved contradictions, ambiguity, and judgment calls are packaged as
escalations for the human, who stays responsible for interpretation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from krios.shuriken.state import WorkingState
from krios.sufficiency import SufficiencyReport


class EscalationReason(str, Enum):
    """Why the agent is handing a decision to the human."""

    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNRESOLVED_CONTRADICTION = "unresolved_contradiction"
    AMBIGUITY = "ambiguity"
    JUDGMENT_CALL = "judgment_call"


@dataclass
class Escalation:
    """A single item the human must decide on."""

    reason: EscalationReason
    summary: str
    claim_id: str | None = None
    evidence_ids: list[str] = field(default_factory=list)


def collect_escalations(state: WorkingState, report: SufficiencyReport | None = None) -> list[Escalation]:
    """Build escalations from open gaps and a failed sufficiency report."""
    out: list[Escalation] = []
    for gap in state.unresolved_gaps():
        try:
            reason = EscalationReason(gap.kind)
        except ValueError:
            reason = EscalationReason.JUDGMENT_CALL
        if gap.kind == "contradiction":
            reason = EscalationReason.UNRESOLVED_CONTRADICTION
        out.append(Escalation(reason=reason, summary=gap.description, claim_id=gap.claim_id))
    if report is not None:
        for a in report.insufficient:
            reason = (
                EscalationReason.UNRESOLVED_CONTRADICTION
                if a.unresolved_contradictions
                else EscalationReason.INSUFFICIENT_EVIDENCE
            )
            out.append(Escalation(reason=reason, summary="; ".join(a.reasons), claim_id=a.claim_id))
    return out


def present(escalations: list[Escalation]) -> str:
    """Render escalations for the human. TODO: richer UI / interactive review."""
    if not escalations:
        return "No escalations."
    lines = ["Items requiring researcher judgment:"]
    for i, e in enumerate(escalations, 1):
        claim = f" [claim {e.claim_id}]" if e.claim_id else ""
        lines.append(f"{i}. ({e.reason.value}){claim} {e.summary}")
    return "\n".join(lines)

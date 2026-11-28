"""KRIOS governance: deterministic sufficiency (stop) check.

This rule is code, not LLM judgment, so the stopping condition is inspectable
and configurable. A key claim is sufficient when it grades High: at least three
independent, credible T1 or T2 sources and no unresolved contradiction.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from krios.evidence_store import EvidenceStore
from krios.governance.grades import grade_claim


@dataclass(frozen=True)
class SufficiencyConfig:
    """Configurable thresholds. Defaults are placeholders pending calibration."""

    min_independent_sources: int = 3
    min_credibility: float = 0.6
    allow_unresolved_contradictions: bool = False


@dataclass
class ClaimAssessment:
    """Sufficiency result for one claim."""

    claim_id: str
    independent_sources: int
    unresolved_contradictions: int
    sufficient: bool
    reasons: list[str] = field(default_factory=list)
    grade: str | None = None
    contested: bool = False
    carries_finding: bool = False
    flagged: bool = False


@dataclass
class SufficiencyReport:
    """Sufficiency result across all key claims."""

    assessments: list[ClaimAssessment]

    @property
    def sufficient(self) -> bool:
        """True only if there is at least one key claim and all are sufficient."""
        return bool(self.assessments) and all(a.sufficient for a in self.assessments)

    @property
    def insufficient(self) -> list[ClaimAssessment]:
        """Assessments that failed the rule."""
        return [a for a in self.assessments if not a.sufficient]


def assess_claim(store: EvidenceStore, claim_id: str, config: SufficiencyConfig) -> ClaimAssessment:
    """Apply the sufficiency rule to a single claim."""
    result = grade_claim(store, claim_id, config)
    return ClaimAssessment(
        claim_id=claim_id,
        independent_sources=result.independent_sources,
        unresolved_contradictions=result.unresolved_contradictions,
        sufficient=result.sufficient,
        reasons=list(result.reasons),
        grade=result.grade.value,
        contested=result.contested,
        carries_finding=result.carries_finding,
        flagged=result.flagged,
    )


def check_sufficiency(store: EvidenceStore, config: SufficiencyConfig | None = None) -> SufficiencyReport:
    """Apply the sufficiency rule to every key claim in the store."""
    config = config or SufficiencyConfig()
    return SufficiencyReport([assess_claim(store, c.id, config) for c in store.claims(key_only=True)])

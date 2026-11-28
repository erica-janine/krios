"""Decision cards and the intake scope check.

Module 6 names the conditions that stop a run for a person. Each one becomes
a card: the claim, the grade, the uncertainty, the evidence, the options.
The controller writes the card. An agent does not.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from enum import Enum

PUBLIC_SCOPE = "public scholarly sources"

# Researcher-facing card text stays clear of American-only spellings.
# The words below do not differ from American English.
HANDOFF_NOTE = "Ready for synthesis. Graded claims are handed to the Synthesizer."
REPORT_NOTE = "The report is written from committed evidence. Grades match the code."
DRAFT_HOLD_NOTE = (
    "The draft still fails review after two revisions. No finding was released."
)
DRAFT_HOLD_OPTIONS = (
    "human_edit releases your replacement draft (JSON, from --draft-file or "
    "--draft-text) after the same citation, grade, and accounting checks, labelled "
    "human-edited and flagged. accept_flagged releases the last draft, flagged. "
    "rerun drafts again. end stops the run with no finding."
)
BUDGET_NOTE = (
    "A budget or cap was reached. The run saved its state and did not write a finding."
)

_OUT_OF_SCOPE = re.compile(
    r"\b("
    r"licensed|paywalled|university library|confidential|under nda|personal data|"
    r"home address|phone number|medical record|classified"
    r")\b",
    re.IGNORECASE,
)


class Trigger(str, Enum):
    """Module 6 intervention triggers. The controller picks one. An agent does not."""

    PLAN_APPROVAL = "plan_approval"
    AMBIGUOUS_OR_OUT_OF_SCOPE = "ambiguous_or_out_of_scope"
    SUSPECT_CONTENT = "suspect_content"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    GENUINE_CONTRADICTION = "genuine_contradiction"
    DISPUTED_TIER = "disputed_tier"
    DRAFT_REVIEW_FAILED = "draft_review_failed"
    POLICY_OR_PRIVACY = "policy_or_privacy"
    BUDGET_OR_CAP = "budget_or_cap"
    RETRACTION_AFTER_USE = "retraction_after_use"


class CardMode(str, Enum):
    """How the card waits. Wait and stop pause the run. A review card may not."""

    WAIT = "wait"
    REVIEW_QUEUE = "review_queue"
    STOP = "stop"


@dataclass
class DecisionCard:
    """One bounded card. ``choice`` stays empty until a person records a reason."""

    id: str
    trigger: str
    mode: str
    uncertainty: str
    options: tuple[str, ...]
    claim_id: str | None = None
    grade: str | None = None
    evidence_ids: tuple[str, ...] = ()
    excerpts: tuple[str, ...] = ()
    source_id: str | None = None
    brief: dict[str, object] | None = None
    # Critic draft reviews that led to this card. Empty for every other trigger.
    # Each item has revision, draft_id, accept, verdict, reasons, issues, cited.
    critic_reviews: tuple[dict[str, object], ...] = ()
    status: str = "open"
    choice: str | None = None
    reason: str | None = None
    blocking: bool = True
    # Parts of the question the frozen plan does not cover. Empty for every
    # trigger other than plan approval, and empty when the plan covers them.
    uncovered_question_parts: tuple[str, ...] = ()
    # Set when a new contradicting source reopens a claim the researcher
    # already decided. The text is the earlier decision.
    prior_decision: str | None = None

    def to_dict(self) -> dict[str, object]:
        """JSON-ready form. Tuples become lists."""
        return {
            "id": self.id,
            "trigger": self.trigger,
            "mode": self.mode,
            "uncertainty": self.uncertainty,
            "options": list(self.options),
            "claim_id": self.claim_id,
            "grade": self.grade,
            "evidence_ids": list(self.evidence_ids),
            "excerpts": list(self.excerpts),
            "source_id": self.source_id,
            "brief": self.brief,
            "critic_reviews": [dict(item) for item in self.critic_reviews],
            "status": self.status,
            "choice": self.choice,
            "reason": self.reason,
            "blocking": self.blocking,
            "uncovered_question_parts": list(self.uncovered_question_parts),
            "prior_decision": self.prior_decision,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> DecisionCard:
        """Rebuild a card from ``state.json``."""
        brief = raw.get("brief")
        reviews = raw.get("critic_reviews", [])
        return cls(
            id=str(raw["id"]),
            trigger=str(raw["trigger"]),
            mode=str(raw["mode"]),
            uncertainty=str(raw["uncertainty"]),
            options=tuple(str(item) for item in raw.get("options", [])),  # type: ignore[union-attr]
            claim_id=_optional_str(raw.get("claim_id")),
            grade=_optional_str(raw.get("grade")),
            evidence_ids=tuple(str(item) for item in raw.get("evidence_ids", [])),  # type: ignore[union-attr]
            excerpts=tuple(str(item) for item in raw.get("excerpts", [])),  # type: ignore[union-attr]
            source_id=_optional_str(raw.get("source_id")),
            brief=brief if isinstance(brief, dict) else None,
            critic_reviews=tuple(item for item in reviews if isinstance(item, dict))
            if isinstance(reviews, list)
            else (),
            status=str(raw.get("status", "open")),
            choice=_optional_str(raw.get("choice")),
            reason=_optional_str(raw.get("reason")),
            blocking=bool(raw.get("blocking", True)),
            uncovered_question_parts=_string_tuple(raw.get("uncovered_question_parts")),
            prior_decision=_optional_str(raw.get("prior_decision")),
        )


@dataclass
class RunView:
    """What ``krios status`` prints. It is a projection, not a second store."""

    phase: str
    question: str
    plan_version: int | None
    plan_approved: bool
    plan_hash: str | None
    plan_scope: str | None
    steps: int
    carries_finding: bool
    cards: list[dict[str, object]] = field(default_factory=list)
    grades: list[dict[str, object]] = field(default_factory=list)
    handoff_note: str = ""
    report: str = ""
    # Envelope lines are empty until ``view`` fills them. Status prints them
    # so a researcher can see an auto-approval without reading the log.
    envelope_lines: tuple[str, ...] = ()
    stopped: bool = False
    notice: str = ""


def text_out_of_scope(text: str) -> bool:
    """True when text asks for personal, licensed, or confidential material."""
    return _OUT_OF_SCOPE.search(text) is not None


def plan_content_hash(plan: dict[str, object]) -> str:
    """Hash the versioned plan. Approval does not change the hash. A revision does."""
    payload = {
        "version": plan["version"],
        "change_reason": plan["change_reason"],
        "draft": plan["draft"],
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    return str(value)


def _string_tuple(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    return tuple(str(item) for item in value if str(item).strip())

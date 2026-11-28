"""Typed agent outputs.

Malformed output is rejected. Nothing here fills in a missing field, strips a
code fence, or drops an unexpected key. A ``route``, a ``grade``, or any other
extra field fails validation, so a model cannot steer the controller by adding
one.
"""

from __future__ import annotations

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class SchemaError(ValueError):
    """The model output is not the schema. It was not repaired."""


class AdapterQuery(BaseModel):
    """One query aimed at one allowlisted adapter."""

    model_config = ConfigDict(extra="forbid")

    element_id: str = Field(min_length=1)
    adapter: Literal["openalex", "zotero"]
    query: str = Field(min_length=1)


class ResearchPlanDraft(BaseModel):
    """A candidate plan. Code scores it. The model does not set that score."""

    model_config = ConfigDict(extra="forbid")

    plan_id: str = Field(min_length=1)
    sub_questions: list[str] = Field(default_factory=list)
    key_claims: list[str] = Field(min_length=1)
    queries: list[AdapterQuery] = Field(default_factory=list)
    inclusion_criteria: list[str] = Field(default_factory=list)
    exclusion_criteria: list[str] = Field(default_factory=list)
    expected_evidence_types: list[str] = Field(default_factory=list)
    scope: str = Field(min_length=1)
    rationale: str = Field(min_length=1)
    # Verbatim spans of the question. Code drops any span that is not in the
    # question. An empty list means the model did not name the parts.
    question_parts: list[str] = Field(default_factory=list)


class PlanBatch(BaseModel):
    """The Researcher's reply: one or more candidate plans."""

    model_config = ConfigDict(extra="forbid")

    plans: list[ResearchPlanDraft] = Field(min_length=1)


class FollowUpProposal(BaseModel):
    """Targeted queries after the gate says Continue."""

    model_config = ConfigDict(extra="forbid")

    queries: list[AdapterQuery] = Field(min_length=1)
    scope: str = Field(min_length=1)
    reason: str = Field(min_length=1)


class PlanScoreOutput(BaseModel):
    """Critic plan score. Empty ``element_ids`` is kept so code can discard it."""

    model_config = ConfigDict(extra="forbid")

    relevance: float = Field(ge=0, le=1)
    element_ids: list[str] = Field(default_factory=list)
    note: str = ""


class TierChallengeOutput(BaseModel):
    """A downward challenge or a flag. There is no field for a grade or a route."""

    model_config = ConfigDict(extra="forbid")

    proposed_tier: Literal["T1", "T2", "T3"]
    action: Literal["lower", "flag", "keep"]
    excerpt_ids: list[str] = Field(default_factory=list)
    rationale: str = ""


class BriefOutput(BaseModel):
    """Positions and moderators. ``ruling`` is accepted only so code can drop it."""

    model_config = ConfigDict(extra="forbid")

    competing_claims: list[str] = Field(min_length=1)
    likely_reasons: list[str] = Field(min_length=1)
    settling_evidence: str = Field(min_length=1)
    excerpt_ids: list[str] = Field(default_factory=list)
    ruling: str | None = None


class DraftReviewOutput(BaseModel):
    """Draft review. A grade or a route is an extra field and fails validation.

    ``excerpt_ids`` cites evidence records. ``claim_ids`` cites claims. A review
    that cites neither is discarded by the caller. ``issues`` lists the
    problems the Critic found. ``note`` summarizes them. Both may be empty
    when the review accepts the draft.
    """

    model_config = ConfigDict(extra="forbid")

    accept: bool
    excerpt_ids: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    note: str = ""


class DraftCitation(BaseModel):
    """One committed evidence record and the locator copied from the store."""

    model_config = ConfigDict(extra="forbid")

    evidence_id: str = Field(min_length=1)
    locator: str = Field(min_length=1)


class DraftSentence(BaseModel):
    """One claim sentence. The grade is shown. Code decides whether it matches."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    claim_id: str = Field(min_length=1)
    grade: Literal["High", "Medium", "Low", "Low-Med"]
    contested: bool
    carries_finding: bool
    hedged: bool
    citations: list[DraftCitation] = Field(min_length=1)


class ContestedClaim(BaseModel):
    """Both positions. ``human_decision`` is copied from the store, or null."""

    model_config = ConfigDict(extra="forbid")

    claim_id: str = Field(min_length=1)
    position_for: str = Field(min_length=1)
    position_against: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=2)
    human_decision: str | None = None


class SynthesisDraft(BaseModel):
    """Cited draft. There is no route field and no field that sets a grade."""

    model_config = ConfigDict(extra="forbid")

    draft_id: str = Field(min_length=1)
    sentences: list[DraftSentence] = Field(min_length=1)
    contested: list[ContestedClaim] = Field(default_factory=list)
    limitations: list[str] = Field(min_length=1)


def parse_model(text: str, model: type[BaseModel]) -> BaseModel:
    """Parse ``text`` as one JSON object of ``model``.

    A Markdown fence, a preface, or an extra field is a failure.
    """
    try:
        payload = json.loads(text.strip())
    except json.JSONDecodeError as exc:
        raise SchemaError("agent output is not JSON") from exc
    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        raise SchemaError("agent output does not match the schema") from exc


def element_ids(draft: ResearchPlanDraft) -> tuple[str, ...]:
    """Stable ids the Critic has to cite. The model does not invent the prefixes."""
    ids: list[str] = []
    for index, _text in enumerate(draft.sub_questions):
        ids.append(f"sq-{draft.plan_id}-{index}")
    for index, _text in enumerate(draft.key_claims):
        ids.append(f"claim-{draft.plan_id}-{index}")
    for query in draft.queries:
        ids.append(query.element_id)
    for index, _text in enumerate(draft.inclusion_criteria):
        ids.append(f"inc-{draft.plan_id}-{index}")
    for index, _text in enumerate(draft.exclusion_criteria):
        ids.append(f"exc-{draft.plan_id}-{index}")
    for index, _text in enumerate(draft.expected_evidence_types):
        ids.append(f"evtype-{draft.plan_id}-{index}")
    return tuple(ids)

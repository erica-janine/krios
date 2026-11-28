"""Extractor-Evaluator output schema.

Malformed output is rejected. Nothing in this module fills in missing fields,
strips a code fence, or drops an unexpected key.
"""

from __future__ import annotations

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class ExtractorSchemaError(ValueError):
    """The model output is not the schema. It was not repaired."""


class CredibilityInputs(BaseModel):
    """Inputs the model may propose. Code does not apply them to the score."""

    model_config = ConfigDict(extra="forbid")

    peer_reviewed: bool | None = None
    venue_indexed: bool | None = None
    disclosed_methods: bool | None = None


class ExtractorOutput(BaseModel):
    """One evidence candidate. Extra keys, including a grade or a route, fail."""

    model_config = ConfigDict(extra="forbid")

    claim: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)
    locator: str = Field(min_length=1)
    stance: Literal["supports", "contradicts", "neutral"]
    proposed_tier: Literal["T1", "T2", "T3"]
    credibility_inputs: CredibilityInputs
    rationale: str = Field(min_length=1)


def parse_extractor_output(text: str) -> ExtractorOutput:
    """Parse ``text`` as one JSON object. Whitespace around it is ignored.

    A Markdown fence, a preface, or an extra field is a failure.
    """
    try:
        payload = json.loads(text.strip())
    except json.JSONDecodeError as exc:
        raise ExtractorSchemaError("extractor output is not JSON") from exc
    try:
        return ExtractorOutput.model_validate(payload)
    except ValidationError as exc:
        raise ExtractorSchemaError("extractor output does not match the schema") from exc

"""Short-term working memory for a single Shuriken run.

Working state is deliberately small: the question, the current plan, recent
tool observations, and open gaps. Durable records (sources, evidence, claims,
contradictions, searches, decisions) live in the long-term structured store
(:mod:`krios.evidence_store`), not here, and not in conversation history.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Action(str, Enum):
    """The ten actions the agent can take inside the loop."""

    INTERPRET_QUESTION = "interpret_question"
    BUILD_PLAN = "build_plan"
    GENERATE_QUERIES = "generate_queries"
    RETRIEVE_SOURCES = "retrieve_sources"
    EVALUATE_SOURCES = "evaluate_sources"
    EXTRACT_EVIDENCE = "extract_evidence"
    TRIANGULATE = "triangulate"
    IDENTIFY_GAPS = "identify_gaps"
    FOLLOW_UP_SEARCH = "follow_up_search"
    SYNTHESIZE = "synthesize"


@dataclass
class PlanItem:
    """A topic, concept, or claim the research plan intends to investigate."""

    id: str
    kind: str  # "topic" | "concept" | "claim"
    description: str
    is_key_claim: bool = False


@dataclass
class ResearchPlan:
    """Structured plan produced by interpreting the question."""

    items: list[PlanItem] = field(default_factory=list)

    @property
    def key_claim_ids(self) -> list[str]:
        """IDs of the claims that the sufficiency rule must cover."""
        return [i.id for i in self.items if i.kind == "claim" and i.is_key_claim]


@dataclass
class Observation:
    """A raw tool result.

    Observations are NOT evidence. Evidence is only created by an explicit
    extract-and-evaluate step that writes an EvidenceRecord to the store.
    """

    action: Action
    payload: Any
    note: str = ""


@dataclass
class Gap:
    """An open issue: missing evidence, contradiction, ambiguity, or judgment call."""

    kind: str  # "insufficient_evidence" | "contradiction" | "ambiguity" | "judgment_call"
    description: str
    claim_id: str | None = None
    resolved: bool = False


@dataclass
class WorkingState:
    """Short-term working state for one run of the loop."""

    question: str
    interpretation: str | None = None
    plan: ResearchPlan = field(default_factory=ResearchPlan)
    recent_observations: list[Observation] = field(default_factory=list)
    open_gaps: list[Gap] = field(default_factory=list)
    step: int = 0
    max_recent: int = 10

    def observe(self, obs: Observation) -> None:
        """Record an observation, keeping only the most recent ``max_recent``."""
        self.recent_observations.append(obs)
        if len(self.recent_observations) > self.max_recent:
            self.recent_observations = self.recent_observations[-self.max_recent :]

    def unresolved_gaps(self) -> list[Gap]:
        """Gaps still open."""
        return [g for g in self.open_gaps if not g.resolved]

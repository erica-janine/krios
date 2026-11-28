"""KRIOS Shuriken: an evidence-governed multi-agent research system.

Shuriken is the first component on the KRIOS platform. A code controller runs
four agents: Researcher, Extractor-Evaluator, Critic, and Synthesizer. The
name comes from Thane Krios's M-4 Shuriken in *Mass Effect*.
"""

from krios.shuriken.escalation import (
    Escalation,
    EscalationReason,
    collect_escalations,
    present,
)
from krios.shuriken.loop import LoopResult, Outcome, ResearchLoop
from krios.shuriken.state import (
    Action,
    Gap,
    Observation,
    PlanItem,
    ResearchPlan,
    WorkingState,
)

__all__ = [
    "Action",
    "Escalation",
    "EscalationReason",
    "Gap",
    "LoopResult",
    "Observation",
    "Outcome",
    "PlanItem",
    "ResearchLoop",
    "ResearchPlan",
    "WorkingState",
    "collect_escalations",
    "present",
]

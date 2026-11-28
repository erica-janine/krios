"""Earlier Shuriken loop skeleton.

Question runs live in :mod:`krios.shuriken.controller`. This module remains
the ReAct-shaped outline and still refuses to invent an action. The CLI does
not call it.

Goal -> Plan -> Act -> Observe -> Evaluate -> Update -> Continue / Escalate / Stop

Shuriken is the four-agent system (Researcher, Extractor-Evaluator, Critic,
Synthesizer) under a code controller. Action implementations here are still
TODO. Based on ReAct (Yao et al., 2023, https://arxiv.org/abs/2210.03629).
Tool results are observations, not evidence: evidence only enters the store
via an explicit extraction/evaluation step. The stop decision is deterministic
(:mod:`krios.sufficiency`); anything an agent should not decide alone is
escalated (:mod:`krios.shuriken.escalation`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from krios.evidence_store import EvidenceStore
from krios.llm import LLMClient
from krios.run_log import RunLog
from krios.shuriken.escalation import Escalation, collect_escalations
from krios.shuriken.state import Action, Observation, WorkingState
from krios.shuriken.tools.retrieve import Retriever
from krios.shuriken.tools.search import SearchTool
from krios.sufficiency import SufficiencyConfig, check_sufficiency


class Outcome(str, Enum):
    """Result of evaluating one iteration."""

    CONTINUE = "continue"
    ESCALATE = "escalate"
    STOP = "stop"


@dataclass
class LoopResult:
    """Final result of a run."""

    outcome: Outcome
    steps: int
    escalations: list[Escalation] = field(default_factory=list)


class ResearchLoop:
    """Skeleton of the Shuriken controller. Action implementations are TODO."""

    def __init__(
        self,
        llm: LLMClient,
        search: SearchTool,
        retriever: Retriever,
        store: EvidenceStore,
        config: SufficiencyConfig | None = None,
        run_log: RunLog | None = None,
        max_steps: int = 20,
    ) -> None:
        self.llm = llm
        self.search = search
        self.retriever = retriever
        self.store = store
        self.config = config or SufficiencyConfig()
        self.log = run_log or RunLog()
        self.max_steps = max_steps

    def run(self, question: str) -> LoopResult:
        """Run the loop for ``question`` until Stop or Escalate."""
        state = WorkingState(question=question)
        self.log.record("goal", question=question)
        self.act(state, Action.INTERPRET_QUESTION)
        self.act(state, Action.BUILD_PLAN)

        while state.step < self.max_steps:
            state.step += 1
            action = self.plan_next(state)
            obs = self.act(state, action)
            state.observe(obs)
            self.update(state, obs)
            outcome = self.evaluate(state)
            self.log.record("evaluate", step=state.step, outcome=outcome.value)
            if outcome is Outcome.STOP:
                self.act(state, Action.SYNTHESIZE)
                return LoopResult(Outcome.STOP, state.step)
            if outcome is Outcome.ESCALATE:
                return LoopResult(Outcome.ESCALATE, state.step, self._escalations(state))

        # Step budget exhausted without sufficiency: hand to the human.
        return LoopResult(Outcome.ESCALATE, state.step, self._escalations(state))

    def plan_next(self, state: WorkingState) -> Action:
        """Choose the next action. TODO: LLM-guided, constrained by workflow rules."""
        raise NotImplementedError

    def act(self, state: WorkingState, action: Action) -> Observation:
        """Execute one of the ten actions. TODO: implement each action."""
        self.log.record("act", action=action.value, step=state.step)
        raise NotImplementedError(f"Action {action.value} not implemented yet")

    def update(self, state: WorkingState, obs: Observation) -> None:
        """Update working state and the store from an observation. TODO."""
        raise NotImplementedError

    def evaluate(self, state: WorkingState) -> Outcome:
        """Deterministic Continue / Escalate / Stop decision."""
        report = check_sufficiency(self.store, self.config)
        if report.sufficient and not state.unresolved_gaps():
            return Outcome.STOP
        if any(g.kind in {"ambiguity", "judgment_call"} for g in state.unresolved_gaps()):
            return Outcome.ESCALATE
        return Outcome.CONTINUE

    def _escalations(self, state: WorkingState) -> list[Escalation]:
        return collect_escalations(state, check_sufficiency(self.store, self.config))

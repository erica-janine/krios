"""Shuriken agents.

The Researcher proposes plans. The Extractor-Evaluator turns observations
into evidence. The Critic scores, challenges, reviews drafts, and writes
contradiction briefs. The Synthesizer writes a cited draft from committed
evidence. Model ids for all four are in the policy file.
"""

from krios.shuriken.agents.critic import Critic, DraftReviewVerdict, TierChallengeVerdict
from krios.shuriken.agents.extractor import ExtractionResult, ExtractorEvaluator
from krios.shuriken.agents.researcher import Researcher, code_score_for
from krios.shuriken.agents.synthesizer import Synthesizer

__all__ = [
    "Critic",
    "DraftReviewVerdict",
    "ExtractionResult",
    "ExtractorEvaluator",
    "Researcher",
    "Synthesizer",
    "TierChallengeVerdict",
    "code_score_for",
]

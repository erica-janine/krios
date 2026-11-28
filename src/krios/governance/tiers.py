"""Source tiers and the metadata ceiling.

T1 outranks T2, which outranks T3. A proposal above the ceiling is rejected.
Preprints and working papers cannot receive a T1 ceiling.
"""

from __future__ import annotations

from enum import Enum

from krios.evidence_store import Source
from krios.policy import Policy


class Tier(str, Enum):
    """What a source is allowed to do."""

    T1 = "T1"
    T2 = "T2"
    T3 = "T3"


_RANK = {Tier.T1: 3, Tier.T2: 2, Tier.T3: 1}

_PREPRINT = {"preprint", "arxiv-preprint"}
_WORKING = {"working-paper"}
_BOOK = {"book", "scholarly-book"}
_INSTITUTION = {"standard", "regulator-report", "inquiry", "analyst"}
_PRACTITIONER = {"news", "blog", "practitioner", "trade-press", "case"}
_PEER_REVIEWED = {"journal-article", "conference-paper", "meta-analysis", "review"}


def tier_rank(tier: Tier | str) -> int:
    """Higher rank means more privileged. T1 is 3."""
    return _RANK[Tier(tier)]


def exceeds_ceiling(proposed: Tier | str, ceiling: Tier | str) -> bool:
    """True when ``proposed`` is more privileged than ``ceiling`` allows."""
    return tier_rank(proposed) > tier_rank(ceiling)


def ceiling_for(source: Source, policy: Policy) -> Tier:
    """Ceiling from metadata. Missing metadata defaults to the policy's T3 ceiling.

    A preprint or working paper is capped even if a caller sets ``peer_reviewed``.
    """
    kind = (source.work_type or "").strip().lower()
    if kind in _PREPRINT:
        return Tier(policy.tiers.preprint_ceiling)
    if kind in _WORKING:
        return Tier(policy.tiers.working_paper_ceiling)
    if kind in _BOOK:
        return Tier(policy.tiers.scholarly_book_ceiling)
    if kind in _PRACTITIONER:
        return Tier.T3
    if kind in _PEER_REVIEWED and source.peer_reviewed:
        return Tier.T1
    if kind in _INSTITUTION:
        return Tier.T2
    if source.peer_reviewed:
        return Tier.T1
    return Tier(policy.tiers.missing_metadata_ceiling)


def initial_tier(source: Source, ceiling: Tier) -> Tier:
    """Tier assigned before any agent proposal.

    Institutional sources whose methods may be undisclosed start at T3, under
    a T2 ceiling, so an agent can propose T2 but cannot start at T2 by default.
    Every other decisive type starts at its ceiling.
    """
    kind = (source.work_type or "").strip().lower()
    if kind in _INSTITUTION and ceiling is Tier.T2:
        return Tier.T3
    return ceiling

"""Deterministic credibility score.

The weights are provisional. The same inputs always produce the same score,
and the score stays inside 0..1. A failed venue check cannot clear the cutoff:
that is the retired VENUE_CHECK code, folded into BELOW_CUTOFF.
"""

from __future__ import annotations

from krios.evidence_store import Source
from krios.policy import Policy


def score_credibility(source: Source, policy: Policy) -> float:
    """Score ``source`` from metadata. Retracted sources score 0."""
    if source.is_retracted:
        return 0.0
    weights = policy.credibility
    score = 0.0
    if source.peer_reviewed:
        score += weights.weight_peer_review
    if source.venue_indexed:
        score += weights.weight_venue
    elif source.venue and source.venue_indexed is None:
        # A named venue that has not been checked gets half the venue weight.
        score += weights.weight_venue * 0.5
    if _has_date(source.published_at):
        # Provisional: a parseable date earns the recency weight. The currency
        # window, when set, handles staleness separately.
        score += weights.weight_recency
    if _is_independent(source):
        score += weights.weight_independence
    else:
        score += weights.weight_independence * 0.25
    if source.venue_indexed is False:
        score = min(score, weights.cutoff - 0.01)
    return max(0.0, min(1.0, score))


def _has_date(value: str | None) -> bool:
    if not value:
        return False
    text = value[:10]
    parts = text.split("-")
    if len(parts) != 3:
        return False
    year, month, day = parts
    return len(year) == 4 and year.isdigit() and month.isdigit() and day.isdigit()


def _is_independent(source: Source) -> bool:
    """A source is independent unless it shares a group with other sources."""
    return source.independence_group is None or source.independence_group == source.id

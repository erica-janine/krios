"""Deterministic clocks and a projection used to replay a run.

A replay feeds the same inputs through a fresh store with a clock and id
sequence that start at the same origin. The projection compares routing,
status changes, grades, and log events, which is what must match.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from krios.evidence_store import EvidenceStore


class DeterministicClock:
    """Timestamps that advance one second per call from a fixed origin."""

    def __init__(self, origin: datetime | None = None) -> None:
        self._instant = origin or datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self) -> str:
        """Return the current instant, then move one second forward."""
        stamp = self._instant.isoformat()
        self._instant += timedelta(seconds=1)
        return stamp

    def peek(self) -> str:
        """Return the next instant without moving the clock."""
        return self._instant.isoformat()

    def jump_past(self, instant: datetime) -> None:
        """Make the next stamp strictly later than ``instant``.

        Used when the saved clock is behind timestamps already in the log.
        """
        if instant.tzinfo is None:
            instant = instant.replace(tzinfo=timezone.utc)
        nxt = instant + timedelta(seconds=1)
        if nxt > self._instant:
            self._instant = nxt


class SequenceIds:
    """Ids of the form ``id-0001``. Two sequences started together match."""

    def __init__(self, start: int = 0) -> None:
        if start < 0:
            raise ValueError("start must be zero or more")
        self._n = start

    def __call__(self) -> str:
        self._n += 1
        return f"id-{self._n:04d}"

    @property
    def issued(self) -> int:
        """How many ids this sequence has already handed out."""
        return self._n

    def advance_to(self, issued: int) -> None:
        """Move the counter forward so the next id is past ``issued``.

        A crash can leave ``state.json`` behind the ids already written to
        the store and the event log. Resume uses this so the next id does
        not collide with one that was already used. The counter never moves
        backward.
        """
        if issued < 0:
            raise ValueError("issued must be zero or more")
        if issued > self._n:
            self._n = issued


def read_events(path: str | Path) -> list[dict[str, Any]]:
    """Read a JSONL run log."""
    file = Path(path)
    if not file.is_file():
        return []
    events: list[dict[str, Any]] = []
    for line in file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            events.append(json.loads(line))
    return events


def project_run(store: EvidenceStore, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Governance projection of a store plus its run log.

    Source retrieval timestamps are omitted. Status-change timestamps are
    included because the replay clock makes them part of the decision record.
    """
    return {
        "sources": [
            {
                "id": source.id,
                "status": source.status,
                "tier": source.tier,
                "tier_ceiling": source.tier_ceiling,
                "doi": source.doi,
            }
            for source in store.sources()
        ],
        "claims": [
            {
                "id": claim.id,
                "grade": claim.grade,
                "contested": claim.contested,
                "flagged": claim.flagged,
                "carries_finding": claim.carries_finding,
            }
            for claim in store.claims()
        ],
        "status_changes": [
            {
                "id": change.id,
                "reason_code": change.reason_code,
                "made_by": change.made_by,
                "previous_status": change.previous_status,
                "new_status": change.new_status,
                "source_id": change.source_id,
                "claim_id": change.claim_id,
                "reversal": change.reversal,
                "lane": change.lane,
                "note": change.note,
                "created_at": change.created_at,
            }
            for change in store.status_changes()
        ],
        "events": events,
    }

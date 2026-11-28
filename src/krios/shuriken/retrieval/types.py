"""Normalized retrieval records.

Adapters return these. They are observations. They become store rows only
when the governance engine admits them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from krios.evidence_store import Source


@dataclass(frozen=True)
class AdapterFailure:
    """An adapter that did not load.

    ``reason`` names the cause. It does not include a secret or an email address.
    """

    name: str
    reason: str


@dataclass
class RetrievedWork:
    """One normalized source plus any text the adapter could see."""

    source: Source
    text: str = ""
    adapter: str = ""


class SourceAdapter(Protocol):
    """A read-only source of normalized works."""

    name: str

    def search(self, query: str, *, limit: int = 10) -> list[RetrievedWork]:
        """Return up to ``limit`` works for ``query``."""

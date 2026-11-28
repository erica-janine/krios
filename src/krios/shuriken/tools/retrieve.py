"""Shuriken document retrieval interface.

Scholarly metadata adapters live in ``krios.shuriken.retrieval``.
Fetching HTML or PDF full text is still to be done.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class RetrievedDocument:
    """Full content of a candidate source. An observation, not evidence."""

    url: str
    text: str
    title: str = ""
    publisher: str = ""
    published_at: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)


class Retriever(ABC):
    """Abstract document retriever. HTML and PDF adapters are not built yet."""

    @abstractmethod
    def retrieve(self, url: str) -> RetrievedDocument:
        """Fetch and return the document at ``url``."""

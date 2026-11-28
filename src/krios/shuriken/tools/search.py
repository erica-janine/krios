"""Shuriken search tool interface.

OpenAlex and Zotero search live in ``krios.shuriken.retrieval``.
This module remains the thin observation type used by the controller.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SearchResult:
    """A candidate source returned by a search. An observation, not evidence."""

    url: str
    title: str
    snippet: str = ""


class SearchTool(ABC):
    """Abstract public-source search. Scholarly adapters are in ``krios.shuriken.retrieval``."""

    name: str = "search"

    @abstractmethod
    def search(self, query: str, *, limit: int = 10) -> list[SearchResult]:
        """Return candidate sources for ``query``."""

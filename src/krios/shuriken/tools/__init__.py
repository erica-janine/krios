"""Shuriken tool interfaces.

OpenAlex and Zotero adapters live in ``krios.shuriken.retrieval``. API keys
are read from the environment and are not stored in this repo.
"""

from krios.shuriken.tools.retrieve import RetrievedDocument, Retriever
from krios.shuriken.tools.search import SearchResult, SearchTool

__all__ = [
    "RetrievedDocument",
    "Retriever",
    "SearchResult",
    "SearchTool",
]

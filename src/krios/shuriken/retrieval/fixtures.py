"""Fixture adapters for tests and for ``krios run --fixtures``.

The works are synthetic. This module does not open a socket.
"""

from __future__ import annotations

import json
from dataclasses import fields
from pathlib import Path

from krios.evidence_store import Source
from krios.shuriken.retrieval.types import RetrievedWork, SourceAdapter


class FixtureAdapter:
    """Return scripted works for a query. Records every call."""

    def __init__(self, name: str, by_query: dict[str, list[RetrievedWork]]) -> None:
        self.name = name
        self.by_query = by_query
        self.calls: list[str] = []

    def search(self, query: str, *, limit: int = 10) -> list[RetrievedWork]:
        """Return up to ``limit`` works. An unknown query returns an empty list."""
        self.calls.append(query)
        return list(self.by_query.get(query, []))[:limit]


def load_fixture_adapters(path: str | Path) -> list[SourceAdapter]:
    """Load adapters from a JSON object keyed by adapter name.

    Each value is a list of ``{"query", "text", "source"}`` objects. ``source``
    uses evidence-store field names. Unknown fields are rejected.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("fixture file must be a JSON object of adapters")
    adapters: list[SourceAdapter] = []
    known = {item.name for item in fields(Source)}
    for name, rows in raw.items():
        if not isinstance(rows, list):
            raise ValueError(f"fixture adapter {name} must be a list")
        by_query: dict[str, list[RetrievedWork]] = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"fixture row in {name} must be an object")
            source_raw = row.get("source")
            if not isinstance(source_raw, dict):
                raise ValueError(f"fixture row in {name} needs a source object")
            extra = set(source_raw) - known
            if extra:
                raise ValueError(f"unknown source fields: {sorted(extra)}")
            query = row.get("query")
            if not isinstance(query, str) or not query:
                raise ValueError(f"fixture row in {name} needs a query")
            text = row.get("text", "")
            if not isinstance(text, str):
                raise ValueError(f"fixture text in {name} must be a string")
            work = RetrievedWork(source=Source(**source_raw), text=text, adapter=str(name))
            by_query.setdefault(query, []).append(work)
        adapters.append(FixtureAdapter(str(name), by_query))
    return adapters

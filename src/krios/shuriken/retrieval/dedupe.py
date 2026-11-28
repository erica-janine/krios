"""Collapse works that P1 would count once.

The predicates live in ``krios.governance.identity``. Same DOI, same work id,
same independence group, or a preprint whose published DOI is in the batch
become one record. The published, peer-reviewed, OpenAlex copy is preferred
for metadata. A retraction on any copy is kept. A Zotero citekey is kept.
The longer text is kept so a preprint PDF is not thrown away when the
published record has only an abstract. That text choice is a retrieval
convenience. Tier ceilings still come from the preferred metadata.
"""

from __future__ import annotations

from dataclasses import replace

from krios.governance.identity import same_work
from krios.shuriken.retrieval.types import RetrievedWork, SourceAdapter

_PREPRINT = {"preprint", "arxiv-preprint"}


def dedupe_works(works: list[RetrievedWork]) -> list[RetrievedWork]:
    """Return one work per P1 identity group, in first-seen order.

    Links are transitive. A preprint that points at a published DOI and a
    Zotero copy of that DOI land in one group even when the preprint and the
    Zotero copy would not match each other on their own.
    """
    parent = list(range(len(works)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    for index, work in enumerate(works):
        for earlier in range(index):
            if same_work(work.source, works[earlier].source):
                parent[find(index)] = find(earlier)
    groups: dict[int, list[RetrievedWork]] = {}
    order: list[int] = []
    for index, work in enumerate(works):
        root = find(index)
        if root not in groups:
            groups[root] = []
            order.append(root)
        groups[root].append(work)
    return [_merge(groups[root]) for root in order]


class MultiAdapterSearch:
    """Search every adapter and dedupe the combined list."""

    def __init__(self, adapters: list[SourceAdapter]) -> None:
        self.adapters = adapters

    def search(self, query: str, *, limit: int = 10) -> list[RetrievedWork]:
        found: list[RetrievedWork] = []
        for adapter in self.adapters:
            found.extend(adapter.search(query, limit=limit))
        return dedupe_works(found)


def _merge(group: list[RetrievedWork]) -> RetrievedWork:
    if len(group) == 1:
        return group[0]
    base = min(group, key=_rank)
    source = replace(base.source)
    source.is_retracted = any(item.source.is_retracted for item in group)
    source.citekey = _first(item.source.citekey for item in group)
    source.published_doi = _first(item.source.published_doi for item in group)
    source.author = source.author or _first(item.source.author for item in group)
    source.venue = source.venue or _first(item.source.venue for item in group)
    source.doi = source.doi or _first(item.source.doi for item in group)
    if any(item.source.doi_resolves is True for item in group):
        source.doi_resolves = True
    if (source.work_type or "") in _PREPRINT:
        source.peer_reviewed = False
    elif any(item.source.peer_reviewed is True for item in group):
        source.peer_reviewed = True
    openalex_id = _first(
        item.source.work_id
        for item in group
        if item.adapter == "openalex" and item.source.work_id
    )
    if openalex_id:
        source.work_id = openalex_id
    text = max((item.text for item in group), key=len)
    return RetrievedWork(source=source, text=text, adapter=base.adapter)


def _rank(work: RetrievedWork) -> tuple[int, int, int, int]:
    source = work.source
    preprint = (source.work_type or "") in _PREPRINT
    return (
        0 if source.peer_reviewed else 1,
        0 if not preprint else 1,
        0 if work.adapter == "openalex" else 1,
        0 if source.doi else 1,
    )


def _first(values: object) -> str | None:
    if not isinstance(values, list) and not hasattr(values, "__iter__"):
        return None
    for value in values:  # type: ignore[union-attr]
        if isinstance(value, str) and value.strip():
            return value
    return None

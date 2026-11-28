"""Zotero Web API v3.

``ZOTERO_API_KEY`` and ``ZOTERO_LIBRARY_ID`` are read from the environment
when the factory is used. ``ZOTERO_LIBRARY_TYPE`` is ``user`` (the default)
or ``group``. The adapter itself takes the values as arguments so tests can
pass fixtures without exporting secrets. The key is sent only as the
``Zotero-API-Key`` header.

The ``q`` parameter ANDs every word, and the default ``qmode`` searches only
title, creator, and year. A multi-word research query therefore returns an
empty list even when the library holds the papers. This adapter sends
``qmode=everything`` and one request per content term, then merges by item
key. ``everything`` adds attachment full text. It still does not search the
abstract field. That is a limit of the Web API.

Zotero is the curated library, not the peer-review authority. A journal
article from Zotero alone does not set ``peer_reviewed``. OpenAlex metadata
wins when the two are merged. A tag named ``retracted`` sets the retraction
flag. A citation key is read from ``citationKey`` or from a ``Citation Key:``
line in ``extra``.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

from krios import __version__
from krios.evidence_store import Source
from krios.http import HttpTransport
from krios.shuriken.retrieval.errors import RetrievalError
from krios.shuriken.retrieval.normalize import format_authors, normalize_doi
from krios.shuriken.retrieval.relevance import zotero_terms
from krios.shuriken.retrieval.types import RetrievedWork

_CITEKEY = re.compile(r"(?im)^citation key:\s*(\S+)\s*$")
_PUBLISHED_DOI = re.compile(r"(?im)^published doi:\s*(\S+)\s*$")

_TYPE_MAP = {
    "journalarticle": "journal-article",
    "conferencepaper": "conference-paper",
    "preprint": "preprint",
    "book": "book",
    "booksection": "book",
    "thesis": "working-paper",
    "manuscript": "working-paper",
    "report": "report",
    "webpage": "blog",
    "blogpost": "blog",
    "newspaperarticle": "news",
    "magazinearticle": "trade-press",
    "document": "practitioner",
}

_SKIP_TYPES = {"attachment", "note", "annotation"}


def zotero_library_type(explicit: str | None = None) -> str:
    """``user`` or ``group``. Unset means a user library. Never a hardcoded id."""
    raw = explicit if explicit is not None else os.environ.get("ZOTERO_LIBRARY_TYPE", "user")
    kind = raw.strip().lower()
    if kind in {"", "user"}:
        return "user"
    if kind == "group":
        return "group"
    raise RetrievalError("ZOTERO_LIBRARY_TYPE must be user or group")


def zotero_credentials(
    *,
    api_key: str | None = None,
    library_id: str | None = None,
) -> tuple[str, str]:
    """Resolve the library key and id. Never returns a hardcoded secret."""
    key = (api_key if api_key is not None else os.environ.get("ZOTERO_API_KEY", "")).strip()
    library = (library_id if library_id is not None else os.environ.get("ZOTERO_LIBRARY_ID", "")).strip()
    missing = [
        name
        for name, value in (("ZOTERO_API_KEY", key), ("ZOTERO_LIBRARY_ID", library))
        if not value
    ]
    if missing:
        raise RetrievalError(f"{', '.join(missing)} is not set")
    return key, library


class ZoteroAdapter:
    """Search one user or group library. Network access goes through ``transport`` only."""

    name = "zotero"

    def __init__(
        self,
        transport: HttpTransport,
        *,
        api_key: str,
        library_id: str,
        library_type: str = "user",
        api_base: str = "https://api.zotero.org",
    ) -> None:
        self.transport = transport
        self.api_key = api_key.strip()
        self.library_id = library_id.strip()
        self.library_type = zotero_library_type(library_type)
        if not self.api_key or not self.library_id:
            raise RetrievalError("ZOTERO_API_KEY and ZOTERO_LIBRARY_ID are required")
        self.api_base = api_base.rstrip("/")

    def search(self, query: str, *, limit: int = 10) -> list[RetrievedWork]:
        if limit < 1:
            raise RetrievalError("limit must be at least 1")
        terms = zotero_terms(query)
        if not terms and query.strip():
            terms = [query.strip()]
        found: dict[str, RetrievedWork] = {}
        # Each term is its own request. Zotero would AND them in one ``q``.
        per_page = str(min(25, max(limit, 1)))
        for term in terms:
            for work in self._fetch(term, per_page):
                key = work.source.work_id or work.source.doi or work.source.title
                if key and key not in found:
                    found[key] = work
        ranked = sorted(
            found.values(),
            key=lambda work: (
                -_term_hits(work, terms),
                work.source.title.lower(),
                work.source.work_id or "",
            ),
        )
        return ranked[:limit]

    def _fetch(self, term: str, per_page: str) -> list[RetrievedWork]:
        kind = "groups" if self.library_type == "group" else "users"
        response = self.transport.request(
            "GET",
            f"{self.api_base}/{kind}/{self.library_id}/items",
            headers={
                "Zotero-API-Key": self.api_key,
                "Zotero-API-Version": "3",
                "user-agent": f"KRIOS-Shuriken/{__version__}",
            },
            params={"q": term, "qmode": "everything", "format": "json", "limit": per_page},
        )
        if response.status >= 400:
            raise RetrievalError(f"Zotero request failed with status {response.status}")
        try:
            payload = json.loads(response.body)
        except json.JSONDecodeError as exc:
            raise RetrievalError("Zotero response was not JSON") from exc
        if not isinstance(payload, list):
            raise RetrievalError("Zotero response was not a list of items")
        works: list[RetrievedWork] = []
        for item in payload:
            if not isinstance(item, dict):
                continue
            normalized = normalize_zotero_item(
                item, library_id=self.library_id, library_type=self.library_type
            )
            if normalized is not None:
                works.append(normalized)
        return works


def normalize_zotero_item(
    item: dict[str, Any],
    *,
    library_id: str,
    library_type: str = "user",
) -> RetrievedWork | None:
    """Map one Zotero item. Notes and attachments are skipped."""
    data = item.get("data") if isinstance(item.get("data"), dict) else item
    if not isinstance(data, dict):
        return None
    item_type = (_as_str(data.get("itemType")) or "").lower()
    if item_type in _SKIP_TYPES:
        return None
    tags = _tags(data.get("tags"))
    work_type = _TYPE_MAP.get(item_type)
    if "preprint" in tags:
        work_type = "preprint"
    doi = normalize_doi(_as_str(data.get("DOI")) or _as_str(data.get("doi")))
    extra = _as_str(data.get("extra")) or ""
    published = _published_doi(extra)
    key = _as_str(data.get("key")) or _as_str(item.get("key"))
    url = _as_str(data.get("url")) or (f"https://doi.org/{doi}" if doi else None)
    if not url and key:
        kind = "groups" if library_type == "group" else "users"
        url = f"https://api.zotero.org/{kind}/{library_id}/items/{key}"
    creators = _creators(data.get("creators"))
    source = Source(
        url=url or "",
        title=_as_str(data.get("title")) or "",
        publisher=_as_str(data.get("publisher")) or _as_str(data.get("publicationTitle")) or "",
        published_at=_as_str(data.get("date")),
        author=format_authors(creators) or None,
        work_type=work_type,
        venue=_as_str(data.get("publicationTitle")),
        peer_reviewed=False if work_type == "preprint" else None,
        is_retracted="retracted" in tags,
        doi=doi,
        work_id=f"zotero:{key}" if key else None,
        doi_resolves=None,
        published_doi=published,
        citekey=_citekey(data, extra),
    )
    return RetrievedWork(source=source, text=_as_str(data.get("abstractNote")) or "", adapter="zotero")


def _citekey(data: dict[str, Any], extra: str) -> str | None:
    for field in ("citationKey", "citekey"):
        value = _as_str(data.get(field))
        if value:
            return value
    match = _CITEKEY.search(extra)
    return match.group(1) if match else None


def _published_doi(extra: str) -> str | None:
    match = _PUBLISHED_DOI.search(extra)
    if not match:
        return None
    return normalize_doi(match.group(1))


def _creators(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    names: list[str] = []
    for creator in value:
        if not isinstance(creator, dict):
            continue
        if creator.get("creatorType") not in (None, "author"):
            continue
        literal = _as_str(creator.get("name"))
        if literal:
            names.append(literal)
            continue
        first = _as_str(creator.get("firstName")) or ""
        last = _as_str(creator.get("lastName")) or ""
        joined = f"{first} {last}".strip()
        if joined:
            names.append(joined)
    return names


def _tags(value: object) -> set[str]:
    tags: set[str] = set()
    if not isinstance(value, list):
        return tags
    for item in value:
        if isinstance(item, dict) and isinstance(item.get("tag"), str):
            tags.add(item["tag"].strip().lower())
        elif isinstance(item, str):
            tags.add(item.strip().lower())
    return tags


def _term_hits(work: RetrievedWork, terms: list[str]) -> int:
    """How many search terms appear in the title, the authors, or the abstract."""
    blob = " ".join(
        part
        for part in (work.source.title, work.source.author, work.text)
        if part
    ).lower()
    return sum(1 for term in terms if term in blob)


def _as_str(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None

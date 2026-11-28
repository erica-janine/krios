"""OpenAlex works adapter.

Public REST, polite pool. The mailto is required and is never hardcoded.
Pass it in, set ``OPENALEX_MAILTO``, or set ``retrieval.openalex_mailto``.
The explicit argument wins, then the environment, then the policy value.
Peer-review is not a field OpenAlex returns. A journal or conference paper
whose primary location is ``publishedVersion`` is treated as peer-reviewed
metadata. A preprint is not. A recognized preprint server is an indexed
venue. An unrecognized repository is unchecked, not a failed venue check.
``doi_resolves`` is true when OpenAlex returned a DOI. That is the metadata
authority's copy of the DOI, not a live request to doi.org.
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
from krios.shuriken.retrieval.types import RetrievedWork

_TYPE_MAP = {
    "article": "journal-article",
    "review": "review",
    "preprint": "preprint",
    "book": "book",
    "book-chapter": "book",
    "dissertation": "working-paper",
    "report": "report",
    "paratext": "practitioner",
    "conference-paper": "conference-paper",
    "proceedings-article": "conference-paper",
    "proceedings": "conference-paper",
}

# A published version of one of these, on a journal or conference source, is
# peer-reviewed metadata. OpenAlex types conference papers as
# ``conference-paper``, which the old map left untyped.
_PEER_TYPES = {
    "article",
    "review",
    "conference-paper",
    "proceedings-article",
    "proceedings",
}
_CONFERENCE_TYPES = {"conference-paper", "proceedings-article", "proceedings"}

# A repository is not a failed venue check. These servers are indexed venues.
# An unrecognized repository stays unchecked (``venue_indexed`` is None).
_INDEXED_REPOSITORIES = (
    "arxiv",
    "biorxiv",
    "medrxiv",
    "chemrxiv",
    "ssrn",
    "psyarxiv",
    "socarxiv",
    "eartharxiv",
    "engrxiv",
    "techrxiv",
    "osf",
    "zenodo",
    "authorea",
    "research square",
    "preprints.org",
)


def openalex_mailto(explicit: str | None = None, *, policy_value: str | None = None) -> str:
    """Resolve the polite-pool address.

    The explicit argument wins, then ``OPENALEX_MAILTO``, then ``policy_value``.
    An empty policy value means unset. The address is not hardcoded.
    """
    if explicit and explicit.strip():
        chosen = explicit.strip()
    else:
        env = os.environ.get("OPENALEX_MAILTO", "").strip()
        if env:
            chosen = env
        elif policy_value and policy_value.strip():
            chosen = policy_value.strip()
        else:
            raise RetrievalError(
                "OpenAlex polite pool needs a mailto. "
                "Set retrieval.openalex_mailto, OPENALEX_MAILTO, or pass --openalex-mailto."
            )
    if not is_polite_pool_address(chosen):
        raise RetrievalError("OpenAlex polite-pool mailto must be an email address.")
    return chosen


def is_polite_pool_address(value: str) -> bool:
    """True when ``value`` has one @ and a dotted domain. It does not check the mailbox."""
    if " " in value or value.count("@") != 1:
        return False
    local, _, domain = value.partition("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


class OpenAlexAdapter:
    """Search ``/works``. Network access goes through ``transport`` only."""

    name = "openalex"

    def __init__(self, transport: HttpTransport, *, mailto: str, api_base: str = "https://api.openalex.org") -> None:
        self.transport = transport
        self.mailto = mailto.strip()
        if not self.mailto:
            raise RetrievalError("OpenAlex polite pool needs a mailto. Set OPENALEX_MAILTO or pass mailto.")
        self.api_base = api_base.rstrip("/")

    def search(self, query: str, *, limit: int = 10) -> list[RetrievedWork]:
        if limit < 1:
            raise RetrievalError("limit must be at least 1")
        per_page = min(limit, 25)
        response = self.transport.request(
            "GET",
            f"{self.api_base}/works",
            headers={"user-agent": f"KRIOS-Shuriken/{__version__} (mailto:{self.mailto})"},
            params={"search": query, "mailto": self.mailto, "per-page": str(per_page)},
        )
        if response.status >= 400:
            raise RetrievalError(f"OpenAlex request failed with status {response.status}")
        try:
            payload = json.loads(response.body)
        except json.JSONDecodeError as exc:
            raise RetrievalError("OpenAlex response was not JSON") from exc
        results = payload.get("results")
        if not isinstance(results, list):
            raise RetrievalError("OpenAlex response has no results list")
        works: list[RetrievedWork] = []
        for item in results[:limit]:
            if isinstance(item, dict):
                works.append(normalize_openalex_work(item))
        return works


def normalize_openalex_work(work: dict[str, Any]) -> RetrievedWork:
    """Map one OpenAlex work object onto the source schema."""
    doi = normalize_doi(_as_str(work.get("doi")) or _nested_str(work.get("ids"), "doi"))
    raw_type = (_as_str(work.get("type")) or "").lower()
    primary = work.get("primary_location") if isinstance(work.get("primary_location"), dict) else {}
    source_info = primary.get("source") if isinstance(primary.get("source"), dict) else {}
    version = (_as_str(primary.get("version")) or "").lower()
    source_type = (_as_str(source_info.get("type")) or "").lower()
    work_type = _TYPE_MAP.get(raw_type, raw_type or None)
    venue = _as_str(source_info.get("display_name")) or ""
    preprint = raw_type == "preprint" or version == "submittedversion"
    if version == "publishedversion":
        preprint = False
    if preprint:
        work_type = "preprint"
    peer_reviewed: bool | None
    venue_indexed: bool | None
    if preprint:
        peer_reviewed = False
        # False would cap credibility under the cutoff. That flag is a failed
        # venue check, and a preprint server is not one.
        if source_type == "repository" and _indexed_repository(venue):
            venue_indexed = True
        else:
            venue_indexed = None
    elif raw_type in _PEER_TYPES and version == "publishedversion" and source_type in {"journal", "conference"}:
        peer_reviewed = True
        venue_indexed = True
        if raw_type in _CONFERENCE_TYPES or source_type == "conference":
            work_type = "conference-paper"
        elif raw_type == "review":
            work_type = "review"
        else:
            work_type = "journal-article"
    else:
        peer_reviewed = None
        venue_indexed = True if source_type == "journal" else None
    authors = _authors(work.get("authorships"))
    year = work.get("publication_year")
    published = _as_str(work.get("publication_date")) or (str(year) if isinstance(year, int) else None)
    url = (
        _as_str(primary.get("landing_page_url"))
        or _nested_str(work.get("open_access"), "oa_url")
        or (f"https://doi.org/{doi}" if doi else None)
        or _as_str(work.get("id"))
        or ""
    )
    openalex_id = _as_str(work.get("id"))
    source = Source(
        url=url,
        title=_as_str(work.get("display_name")) or "",
        publisher=_as_str(source_info.get("host_organization_name")) or venue,
        published_at=published,
        author=format_authors(authors) or None,
        work_type=work_type,
        venue=venue or None,
        peer_reviewed=peer_reviewed,
        is_retracted=bool(work.get("is_retracted")),
        venue_indexed=venue_indexed,
        doi=doi,
        work_id=openalex_id,
        doi_resolves=True if doi else None,
        published_doi=_published_doi(work, doi),
    )
    return RetrievedWork(source=source, text=reconstruct_abstract(work.get("abstract_inverted_index")), adapter="openalex")


def _indexed_repository(name: str) -> bool:
    """True when ``name`` is a recognized preprint server, not an unknown host."""
    lowered = name.lower()
    for token in _INDEXED_REPOSITORIES:
        if " " in token or "." in token:
            if token in lowered:
                return True
            continue
        if re.search(rf"\b{re.escape(token)}\b", lowered):
            return True
    return False


def reconstruct_abstract(inverted: object) -> str:
    """Rebuild an OpenAlex inverted abstract. Missing abstracts yield an empty string."""
    if not isinstance(inverted, dict):
        return ""
    positions: list[tuple[int, str]] = []
    for word, indexes in inverted.items():
        if not isinstance(word, str) or not isinstance(indexes, list):
            continue
        for index in indexes:
            if isinstance(index, int):
                positions.append((index, word))
    positions.sort()
    return " ".join(word for _, word in positions)


def _published_doi(work: dict[str, Any], own_doi: str | None) -> str | None:
    locations = work.get("locations")
    if not isinstance(locations, list):
        return None
    for location in locations:
        if not isinstance(location, dict):
            continue
        if (_as_str(location.get("version")) or "").lower() != "publishedversion":
            continue
        candidate = normalize_doi(_as_str(location.get("doi")))
        if candidate and candidate != own_doi:
            return candidate
    return None


def _authors(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    names: list[str] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        author = item.get("author")
        if isinstance(author, dict):
            name = _as_str(author.get("display_name"))
            if name:
                names.append(name)
    return names


def _nested_str(value: object, key: str) -> str | None:
    if isinstance(value, dict):
        return _as_str(value.get(key))
    return None


def _as_str(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None

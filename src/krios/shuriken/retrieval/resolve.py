"""Resolve a work that has no DOI, and fetch an abstract when the search had none.

Lookups use OpenAlex and Crossref. An arXiv id, an ACL Anthology id, or an
OpenAlex work id is a verifiable identifier on its own. Semantic Scholar is
not a configured source, so it is not called.

The governance engine still decides admission. This module only reads
bibliographic metadata. A transport error returns no hit. It does not exclude
the source and it does not spend the model budget.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from krios import __version__
from krios.evidence_store import Source
from krios.governance.identity import acl_key, arxiv_key, titles_match
from krios.http import HttpError, HttpTransport, UrllibTransport
from krios.shuriken.retrieval.errors import RetrievalError
from krios.shuriken.retrieval.normalize import format_authors, normalize_doi
from krios.shuriken.retrieval.openalex import reconstruct_abstract

_CROSSREF = "https://api.crossref.org"
_TAG = re.compile(r"<[^>]+>")
_YEAR = re.compile(r"(19|20)\d{2}")


@dataclass(frozen=True)
class ResolvedWork:
    """Identifiers and metadata a title lookup was able to confirm."""

    doi: str | None = None
    openalex_id: str | None = None
    arxiv_id: str | None = None
    acl_id: str | None = None
    author: str | None = None
    published_at: str | None = None
    url: str | None = None
    abstract: str = ""

    def usable(self) -> bool:
        """True when the hit can fill a gap on the stored source."""
        return bool(
            self.doi
            or self.openalex_id
            or self.arxiv_id
            or self.acl_id
            or (self.author and self.author.strip())
            or self.abstract.strip()
        )


def lookup_openalex(
    title: str,
    year: int | None,
    transport: HttpTransport,
    *,
    mailto: str,
    api_base: str = "https://api.openalex.org",
) -> ResolvedWork | None:
    """Search OpenAlex by title and, when known, publication year."""
    if not title.strip() or not mailto.strip():
        return None
    params = {"search": title.strip(), "per-page": "5", "mailto": mailto.strip()}
    if year is not None:
        params["filter"] = f"publication_year:{year}"
    payload = _get_json(
        transport,
        f"{api_base.rstrip('/')}/works",
        params=params,
        headers={"user-agent": f"KRIOS-Shuriken/{__version__} (mailto:{mailto.strip()})"},
    )
    if not isinstance(payload, dict):
        return None
    results = payload.get("results")
    if not isinstance(results, list):
        return None
    for item in results:
        if isinstance(item, dict):
            resolved = _from_openalex(item, title, year)
            if resolved is not None:
                return resolved
    return None


def lookup_crossref(
    title: str,
    year: int | None,
    transport: HttpTransport,
    *,
    api_base: str = _CROSSREF,
) -> ResolvedWork | None:
    """Search Crossref by title and, when known, publication year."""
    if not title.strip():
        return None
    params = {"query.title": title.strip(), "rows": "5"}
    if year is not None:
        params["filter"] = f"from-pub-date:{year}-01-01,until-pub-date:{year}-12-31"
    payload = _get_json(
        transport,
        f"{api_base.rstrip('/')}/works",
        params=params,
        headers={"user-agent": f"KRIOS-Shuriken/{__version__}"},
    )
    message = payload.get("message") if isinstance(payload, dict) else None
    items = message.get("items") if isinstance(message, dict) else None
    if not isinstance(items, list):
        return None
    for item in items:
        if isinstance(item, dict):
            resolved = _from_crossref(item, title, year)
            if resolved is not None:
                return resolved
    return None


def fetch_openalex_abstract(
    source: Source,
    transport: HttpTransport,
    *,
    mailto: str,
    api_base: str = "https://api.openalex.org",
) -> str:
    """Read one OpenAlex work and rebuild ``abstract_inverted_index``."""
    if not mailto.strip():
        return ""
    work_url = _openalex_work_url(source, api_base)
    if work_url is None:
        found = lookup_openalex(_title(source), _year(source), transport, mailto=mailto, api_base=api_base)
        return found.abstract if found is not None else ""
    payload = _get_json(
        transport,
        work_url,
        params={"mailto": mailto.strip()},
        headers={"user-agent": f"KRIOS-Shuriken/{__version__} (mailto:{mailto.strip()})"},
    )
    if not isinstance(payload, dict):
        return ""
    return reconstruct_abstract(payload.get("abstract_inverted_index")).strip()


def fetch_crossref_abstract(
    source: Source,
    transport: HttpTransport,
    *,
    api_base: str = _CROSSREF,
) -> str:
    """Read a Crossref abstract for a source that has a DOI."""
    doi = normalize_doi(source.doi)
    if not doi:
        found = lookup_crossref(_title(source), _year(source), transport, api_base=api_base)
        return found.abstract if found is not None else ""
    payload = _get_json(
        transport,
        f"{api_base.rstrip('/')}/works/{doi}",
        headers={"user-agent": f"KRIOS-Shuriken/{__version__}"},
    )
    message = payload.get("message") if isinstance(payload, dict) else None
    if not isinstance(message, dict):
        return ""
    return _plain_abstract(message.get("abstract"))


def lookup_from_adapters(source: Source, adapters: list[object]) -> ResolvedWork | None:
    """Title-and-year lookup through a live OpenAlex adapter, then Crossref.

    Fixture adapters have no transport, so a test run does not open a socket.
    """
    live = _live_openalex(adapters)
    if live is None:
        return None
    title = _title(source)
    year = _year(source)
    found = _quiet(
        lambda: lookup_openalex(
            title,
            year,
            live.transport,
            mailto=live.mailto,
            api_base=live.api_base,
        )
    )
    if found is not None and found.usable():
        return found
    crossref = _quiet(lambda: lookup_crossref(title, year, _crossref_transport()))
    if crossref is not None and crossref.usable():
        return crossref
    return None


def fetch_abstract_from_adapters(source: Source, adapters: list[object]) -> str:
    """Abstract text from OpenAlex, then Crossref. Empty when neither has one."""
    live = _live_openalex(adapters)
    if live is None:
        return ""
    text = _quiet(
        lambda: fetch_openalex_abstract(
            source,
            live.transport,
            mailto=live.mailto,
            api_base=live.api_base,
        )
    )
    if isinstance(text, str) and text.strip():
        return text.strip()
    crossref = _quiet(lambda: fetch_crossref_abstract(source, _crossref_transport()))
    if isinstance(crossref, str) and crossref.strip():
        return crossref.strip()
    return ""


def _live_openalex(adapters: list[object]):
    for adapter in adapters:
        if getattr(adapter, "name", "") != "openalex":
            continue
        if getattr(adapter, "transport", None) is None:
            continue
        if not getattr(adapter, "mailto", ""):
            continue
        return adapter
    return None


def _crossref_transport() -> UrllibTransport:
    return UrllibTransport(allow_hosts={"api.crossref.org"}, timeout=30.0)


def _quiet(call):
    try:
        return call()
    except (HttpError, RetrievalError, OSError, ValueError, TypeError):
        return None


def _get_json(
    transport: HttpTransport,
    url: str,
    *,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, object] | None:
    response = transport.request("GET", url, headers=headers or {}, params=params)
    if response.status >= 400:
        raise RetrievalError(f"bibliographic request failed with status {response.status}")
    try:
        payload = json.loads(response.body)
    except json.JSONDecodeError as exc:
        raise RetrievalError("bibliographic response was not JSON") from exc
    if not isinstance(payload, dict):
        return None
    return payload


def _from_openalex(work: dict[str, object], title: str, year: int | None) -> ResolvedWork | None:
    name = work.get("display_name")
    if not isinstance(name, str) or not titles_match(title, name):
        return None
    published = _as_str(work.get("publication_date"))
    work_year = work.get("publication_year")
    if isinstance(work_year, int):
        if year is not None and work_year != year:
            return None
        if published is None:
            published = str(work_year)
    elif year is not None and published and not published.startswith(str(year)):
        return None
    doi = normalize_doi(_as_str(work.get("doi")))
    openalex_id = _as_str(work.get("id"))
    blob = json.dumps(work.get("ids"), default=str) if work.get("ids") is not None else ""
    landing = ""
    primary = work.get("primary_location")
    if isinstance(primary, dict):
        landing = _as_str(primary.get("landing_page_url")) or ""
    probe = Source(url=" ".join(part for part in (landing, blob) if part), title=name, doi=doi, work_id=openalex_id)
    arxiv = arxiv_key(probe)
    acl = acl_key(probe)
    authors = _openalex_authors(work.get("authorships"))
    abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
    return ResolvedWork(
        doi=doi,
        openalex_id=openalex_id,
        arxiv_id=arxiv.split(":", 1)[1] if arxiv else None,
        acl_id=acl.split(":", 1)[1] if acl else None,
        author=authors or None,
        published_at=published,
        url=landing or openalex_id,
        abstract=abstract,
    )


def _from_crossref(item: dict[str, object], title: str, year: int | None) -> ResolvedWork | None:
    raw_title = item.get("title")
    name = ""
    if isinstance(raw_title, list) and raw_title and isinstance(raw_title[0], str):
        name = raw_title[0]
    elif isinstance(raw_title, str):
        name = raw_title
    if not name or not titles_match(title, name):
        return None
    published, item_year = _crossref_date(item)
    if year is not None and item_year is not None and item_year != year:
        return None
    doi = normalize_doi(_as_str(item.get("DOI")))
    url = _as_str(item.get("URL")) or ""
    probe = Source(url=url, title=name, doi=doi)
    arxiv = arxiv_key(probe)
    acl = acl_key(probe)
    return ResolvedWork(
        doi=doi,
        arxiv_id=arxiv.split(":", 1)[1] if arxiv else None,
        acl_id=acl.split(":", 1)[1] if acl else None,
        author=_crossref_authors(item.get("author")) or None,
        published_at=published,
        url=url or None,
        abstract=_plain_abstract(item.get("abstract")),
    )


def _openalex_work_url(source: Source, api_base: str) -> str | None:
    base = api_base.rstrip("/")
    work = source.work_id or ""
    match = re.search(r"(W\d+)", work, flags=re.IGNORECASE)
    if match:
        return f"{base}/works/{match.group(1).upper()}"
    doi = normalize_doi(source.doi)
    if doi:
        return f"{base}/works/https://doi.org/{doi}"
    return None


def _openalex_authors(value: object) -> str:
    if not isinstance(value, list):
        return ""
    names: list[str] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        author = item.get("author")
        if isinstance(author, dict):
            name = _as_str(author.get("display_name"))
            if name:
                names.append(name)
    return format_authors(names)


def _crossref_authors(value: object) -> str:
    if not isinstance(value, list):
        return ""
    names: list[str] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        given = _as_str(item.get("given")) or ""
        family = _as_str(item.get("family")) or ""
        name = " ".join(part for part in (given, family) if part).strip()
        if name:
            names.append(name)
    return format_authors(names)


def _crossref_date(item: dict[str, object]) -> tuple[str | None, int | None]:
    issued = item.get("issued")
    parts = issued.get("date-parts") if isinstance(issued, dict) else None
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        year = parts[0][0] if isinstance(parts[0][0], int) else None
        if year is None:
            return None, None
        month = parts[0][1] if len(parts[0]) > 1 and isinstance(parts[0][1], int) else None
        day = parts[0][2] if len(parts[0]) > 2 and isinstance(parts[0][2], int) else None
        if month and day:
            return f"{year:04d}-{month:02d}-{day:02d}", year
        return str(year), year
    return None, None


def _plain_abstract(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(_TAG.sub(" ", value).split())


def _title(source: Source) -> str:
    return source.title or ""


def _year(source: Source) -> int | None:
    if not source.published_at:
        return None
    match = _YEAR.search(source.published_at)
    if not match:
        return None
    return int(match.group(0))


def _as_str(value: object) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None

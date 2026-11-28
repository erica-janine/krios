"""Shared field cleanup for OpenAlex and Zotero.

DOIs are lower-cased and stripped of a resolver prefix so the same work
matches across adapters. A ``synthetic:`` id is preserved. Authors are joined
into the store's single ``author`` field.
"""

from __future__ import annotations

import re

_DOI_PREFIX = re.compile(r"^https?://(?:dx\.)?doi\.org/", re.IGNORECASE)


def normalize_doi(value: str | None) -> str | None:
    """Return a comparable DOI, or None when the value is blank."""
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    text = _DOI_PREFIX.sub("", text)
    if text.lower().startswith("doi:"):
        text = text[4:]
    return text.strip().lower()


def format_authors(names: list[str]) -> str:
    """Join author names with a semicolon. Blank names are dropped."""
    cleaned = [name.strip() for name in names if name and name.strip()]
    return "; ".join(cleaned)


def host_of(url: str) -> str:
    """Hostname of an API base, used as an allowlist entry."""
    from urllib.parse import urlsplit

    host = urlsplit(url).hostname
    if not host:
        raise ValueError(f"API base has no host: {url}")
    return host

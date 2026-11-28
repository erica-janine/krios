"""Duplicate predicates shared by governance and retrieval.

A later copy matches an earlier one when the DOI is the same, the work id is
the same, the arXiv id is the same, the normalized title is the same, the
independence group is the same, or the later copy is an earlier version whose
published DOI is already held. Retrieval dedupe uses the same predicates
before anything is stored. The engine applies them again at admit time, so a
second copy from a later round still cannot count twice.
"""

from __future__ import annotations

import re

from krios.evidence_store import Source

_OPENALEX_ID = re.compile(r"(?:https?://openalex\.org/)?(W\d+)\b", re.IGNORECASE)
_ARXIV_ID = re.compile(
    r"(?:arxiv(?:\.org)?/(?:abs|pdf)/|arxiv[.:])(\d{4}\.\d{4,5})(?:v\d+)?",
    re.IGNORECASE,
)
_PARENS = re.compile(r"\([^)]*\)")
_TITLE_NOISE = re.compile(r"[^a-z0-9\s]")
_TITLE_SPACE = re.compile(r"\s+")
# Shorter than this, a normalized title is too weak to identify a work.
# Four words keeps a placeholder such as "Synthetic study" from collapsing
# distinct fixture records, and still matches a real article title.
_TITLE_MIN_CHARS = 12
_TITLE_MIN_WORDS = 4


def duplicate_reason(candidate: Source, existing: Source) -> str | None:
    """Return the P1 note when ``candidate`` duplicates ``existing``.

    An independence-group match ignores an excluded row, matching
    ``GovernanceEngine`` admission. The note ends with the existing source id.
    Title, DOI, work id, and arXiv matches count even when the earlier row
    was excluded, so a later round does not admit the same work again.
    """
    if candidate.doi and existing.doi and candidate.doi == existing.doi:
        return f"same_doi:{existing.id}"
    left_work = canonical_work_key(candidate.work_id)
    right_work = canonical_work_key(existing.work_id)
    if left_work and right_work and left_work == right_work:
        return f"same_work_id:{existing.id}"
    left_arxiv = arxiv_key(candidate)
    right_arxiv = arxiv_key(existing)
    if left_arxiv and right_arxiv and left_arxiv == right_arxiv:
        return f"same_arxiv:{existing.id}"
    if candidate.published_doi and existing.doi and candidate.published_doi == existing.doi:
        return f"superseded_by_published_version:{existing.id}"
    if titles_match(candidate.title, existing.title):
        return f"same_title:{existing.id}"
    if (
        candidate.independence_group
        and existing.independence_group
        and candidate.independence_group == existing.independence_group
        and existing.status != "excluded"
    ):
        return f"same_independence_group:{existing.id}"
    return None


def canonical_work_key(value: str | None) -> str | None:
    """Fold an OpenAlex URL and a bare ``W`` id onto one key.

    A Zotero key keeps its case. Any other id is compared as stored.
    """
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    lowered = text.lower()
    if lowered.startswith("zotero:"):
        tail = text.split(":", 1)[1].strip()
        return f"zotero:{tail}" if tail else None
    if lowered.startswith("openalex:"):
        text = text.split(":", 1)[1].strip()
        lowered = text.lower()
    if "openalex.org/" in lowered or re.fullmatch(r"W\d+", text, flags=re.IGNORECASE):
        match = _OPENALEX_ID.search(text)
        if match:
            return "openalex:" + match.group(1).upper()
    return text


def arxiv_key(source: Source) -> str | None:
    """arXiv id from a DOI, a URL, or a work id. ``None`` when there is none."""
    blob = " ".join(
        part
        for part in (source.doi, source.url, source.work_id, source.published_doi)
        if part
    )
    match = _ARXIV_ID.search(blob)
    if not match:
        return None
    return "arxiv:" + match.group(1)


def titles_match(left: str | None, right: str | None) -> bool:
    """True when two titles are the same work after light normalization.

    Case, punctuation, and parentheticals are folded. A short title matches a
    longer one when the longer one is that title plus a subtitle after a
    colon. Two different subtitles do not match on the shared head alone.
    A blank or very short title matches nothing.
    """
    full_left = _normalize_title(left)
    full_right = _normalize_title(right)
    if full_left and full_right and full_left == full_right:
        return True
    head_left = _normalize_title(_before_colon(left))
    head_right = _normalize_title(_before_colon(right))
    if full_left and head_right and full_left == head_right and _has_colon(right):
        return True
    if full_right and head_left and full_right == head_left and _has_colon(left):
        return True
    return False


def _before_colon(value: str | None) -> str | None:
    if value is None or ":" not in value:
        return None
    return value.split(":", 1)[0]


def _has_colon(value: str | None) -> bool:
    return bool(value and ":" in value)


def _normalize_title(value: str | None) -> str | None:
    if value is None:
        return None
    text = _PARENS.sub(" ", value.lower())
    text = _TITLE_NOISE.sub(" ", text)
    text = _TITLE_SPACE.sub(" ", text).strip()
    if text.startswith("the "):
        text = text[4:].strip()
    if len(text) < _TITLE_MIN_CHARS or len(text.split()) < _TITLE_MIN_WORDS:
        return None
    return text


def same_work(left: Source, right: Source) -> bool:
    """True when either record would be a duplicate of the other under P1."""
    return duplicate_reason(left, right) is not None or duplicate_reason(right, left) is not None

"""Deterministic topical overlap.

OpenAlex ranks with an unbounded ``relevance_score``. That number is not a
probability, and it is not the credibility cutoff. Code scores a work against
the approved scope, and a source against a claim, by counting distinctive
words. Generic academic words (``uncertainty``, ``communication``, ``user``)
do not count, which is how a sea-level paper can share a query's loose words
and still be off topic.

A reference with no distinctive words does not filter. The bare scope
``public scholarly sources`` is that case, so fixture runs are unchanged.
"""

from __future__ import annotations

import re

_TOKEN = re.compile(r"[a-z0-9]+")
# Two-letter tokens that are real terms, not stray letters.
_SHORT_KEEP = {"ai", "ml"}
_STOP = {
    "a",
    "an",
    "the",
    "of",
    "and",
    "or",
    "on",
    "in",
    "for",
    "to",
    "as",
    "with",
    "from",
    "by",
    "that",
    "this",
    "their",
    "its",
    "be",
    "are",
    "is",
    "was",
    "were",
    "how",
    "what",
    "which",
    "can",
    "may",
    "into",
    "between",
    "both",
    "than",
    "not",
    "via",
    "using",
    "used",
    "based",
    "do",
    "does",
    "did",
    "it",
    "we",
    "they",
    "them",
    "these",
    "those",
    "at",
    "over",
    "under",
    "after",
    "before",
    "within",
    "here",
    "whether",
    "such",
    "also",
    "more",
    "most",
    "other",
    "our",
    "your",
    "but",
    "if",
    "so",
    "about",
    "across",
    "per",
    "vs",
    "versus",
    "only",
    "when",
    "where",
    "who",
    "whom",
    "into",
    "out",
    "up",
    "down",
    "off",
    "then",
    "there",
    "have",
    "has",
    "had",
    "been",
    "being",
    "will",
    "would",
    "should",
    "could",
    "each",
    "any",
    "all",
    "some",
    "no",
    "nor",
    "too",
    "very",
    "just",
    "than",
    "once",
    "same",
}
# Words that show up in almost any research question. They matched the
# sea-level paper to a query about communicating uncertainty.
_GENERIC = {
    "study",
    "studies",
    "effect",
    "effects",
    "impact",
    "impacts",
    "paper",
    "papers",
    "review",
    "reviews",
    "survey",
    "surveys",
    "analysis",
    "approach",
    "approaches",
    "method",
    "methods",
    "result",
    "results",
    "user",
    "users",
    "human",
    "humans",
    "public",
    "scholarly",
    "source",
    "sources",
    "tool",
    "tools",
    "evaluation",
    "evaluations",
    "communication",
    "communications",
    "communicating",
    "communicate",
    "communicates",
    "uncertainty",
    "uncertainties",
    "future",
    "experiment",
    "experiments",
    "experimental",
    "output",
    "outputs",
    "role",
    "roles",
    "toward",
    "towards",
    "new",
    "novel",
    "case",
    "cases",
    "evidence",
    "research",
    "introduction",
    "mitigation",
    "assessment",
    "assessments",
}
_SUFFIXES = ("ation", "tion", "ing", "ed", "es", "s")
# Near-duplicate follow-up queries from live-004 sat just above this.
_NEAR_DUPLICATE = 0.8
# One request per term. Six covers a research query without a burst of calls.
_ZOTERO_TERM_CAP = 6


def stem(token: str) -> str:
    """One suffix, then a 6-character key so calibration and calibrated meet."""
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            token = token[: -len(suffix)]
            break
    if len(token) > 6:
        return token[:6]
    return token


def content_tokens(text: str) -> list[str]:
    """Stemmed content words, in order. Function words are dropped."""
    tokens: list[str] = []
    for raw in _TOKEN.findall(text.lower()):
        if raw in _STOP or raw.isdigit():
            continue
        if len(raw) < 3 and raw not in _SHORT_KEEP:
            continue
        tokens.append(stem(raw))
    return tokens


def distinctive_tokens(text: str) -> list[str]:
    """Content words that can mark a topic. Generic academic words are out."""
    blocked = {stem(word) for word in _GENERIC}
    return [token for token in content_tokens(text) if token not in blocked]


def overlap_count(title: str, text: str, reference: str) -> int | None:
    """How many distinctive reference terms appear in the title or the text.

    ``None`` means the reference has no distinctive terms, so there is nothing
    to filter on.
    """
    wanted = set(distinctive_tokens(reference))
    if not wanted:
        return None
    seen = set(distinctive_tokens(f"{title}\n{text}"))
    return len(wanted & seen)


def on_topic(title: str, text: str, reference: str) -> bool:
    """True when the work shares a distinctive term with ``reference``.

    An empty or generic reference does not exclude anything.
    """
    hits = overlap_count(title, text, reference)
    if hits is None:
        return True
    return hits >= 1


def bears_on_claim(title: str, text: str, claim: str) -> bool:
    """True when the source might bear on ``claim`` and has text to quote.

    Empty text cannot produce a verbatim excerpt, so the model is not called.
    A claim with no distinctive terms is left to the model.
    """
    if not text or not text.strip():
        return False
    return on_topic(title, text, claim)


def queries_near_duplicate(left: str, right: str, *, threshold: float = _NEAR_DUPLICATE) -> bool:
    """True when two queries would retrieve the same literature.

    The score is the Jaccard overlap of their content tokens. Order does not
    matter. The threshold is 0.8, which catches the live-004 rephrasings of
    the same calibration query and leaves a genuinely different query alone.
    """
    a = set(content_tokens(left))
    b = set(content_tokens(right))
    if not a or not b:
        return left.strip().lower() == right.strip().lower()
    return len(a & b) / len(a | b) >= threshold


def zotero_terms(query: str) -> list[str]:
    """Terms to send as separate Zotero ``q`` values.

    The Web API ANDs every word in one ``q``. A multi-word research query
    therefore matches nothing. Surface forms are kept (a trailing plural ``s``
    is stripped) because Zotero matches with ``LIKE``, which does not stem.
    Longer terms go first. At most six terms are returned.
    """
    seen: list[str] = []
    for raw in _TOKEN.findall(query.lower()):
        if raw in _STOP:
            continue
        if len(raw) < 3 and raw not in _SHORT_KEEP:
            continue
        term = raw
        if term.endswith("s") and not term.endswith("ss") and len(term) > 4:
            term = term[:-1]
        if term not in seen:
            seen.append(term)
    shorts = [term for term in seen if term in _SHORT_KEEP or len(term) <= 3]
    longs = sorted((term for term in seen if term not in shorts), key=lambda term: (-len(term), term))
    return (shorts + longs)[:_ZOTERO_TERM_CAP]

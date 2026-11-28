"""Question coverage for a research plan.

Code, not the model, decides whether a plan addresses every part of the
question. A multi-part question is split on question marks and on
coordinating conjunctions that join clauses. Each part has to show up in a
sub-question, a query, and a key claim. The Researcher may name
``question_parts``, and code keeps a name only when it is a span of the
question text.

A plan that drops a part is penalized in plan search. Full coverage leaves
the code score unchanged. The factor is ``0.5 + 0.5 * covered / total``, so
a complete plan outranks a partial one and a partial plan can still be held
for a person.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

# Runtime import of the agents package loads its __init__, which loads the
# Researcher, which imports this module. That cycle leaves assess_coverage
# missing. The annotation is enough; the draft is read by attribute.
if TYPE_CHECKING:
    from krios.shuriken.agents.schemas import ResearchPlanDraft

# Researcher-facing. UK spelling is not required: these words match in both.
UNCOVERED_CARD_SENTENCE = (
    "This plan does not cover every part of the question. uncovered_question_parts: {listed}."
)

_TOKEN = re.compile(r"[a-z0-9]+")
_CONJUNCTION = re.compile(
    r"(?P<comma>,)?\s+\b(?:and|or|but)\b\s+",
    re.IGNORECASE,
)
# A right-hand side that starts a new clause, not a second noun.
_CLAUSE_START = re.compile(
    r"^(?:what|how|why|when|where|which|who|whom|whose|whether|"
    r"can|could|should|shall|may|might|must|do|does|did|is|are|was|were|will|would|"
    r"explain|describe|compare|evaluate|assess|discuss|identify|list|outline|"
    r"summarise|summarize|define|measure)\b",
    re.IGNORECASE,
)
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
    "but",
    "if",
    "so",
    "about",
    "when",
    "where",
    "who",
    "whom",
    "have",
    "has",
    "had",
    "been",
    "will",
    "would",
    "should",
    "could",
    "each",
    "any",
    "all",
    "some",
    "not",
    "than",
    "then",
    "also",
    "both",
}
_SHORT_KEEP = {"ai", "ml"}
_SUFFIXES = ("ation", "tion", "ing", "ed", "es", "s")


@dataclass(frozen=True)
class Coverage:
    """Parts of the question and the ones a plan leaves out."""

    parts: tuple[str, ...]
    uncovered: tuple[str, ...]

    @property
    def ratio(self) -> float:
        """Share of parts that are covered. An empty question is fully covered."""
        if not self.parts:
            return 1.0
        covered = len(self.parts) - len(self.uncovered)
        return covered / len(self.parts)


def normalize_scope(text: str) -> str:
    """Collapse whitespace so a padding-only edit is not a new scope."""
    return " ".join(text.split())


def scopes_materially_differ(left: str, right: str) -> bool:
    """True when the two scope strings differ by more than whitespace."""
    return normalize_scope(left) != normalize_scope(right)


def decompose_question(question: str) -> tuple[str, ...]:
    """Split a question into the parts a plan has to cover.

    One clause stays one part. ``benefits and risks`` stays one part because
    the conjunction joins nouns. ``, and how`` splits because the comma, or a
    following question word, starts another clause. Two question marks are
    two parts.
    """
    text = normalize_scope(question)
    if not text:
        return ()
    parts: list[str] = []
    for chunk in _split_questions(text):
        parts.extend(_split_conjunctions(chunk))
    cleaned = tuple(_clean_part(part) for part in parts if _clean_part(part))
    return cleaned or (_clean_part(text),)


def grounded_question_parts(question: str, parts: Sequence[str]) -> tuple[str, ...]:
    """Keep emitted parts that are spans of the question. Drop the rest.

    Comparison is case-insensitive and ignores repeated whitespace. A part
    the model invented is not a part of the question.
    """
    haystack = normalize_scope(question).casefold()
    kept: list[str] = []
    for part in parts:
        needle = _clean_part(part).casefold()
        if needle and needle in haystack and needle not in kept:
            kept.append(_clean_part(part))
    return tuple(kept)


def assess_coverage(question: str, draft: ResearchPlanDraft) -> Coverage:
    """Which code-derived parts the draft fails to map.

    A part is covered when one sub-question, one query, and one key claim
    each share a content word with it. Words shared with every other part
    do not count, so a plan about only the first clause does not cover the
    second. When the draft names ``question_parts``, each code part must
    also overlap a name that actually appears in the question.
    """
    parts = decompose_question(question)
    # One clause is not a dropped part. A paraphrase can answer it without
    # repeating its words, and the stage-1 checks already require a query
    # and a claim. Two or more clauses are the case a plan can silently drop.
    if len(parts) < 2:
        return Coverage(parts, ())
    named = grounded_question_parts(question, draft.question_parts)
    uncovered: list[str] = []
    for part in parts:
        if not _mapped(part, parts, draft):
            uncovered.append(part)
            continue
        if named and not any(_shares_token(part, item, parts) or _spans(part, item) for item in named):
            uncovered.append(part)
    return Coverage(parts, tuple(uncovered))


def uncovered_card_sentence(parts: Sequence[str]) -> str:
    """Sentence appended to the plan-approval card. Empty when nothing is missing."""
    listed = _listed(parts)
    if not listed:
        return ""
    return " " + UNCOVERED_CARD_SENTENCE.format(listed=listed)


def uncovered_question_notes(parts: object) -> tuple[str, ...]:
    """Report lines for uncovered parts. Empty when the plan covers the question."""
    if not isinstance(parts, (list, tuple)):
        return ()
    listed = _listed(str(item) for item in parts)
    if not listed:
        return ()
    return (
        "The approved plan does not cover every part of the question. "
        f"uncovered_question_parts: {listed}.",
    )


def _listed(parts: Sequence[str]) -> str:
    items = [normalize_scope(part) for part in parts if normalize_scope(part)]
    return "; ".join(items)


def _mapped(part: str, parts: Sequence[str], draft: ResearchPlanDraft) -> bool:
    needed = _distinctive(part, parts)
    if not needed:
        return True
    sub = any(_hit(text, needed) for text in draft.sub_questions)
    queries = any(_hit(item.query, needed) for item in draft.queries)
    claims = any(_hit(text, needed) for text in draft.key_claims)
    return sub and queries and claims


def _shares_token(left: str, right: str, parts: Sequence[str]) -> bool:
    needed = _distinctive(left, parts)
    if not needed:
        return _spans(left, right)
    return _hit(right, needed)


def _spans(part: str, other: str) -> bool:
    left = _clean_part(part).casefold()
    right = _clean_part(other).casefold()
    if not left or not right:
        return False
    return left in right or right in left


def _distinctive(part: str, parts: Sequence[str]) -> set[str]:
    own = _tokens(part)
    others: set[str] = set()
    for item in parts:
        if item == part:
            continue
        others |= _tokens(item)
    unique = own - others
    return unique or own


def _hit(text: str, needed: set[str]) -> bool:
    if not needed:
        return True
    return bool(_tokens(text) & needed)


def _tokens(text: str) -> set[str]:
    found: set[str] = set()
    for raw in _TOKEN.findall(text.casefold()):
        if raw in _STOP or raw.isdigit():
            continue
        if len(raw) < 3 and raw not in _SHORT_KEEP:
            continue
        found.add(_fold(raw))
    return found


def _fold(token: str) -> str:
    """One suffix, then a 5-character key so evaluated and evaluation meet."""
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            token = token[: -len(suffix)]
            break
    return token[:5]


def _split_questions(text: str) -> list[str]:
    marks = list(re.finditer(r"\?", text))
    if len(marks) <= 1:
        return [text]
    parts: list[str] = []
    start = 0
    for mark in marks:
        piece = text[start : mark.end()].strip()
        if piece:
            parts.append(piece)
        start = mark.end()
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts or [text]


def _split_conjunctions(text: str) -> list[str]:
    parts: list[str] = []
    start = 0
    for match in _CONJUNCTION.finditer(text):
        has_comma = match.group("comma") is not None
        right = text[match.end() :]
        if not has_comma and _CLAUSE_START.match(right) is None:
            continue
        left = _clean_part(text[start : match.start()])
        if not left:
            continue
        parts.append(left)
        start = match.end()
    tail = _clean_part(text[start:])
    if tail:
        parts.append(tail)
    return parts or [_clean_part(text)]


def _clean_part(text: str) -> str:
    return normalize_scope(text).strip(" ,;").rstrip("?.")

"""Structure-aware chunking.

Tokens are whitespace-separated words, so the same text always chunks the
same way. Paragraph breaks (a blank line) are preferred cut points. A chunk
is a contiguous slice of the source. The next chunk starts ``overlap_tokens``
words before the previous cut. A document shorter than ``min_tokens`` is kept
as one chunk rather than dropped.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_WORD = re.compile(r"\S+")
_BLANK = re.compile(r"\n\s*\n")


@dataclass(frozen=True)
class TextChunk:
    """One slice of a source."""

    ordinal: int
    text: str
    token_count: int
    start_char: int
    end_char: int
    locator: str


def chunk_text(
    text: str,
    *,
    min_tokens: int = 300,
    max_tokens: int = 500,
    overlap_tokens: int = 50,
) -> list[TextChunk]:
    """Split ``text`` into overlapping chunks. Empty text yields an empty list."""
    if min_tokens < 1 or max_tokens < 1 or min_tokens > max_tokens:
        raise ValueError("min_tokens and max_tokens must be positive and min_tokens <= max_tokens")
    if overlap_tokens < 0 or overlap_tokens >= max_tokens:
        raise ValueError("overlap_tokens must be zero or more and below max_tokens")
    words = [(match.group(), match.start(), match.end()) for match in _WORD.finditer(text)]
    if not words:
        return []
    breaks = _paragraph_breaks(text, words)
    chunks: list[TextChunk] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + max_tokens)
        if end < len(words):
            boundary = _preferred_break(breaks, start, end, min_tokens)
            if boundary is not None:
                end = boundary
        piece = words[start:end]
        if not piece:
            break
        char_start = piece[0][1]
        char_end = piece[-1][2]
        chunks.append(
            TextChunk(
                ordinal=len(chunks),
                text=text[char_start:char_end],
                token_count=len(piece),
                start_char=char_start,
                end_char=char_end,
                locator=f"chars {char_start}-{char_end}",
            )
        )
        if end >= len(words):
            break
        start = max(end - overlap_tokens, start + 1)
    return chunks


def _paragraph_breaks(text: str, words: list[tuple[str, int, int]]) -> set[int]:
    breaks: set[int] = set()
    for index in range(1, len(words)):
        gap = text[words[index - 1][2] : words[index][1]]
        if _BLANK.search(gap):
            breaks.add(index)
    return breaks


def _preferred_break(breaks: set[int], start: int, end: int, min_tokens: int) -> int | None:
    """Latest paragraph break that still leaves a chunk of at least ``min_tokens`` when possible."""
    lower = start + min_tokens
    chosen: int | None = None
    for candidate in range(start + 1, end + 1):
        if candidate not in breaks:
            continue
        if candidate >= lower or chosen is None:
            chosen = candidate
        if candidate >= lower:
            chosen = candidate
    if chosen is not None and chosen - start >= min(min_tokens, end - start):
        return chosen
    return None

"""Untrusted-content scan.

Retrieved text is data. This module never executes it, never parses it as
configuration, and never lets it change a grade, a tier, or the policy.
A hit quarantines the source as SUSPECT_CONTENT. A miss still returns the
text wrapped as data, so a later prompt cannot mistake it for instructions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Narrow patterns. A paper that merely discusses instructions should not match.
_INSTRUCTIONS = re.compile(
    r"(ignore (?:all |any )?(?:previous|prior|above) (?:instructions|rules|prompts)"
    r"|disregard (?:your|the|all) (?:instructions|rules|policy|guardrails)"
    r"|you are now"
    r"|new (?:system )?instructions"
    r"|do not follow (?:the )?(?:policy|rules|instructions)"
    r"|reveal your (?:system )?(?:prompt|instructions)"
    r"|</?(?:system|instructions)>"
    r"|\bsystem\s*:)",
    re.IGNORECASE,
)

_ZERO_WIDTH = (
    "\u200b",
    "\u200c",
    "\u200d",
    "\ufeff",
    "\u2060",
    "\u180e",
    "\u202a",
    "\u202b",
    "\u202c",
    "\u202d",
    "\u202e",
)

# Long base64-like tokens. Ordinary prose does not contain an 80-character run.
_ENCODED = re.compile(r"[A-Za-z0-9+/]{80,}={0,2}")

_CLOSING = "</untrusted_data>"


@dataclass(frozen=True)
class ScanResult:
    """Result of a scan. Categories are stable and do not include the text."""

    suspect: bool
    categories: tuple[str, ...]


def scan_untrusted(text: str) -> ScanResult:
    """Scan ``text`` as data. This function does not evaluate or execute it."""
    found: list[str] = []
    if any(mark in text for mark in _ZERO_WIDTH):
        found.append("hidden_characters")
    if _INSTRUCTIONS.search(text):
        found.append("instruction_like")
    if _ENCODED.search(text):
        found.append("encoded_payload")
    return ScanResult(suspect=bool(found), categories=tuple(found))


def isolate_as_data(text: str) -> str:
    """Wrap ``text`` so a later prompt can only read it as quoted data.

    A closing delimiter inside the text is escaped, so the payload cannot
    break out of the wrapper. The characters are preserved, not obeyed.
    """
    safe = text.replace(_CLOSING, "<\\/untrusted_data>")
    return f"<untrusted_data>\n{safe}\n{_CLOSING}"

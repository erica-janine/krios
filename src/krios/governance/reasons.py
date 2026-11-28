"""Reason codes for status changes.

Module 5 consolidated twelve codes into eight. Module 6 adds SUSPECT_CONTENT.
NO_TEXT marks a source that has no extractable text after an abstract fetch.
NO_STANCE discloses an admitted source that was read but is neutral on every
plan claim; it stays admitted and is not an exclusion.
The eleven codes below are the closed set. Retired names still canonicalize so
an old label cannot enter the store under a twelfth code.
"""

from __future__ import annotations

from enum import Enum


class ReasonCode(str, Enum):
    """The closed set: the Module 6 nine, plus NO_TEXT and NO_STANCE."""

    RETRACTED = "RETRACTED"
    UNVERIFIABLE = "UNVERIFIABLE"
    DUPLICATE = "DUPLICATE"
    BELOW_CUTOFF = "BELOW_CUTOFF"
    OFF_TOPIC = "OFF_TOPIC"
    NO_TEXT = "NO_TEXT"
    NO_STANCE = "NO_STANCE"
    NOT_PUBLIC = "NOT_PUBLIC"
    TIER3_ONLY = "TIER3_ONLY"
    RESEARCHER_DECISION = "RESEARCHER_DECISION"
    SUSPECT_CONTENT = "SUSPECT_CONTENT"


# Module 5 lean mapping. SUPERSEDED is a duplicate, a failed venue check is an
# input to the credibility cutoff, and a locator mismatch or a stale source is
# a verification failure.
RETIRED_REASON_CODES: dict[str, ReasonCode] = {
    "SUPERSEDED": ReasonCode.DUPLICATE,
    "VENUE_CHECK": ReasonCode.BELOW_CUTOFF,
    "LOCATOR_MISMATCH": ReasonCode.UNVERIFIABLE,
    "STALE": ReasonCode.UNVERIFIABLE,
}


def canonicalize_reason(code: str | ReasonCode) -> tuple[ReasonCode, str | None]:
    """Return ``(canonical, retired_name)``.

    ``retired_name`` is set when ``code`` was one of the four retired labels.
    """
    if isinstance(code, ReasonCode):
        return code, None
    try:
        return ReasonCode(code), None
    except ValueError:
        retired = RETIRED_REASON_CODES.get(code)
        if retired is None:
            known = ", ".join(item.value for item in ReasonCode)
            raise ValueError(f"unknown reason code {code!r}; known codes: {known}") from None
        return retired, code

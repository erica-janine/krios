"""KRIOS output-style rules for generated research text.

Project documentation (README, design docs, code comments, checkpoint
outlines) is written in American English. Generated research output
(Shuriken plans, summaries, syntheses, and escalation messages shown to the
researcher) must be written in UK English, because it feeds UK-standard
academic work.

This module holds that convention in one place:

* ``OutputStyle`` carries the target locale and builds the system instruction
  passed to the LLM.
* ``find_us_spellings`` is a small deterministic check that flags common
  American spellings in generated text so they can be corrected or reviewed.
  It flags; it never rewrites quoted evidence, which must stay verbatim.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Common American -> UK spellings likely in research prose. Kept deliberately
# conservative: words that are valid in both (e.g. "program" for software)
# are left out to avoid false positives.
US_TO_UK: dict[str, str] = {
    "analyze": "analyse",
    "analyzed": "analysed",
    "analyzing": "analysing",
    "organize": "organise",
    "organized": "organised",
    "organization": "organisation",
    "organizations": "organisations",
    "organizational": "organisational",
    "prioritize": "prioritise",
    "prioritized": "prioritised",
    "recognize": "recognise",
    "recognized": "recognised",
    "summarize": "summarise",
    "summarized": "summarised",
    "synthesize": "synthesise",
    "synthesized": "synthesised",
    "emphasize": "emphasise",
    "characterize": "characterise",
    "categorize": "categorise",
    "operationalize": "operationalise",
    "conceptualize": "conceptualise",
    "standardize": "standardise",
    "utilize": "utilise",
    "behavior": "behaviour",
    "behaviors": "behaviours",
    "behavioral": "behavioural",
    "favor": "favour",
    "favorable": "favourable",
    "labor": "labour",
    "color": "colour",
    "honor": "honour",
    "center": "centre",
    "centers": "centres",
    "defense": "defence",
    "modeling": "modelling",
    "modeled": "modelled",
    "judgment": "judgement",
}

_WORD = re.compile(r"[A-Za-z]+")


@dataclass(frozen=True)
class OutputStyle:
    """Target language convention for agent output."""

    locale: str = "en-GB"

    def system_instruction(self) -> str:
        """Instruction prepended to LLM calls that produce researcher-facing text."""
        if self.locale != "en-GB":
            return f"Write all output in the {self.locale} language convention."
        return (
            "Write all output in UK (British) English spelling and conventions, "
            "for example 'analyse', 'organisation', 'behaviour', 'centre', "
            "'defence', 'modelling' and 'judgement'. Do not alter quoted source "
            "text, titles or proper names; quote them exactly as written."
        )


def find_us_spellings(text: str) -> list[tuple[str, str]]:
    """Return ``(found, suggested_uk)`` pairs for American spellings in ``text``."""
    hits: list[tuple[str, str]] = []
    for match in _WORD.finditer(text):
        word = match.group(0)
        uk = US_TO_UK.get(word.lower())
        if uk is not None:
            hits.append((word, uk))
    return hits


DEFAULT_OUTPUT_STYLE = OutputStyle()

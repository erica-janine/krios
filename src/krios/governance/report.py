"""Researcher-facing accounting of sources.

The exclusion list is agent-facing, so its wording stays in UK English.
Titles and excerpts are copied verbatim.
"""

from __future__ import annotations

from dataclasses import dataclass

from krios.evidence_store import EvidenceStore


@dataclass(frozen=True)
class Accounting:
    """Retrieved sources against cited sources and reasoned status changes."""

    retrieved: int
    cited: int
    accounted: int
    unaccounted: tuple[str, ...]


def account_sources(store: EvidenceStore, cited_ids: set[str]) -> Accounting:
    """Every source is cited or has a status change with a reason code.

    ``unaccounted`` is empty when nothing was dropped silently.
    """
    missing: list[str] = []
    for source in store.sources():
        if source.id in cited_ids:
            continue
        changes = [change for change in store.status_changes(source_id=source.id) if change.reason_code]
        if not changes:
            missing.append(source.id)
    retrieved = len(store.sources())
    return Accounting(
        retrieved=retrieved,
        cited=len(cited_ids),
        accounted=retrieved - len(missing),
        unaccounted=tuple(missing),
    )


def render_exclusion_list(store: EvidenceStore) -> str:
    """List excluded, corroborative, and pending sources with reason codes."""
    latest: dict[str, str] = {}
    for change in store.status_changes():
        if change.source_id and change.reason_code:
            latest[change.source_id] = change.reason_code
    lines = ["Sources excluded or de-prioritised"]
    for source in store.sources():
        if source.status == "admitted":
            continue
        code = latest.get(source.id, "UNACCOUNTED")
        title = source.title or source.url
        lines.append(f"- {title} ({code})")
    if len(lines) == 1:
        lines.append("- None")
    return "\n".join(lines)

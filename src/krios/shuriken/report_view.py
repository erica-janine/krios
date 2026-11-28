"""Researcher-facing report view, shared by Markdown and HTML.

Grades, citation checks, and source counts stay in ``report``. This module
only reads the store and the draft and arranges them for a reader. Boilerplate
is UK English. Titles, excerpts, and decision notes are copied verbatim.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from urllib.parse import urlsplit

from krios.evidence_store import EvidenceStore, Source
from krios.governance.grades import decision_kept_contested
from krios.policy import Policy
from krios.shuriken.agents.schemas import SynthesisDraft
from krios.shuriken.report import (
    Reconciliation,
    SourceLine,
    _cited_sources,
    _review_line,
    non_cited_sources,
    reconcile,
    skipped_query_limitations,
)
from krios.shuriken.retrieval.normalize import normalize_doi

_DOI_SHAPE = re.compile(r"^10\.\d{4,9}/\S+$")
_YEAR = re.compile(r"\b(\d{4})\b")
_PARTICLES = {
    "al",
    "bin",
    "da",
    "das",
    "de",
    "del",
    "della",
    "den",
    "der",
    "di",
    "dos",
    "du",
    "la",
    "le",
    "st",
    "st.",
    "ten",
    "ter",
    "van",
    "von",
}
_REASON_KEYS = ("critic_reasons", "critic_review", "draft_review", "last_draft_review")
_REASON_FIELDS = ("reasons", "reason", "note", "notes", "rationale")

FLAGGED_RELEASE_NOTE = (
    "The researcher accepted this draft with flags. The claims below are released "
    "and labelled as flagged. They are not official findings."
)
HUMAN_EDITED_RELEASE_NOTE = (
    "The researcher edited this draft by hand after the Critic declined it. Code "
    "checked the citations, grades, and source accounting. The claims below are "
    "released and labelled as flagged. They are not official findings."
)
FLAGGED_SECTION_POINTER = (
    "None. The released claims are listed under Findings and labelled as flagged."
)

# Short definitions for the report. The full rules live in the design doc.
# Each row is (term, meaning, how to use it). Meaning and use concatenate
# with a space to the prose used in the Markdown key.
KEY_TABLE_GROUPS: tuple[tuple[str, tuple[tuple[str, str, str], ...]], ...] = (
    (
        "Source tiers",
        (
            (
                "T1",
                "Peer-reviewed research only.",
                "It can support a finding when it is credible and independent.",
            ),
            (
                "T2",
                "Institutional research with a disclosed methodology. Working papers and "
                "preprints without peer review are capped at T2.",
                "It can support a finding when it is credible and independent.",
            ),
            (
                "T3",
                "Practitioner cases and reporting.",
                "Corroborative only, and never load-bearing on its own.",
            ),
        ),
    ),
    (
        "Claim grades",
        (
            (
                "High",
                "At least three independent T1 or T2 sources converge, with no credible contradiction.",
                "A High claim can carry a finding.",
            ),
            (
                "Medium",
                "Two independent load-bearing sources, or three with a bounded contradiction.",
                "Shown only with a flag.",
            ),
            (
                "Low",
                "A single source, a conceptual claim, or a contested claim.",
                "Shown only with a flag.",
            ),
            (
                "Low-Med",
                "Reaches the Medium count only through forecast or secondary sources.",
                "Never relied on for a finding.",
            ),
        ),
    ),
)

TIER_GRADE_KEY: tuple[tuple[str, str], ...] = tuple(
    (term, f"{meaning} {use}")
    for _group, rows in KEY_TABLE_GROUPS
    for term, meaning, use in rows
)


@dataclass(frozen=True)
class Biblio:
    """One work, as stored. Empty strings mean the field was not recorded."""

    source_id: str
    authors: str
    short_authors: str
    year: str
    title: str
    short_title: str
    venue: str
    tier: str
    doi: str
    doi_url: str
    work_url: str

    def links_markdown(self) -> str:
        """DOI link, plus a second link when the work URL is not a doi.org URL."""
        bits: list[str] = []
        if self.doi_url:
            bits.append(_md_link(f"doi:{self.doi}", self.doi_url))
        elif self.doi:
            bits.append(f"doi:{self.doi}")
        if self.work_url and not (self.doi_url and _is_doi_org(self.work_url)):
            bits.append(_md_link("link", self.work_url))
        return ", ".join(bits)


@dataclass(frozen=True)
class CitationView:
    """One evidence citation, with the work it came from when the store has it."""

    evidence_id: str
    locator: str
    tier: str
    excerpt: str
    source_id: str
    biblio: Biblio | None


@dataclass(frozen=True)
class SentenceView:
    """One draft sentence. ``flagged`` is how the report labels it."""

    claim_id: str
    text: str
    grade: str
    contested: bool
    flagged: bool
    citations: tuple[CitationView, ...]
    # The claim is contested and a human decision is recorded on it.
    decision_recorded: bool = False


@dataclass(frozen=True)
class ClaimView:
    """Sentences that share a claim. The heading is the governed claim text."""

    claim_id: str
    heading: str
    sentences: tuple[SentenceView, ...]


@dataclass(frozen=True)
class ContestView:
    """Both positions of a contested claim, plus the logged human decision."""

    claim_id: str
    heading: str
    position_for: str
    position_against: str
    evidence_ids: tuple[str, ...]
    citations: tuple[CitationView, ...]
    human_decision: str | None


@dataclass(frozen=True)
class ReferenceView:
    """One cited work, with every evidence id that cites it."""

    biblio: Biblio
    evidence_ids: tuple[str, ...]
    claim_ids: tuple[str, ...]


@dataclass(frozen=True)
class ExcludedView:
    """One source the draft did not cite."""

    source_id: str
    title: str
    status: str
    reason_code: str
    biblio: Biblio
    note: str = ""

    @property
    def reason_text(self) -> str:
        """The reason code with its note, for example ``DUPLICATE (same_doi:dup-b)``."""
        return f"{self.reason_code} ({self.note})" if self.note else self.reason_code


@dataclass(frozen=True)
class DecisionView:
    """One human decision note from the store."""

    rationale: str
    claim_id: str | None
    created_at: str


@dataclass(frozen=True)
class ModelLine:
    """One configured model, for the reproducibility footer."""

    label: str
    model: str
    family: str


@dataclass(frozen=True)
class ReportView:
    """Everything the Markdown and HTML reports display."""

    question: str
    plan_version: int
    plan_hash: str
    critic_line: str
    critic_accepted: bool
    critic_reasons: tuple[str, ...] | None
    release_flagged: bool
    human_edited: bool
    findings_note: str
    findings: tuple[ClaimView, ...]
    flagged: tuple[ClaimView, ...]
    contested: tuple[ContestView, ...]
    decisions: tuple[DecisionView, ...]
    governance_notes: tuple[str, ...]
    limitations: tuple[str, ...]
    excluded: tuple[ExcludedView, ...]
    counts: Reconciliation
    references: tuple[ReferenceView, ...]
    evidence_cited: int
    run_id: str
    policy_schema_version: int
    llm_mode: str
    models: tuple[ModelLine, ...]
    mock_note: bool

    @property
    def official_finding_count(self) -> int:
        """Sentences released as findings. A flagged release counts as none."""
        if self.release_flagged:
            return 0
        return sum(len(claim.sentences) for claim in self.findings)

    @property
    def reported_at(self) -> str:
        """Timestamp of the latest human decision, when one was stored."""
        if not self.decisions:
            return ""
        return self.decisions[-1].created_at


def critic_reasons_from_state(state: Mapping[str, object]) -> tuple[str, ...] | None:
    """Read Critic reasons from run state, or None when the keys are absent.

    A later change may store them under ``critic_reasons`` or on a review
    object (``critic_review``, ``draft_review``, ``last_draft_review``) as a
    string, a list of strings, or a note field. Missing keys are ignored.
    """
    found = False
    collected: list[str] = []
    for key in _REASON_KEYS:
        if key not in state:
            continue
        found = True
        collected.extend(_coerce_reasons(state[key]))
    if not found:
        return None
    return tuple(dict.fromkeys(item for item in collected if item.strip()))


def build_report_view(
    *,
    question: str,
    plan_version: int,
    plan_hash: str,
    draft: SynthesisDraft,
    store: EvidenceStore,
    policy: Policy,
    run_id: str,
    critic_accepted: bool,
    llm_mode: str,
    critic_reasons: Sequence[str] | None = None,
    skipped_queries: dict[str, str] | None = None,
    governance_notes: Sequence[str] | None = None,
    human_edited: bool = False,
) -> ReportView:
    """Arrange one released draft for the report. This does not write a file."""
    cited = set(_cited_sources(store, draft))
    counts = reconcile(store, cited)
    human_edited = bool(human_edited) and not critic_accepted
    release_flagged = not critic_accepted
    finding_indexes, flagged_indexes = _split_sentences(draft, critic_accepted)
    findings = _claim_groups(store, draft, finding_indexes, release_flagged=release_flagged)
    flagged = _claim_groups(store, draft, flagged_indexes, release_flagged=False)
    note = ""
    if release_flagged and findings:
        note = HUMAN_EDITED_RELEASE_NOTE if human_edited else FLAGGED_RELEASE_NOTE
    references = _references(store, draft)
    evidence_ids = [evidence_id for ref in references for evidence_id in ref.evidence_ids]
    cleaned_reasons = _clean_reasons(critic_reasons)
    return ReportView(
        question=question,
        plan_version=plan_version,
        plan_hash=plan_hash,
        critic_line=_review_line(critic_accepted, human_edited),
        critic_accepted=critic_accepted,
        critic_reasons=cleaned_reasons,
        release_flagged=release_flagged,
        human_edited=human_edited,
        findings_note=note,
        findings=findings,
        flagged=flagged,
        contested=_contests(store, draft),
        decisions=_decisions(store),
        governance_notes=tuple(note for note in (governance_notes or ()) if str(note).strip()),
        limitations=tuple(draft.limitations) + tuple(skipped_query_limitations(skipped_queries)),
        excluded=_excluded(store, cited),
        counts=counts,
        references=references,
        evidence_cited=len(evidence_ids),
        run_id=run_id,
        policy_schema_version=policy.schema_version,
        llm_mode=llm_mode,
        models=_models(policy),
        mock_note=llm_mode != "live",
    )


def render_markdown(view: ReportView) -> str:
    """Markdown report. Every section is present, including when it is empty."""
    lines: list[str] = [
        "# Research report",
        "",
        "## Question",
        "",
        view.question,
        "",
        "## Approved plan",
        "",
        f"- Version: {view.plan_version}",
        f"- Content hash: {view.plan_hash}",
        f"- Critic review: {view.critic_line}",
    ]
    for note in view.governance_notes:
        lines.append(f"- {note}")
    lines.extend(_critic_reason_lines(view))
    lines.append("")
    lines.extend(_key_lines(view.policy_schema_version))
    lines.extend(["## Findings", ""])
    if view.findings_note:
        lines.extend([view.findings_note, ""])
    if view.findings:
        for claim in view.findings:
            lines.extend(_claim_markdown(claim))
    else:
        lines.extend(["None.", ""])
    lines.extend(["## Flagged claims", ""])
    if view.flagged:
        for claim in view.flagged:
            lines.extend(_claim_markdown(claim))
    elif view.release_flagged and view.findings:
        lines.extend([FLAGGED_SECTION_POINTER, ""])
    else:
        lines.extend(["None.", ""])
    lines.extend(["## Contested claims and decisions", ""])
    if view.contested:
        for block in view.contested:
            lines.extend(_contest_markdown(block))
    else:
        lines.extend(["None.", ""])
    lines.extend(["## Decisions", ""])
    if view.decisions or view.governance_notes:
        for item in view.decisions:
            claim = f" (claim {item.claim_id})" if item.claim_id else ""
            lines.append(f"- {item.rationale}{claim}")
        for note in view.governance_notes:
            lines.append(f"- {note}")
        lines.append("")
    else:
        lines.extend(["None.", ""])
    lines.extend(["## Limitations", ""])
    for item in view.limitations:
        lines.append(f"- {item}")
    lines.append("")
    lines.extend(["## Sources excluded or de-prioritised", ""])
    if view.excluded:
        for item in view.excluded:
            lines.append(_excluded_markdown(item))
    else:
        lines.append("None.")
    lines.append("")
    counts = view.counts
    lines.append(
        f"Retrieved: {counts.retrieved}. Cited: {counts.cited}. "
        f"Excluded or de-prioritised: {counts.excluded}. Unaccounted: {len(counts.unaccounted)}."
    )
    lines.extend(["", "## Reproducibility", ""])
    lines.append(f"- Run id: {view.run_id}")
    lines.append(f"- Policy schema version: {view.policy_schema_version}")
    lines.append(f"- LLM mode: {view.llm_mode}")
    for model in view.models:
        lines.append(f"- {model.label}: {model.model} ({model.family})")
    if view.mock_note:
        lines.append("- The model ids above are configured. No model was called.")
    lines.extend(["", "## References", ""])
    if view.references:
        lines.append(_reference_intro(view))
        lines.append("")
        for index, ref in enumerate(view.references, start=1):
            lines.extend([_reference_markdown(index, ref), ""])
    else:
        lines.extend(["None.", ""])
    return "\n".join(lines)


def key_sentences(policy_schema_version: int) -> tuple[str, ...]:
    """Tier and grade definitions, plus where the full rules are written."""
    rows = [f"{label}. {text}" for label, text in TIER_GRADE_KEY]
    rows.append(
        f"Graded under policy schema version {policy_schema_version}. "
        "Full definitions: docs/design.md (Source tiering and claim grading) and docs/runbook.md."
    )
    return tuple(rows)


def biblio_from_source(source: Source) -> Biblio:
    """Map a stored source onto the fields a citation and a reference show."""
    doi = normalize_doi(source.doi) or ""
    doi_url = _doi_url(doi)
    return Biblio(
        source_id=source.id,
        authors=(source.author or "").strip(),
        short_authors=_short_authors(source.author),
        year=_year(source.published_at),
        title=" ".join((source.title or "").split()),
        short_title=_short_title(source.title or ""),
        venue=(source.venue or "").strip(),
        tier=source.tier or "unset",
        doi=doi,
        doi_url=doi_url,
        work_url=_safe_http_url(source.url),
    )


def _split_sentences(draft: SynthesisDraft, critic_accepted: bool) -> tuple[list[int], list[int]]:
    """Official findings, and everything else.

    When the researcher releases a draft the Critic did not accept, every
    sentence is shown under Findings and labelled as flagged. Findings is
    then not an empty "None."
    """
    official = [
        index
        for index, sentence in enumerate(draft.sentences)
        if critic_accepted and sentence.carries_finding and sentence.grade == "High" and not sentence.contested
    ]
    if not critic_accepted:
        return list(range(len(draft.sentences))), []
    flagged = [index for index in range(len(draft.sentences)) if index not in official]
    return official, flagged


def _claim_groups(
    store: EvidenceStore,
    draft: SynthesisDraft,
    indexes: list[int],
    *,
    release_flagged: bool,
) -> tuple[ClaimView, ...]:
    grouped: dict[str, list[SentenceView]] = {}
    order: list[str] = []
    for index in indexes:
        sentence = draft.sentences[index]
        individually = sentence.grade != "High" or sentence.contested or not sentence.carries_finding
        view = SentenceView(
            claim_id=sentence.claim_id,
            text=sentence.text,
            grade=sentence.grade,
            contested=sentence.contested,
            flagged=release_flagged or individually,
            citations=tuple(
                _citation(store, citation.evidence_id, citation.locator) for citation in sentence.citations
            ),
            decision_recorded=sentence.contested and decision_kept_contested(store, sentence.claim_id),
        )
        if sentence.claim_id not in grouped:
            order.append(sentence.claim_id)
            grouped[sentence.claim_id] = []
        grouped[sentence.claim_id].append(view)
    claims: list[ClaimView] = []
    for claim_id in order:
        sentences = tuple(grouped[claim_id])
        claims.append(
            ClaimView(
                claim_id=claim_id,
                heading=_claim_heading(store, claim_id, sentences[0].text),
                sentences=sentences,
            )
        )
    return tuple(claims)


def _contests(store: EvidenceStore, draft: SynthesisDraft) -> tuple[ContestView, ...]:
    blocks: list[ContestView] = []
    for block in draft.contested:
        citations: list[CitationView] = []
        for evidence_id in block.evidence_ids:
            record = store.get_evidence(evidence_id)
            if record is None:
                continue
            citations.append(_citation(store, evidence_id, record.locator))
        blocks.append(
            ContestView(
                claim_id=block.claim_id,
                heading=_claim_heading(store, block.claim_id, block.claim_id),
                position_for=block.position_for,
                position_against=block.position_against,
                evidence_ids=tuple(block.evidence_ids),
                citations=tuple(citations),
                human_decision=block.human_decision,
            )
        )
    return tuple(blocks)


def contested_label(contested: bool, decision_recorded: bool) -> str:
    """How the report names a claim's contest state."""
    if not contested:
        return "no"
    return "yes, decision recorded" if decision_recorded else "yes"


def _decisions(store: EvidenceStore) -> tuple[DecisionView, ...]:
    """Human decisions, oldest first. An identical repeat is listed once.

    A repeat has the same text and the same claim as an earlier line, as when
    one researcher note is recorded on two cards. The store keeps every row;
    only the list in the report is deduplicated.
    """
    found: list[DecisionView] = []
    seen: set[tuple[str, str | None]] = set()
    for item in store.decisions():
        if item.made_by != "human":
            continue
        text = " ".join((item.rationale or item.description or "").split())
        if not text:
            continue
        key = (text, item.claim_id)
        if key in seen:
            continue
        seen.add(key)
        found.append(DecisionView(rationale=text, claim_id=item.claim_id, created_at=item.created_at))
    return tuple(found)


def _excluded(store: EvidenceStore, cited: set[str]) -> tuple[ExcludedView, ...]:
    rows: list[ExcludedView] = []
    for item in non_cited_sources(store, cited):
        source = store.get_source(item.source_id)
        biblio = biblio_from_source(source) if source is not None else _biblio_from_line(item)
        rows.append(
            ExcludedView(
                source_id=item.source_id,
                title=item.title,
                status=item.status,
                reason_code=item.reason_code or "UNACCOUNTED",
                biblio=biblio,
                note=item.note if item.reason_code else "",
            )
        )
    return tuple(rows)


def _references(store: EvidenceStore, draft: SynthesisDraft) -> tuple[ReferenceView, ...]:
    """Each cited source once, ordered by year and then by first evidence id."""
    order: list[str] = []
    evidence_by_source: dict[str, list[str]] = {}
    claims_by_source: dict[str, list[str]] = {}
    for evidence_id, claim_id in _appearance(draft):
        record = store.get_evidence(evidence_id)
        if record is None:
            continue
        source_id = record.source_id
        if source_id not in evidence_by_source:
            order.append(source_id)
            evidence_by_source[source_id] = []
            claims_by_source[source_id] = []
        evidence_by_source[source_id].append(evidence_id)
        claims_by_source[source_id].append(claim_id)
    refs: list[ReferenceView] = []
    for source_id in order:
        source = store.get_source(source_id)
        if source is None:
            continue
        refs.append(
            ReferenceView(
                biblio=biblio_from_source(source),
                evidence_ids=tuple(dict.fromkeys(evidence_by_source[source_id])),
                claim_ids=tuple(dict.fromkeys(claims_by_source[source_id])),
            )
        )
    refs.sort(
        key=lambda ref: (
            ref.biblio.year or "9999",
            ref.evidence_ids[0] if ref.evidence_ids else "",
            ref.biblio.source_id,
        )
    )
    return tuple(refs)


def _appearance(draft: SynthesisDraft) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for sentence in draft.sentences:
        for citation in sentence.citations:
            rows.append((citation.evidence_id, sentence.claim_id))
    for block in draft.contested:
        for evidence_id in block.evidence_ids:
            rows.append((evidence_id, block.claim_id))
    return rows


def _citation(store: EvidenceStore, evidence_id: str, locator: str) -> CitationView:
    record = store.get_evidence(evidence_id)
    if record is None:
        return CitationView(evidence_id, locator, "unset", "", "", None)
    source = store.get_source(record.source_id)
    tier = source.tier if source is not None and source.tier else "unset"
    biblio = biblio_from_source(source) if source is not None else None
    return CitationView(
        evidence_id=evidence_id,
        locator=locator,
        tier=tier,
        excerpt=record.excerpt,
        source_id=record.source_id,
        biblio=biblio,
    )


def _claim_heading(store: EvidenceStore, claim_id: str, fallback: str) -> str:
    claim = store.get_claim(claim_id)
    text = claim.text if claim is not None and claim.text.strip() else fallback
    return _heading(text, claim_id)


def _models(policy: Policy) -> tuple[ModelLine, ...]:
    specs = (
        ("Researcher model", policy.models.researcher),
        ("Extractor-Evaluator model", policy.models.extractor_evaluator),
        ("Critic model", policy.models.critic),
        ("Synthesizer model", policy.models.synthesizer),
    )
    return tuple(ModelLine(label, spec.model, spec.family) for label, spec in specs)


def _key_lines(policy_schema_version: int) -> list[str]:
    lines = ["## How to read this report", "", "Source tiers and claim grades used in this run:", ""]
    for label, text in TIER_GRADE_KEY:
        lines.append(f"- **{label}.** {text}")
    lines.extend(["", key_sentences(policy_schema_version)[-1], ""])
    return lines


def _critic_reason_lines(view: ReportView) -> list[str]:
    if view.critic_reasons:
        lines = ["- Critic reasons:"]
        lines.extend(f'  - "{reason}"' for reason in view.critic_reasons)
        return lines
    if not view.critic_accepted:
        return ["- Critic reasons: not recorded."]
    return []


def _claim_markdown(claim: ClaimView) -> list[str]:
    lines = [f"### {claim.heading}", "", f"Claim id: `{claim.claim_id}`", ""]
    for index, sentence in enumerate(claim.sentences):
        if index:
            lines.append("")
        lines.extend(
            [
                f"- Grade: {sentence.grade}",
                f"- Contested: {contested_label(sentence.contested, sentence.decision_recorded)}",
                f"- Flagged: {'yes' if sentence.flagged else 'no'}",
                "",
                sentence.text,
                "",
                "Citations:",
                "",
            ]
        )
        for citation in sentence.citations:
            lines.append(_citation_markdown(citation))
        lines.append("")
    return lines


def _contest_markdown(block: ContestView) -> list[str]:
    lines = [
        f"### {block.heading}",
        "",
        f"Claim id: `{block.claim_id}`",
        "",
        f"Position for: {block.position_for}",
        "",
        f"Position against: {block.position_against}",
        "",
        f"Evidence: {', '.join(block.evidence_ids)}",
        "",
    ]
    for citation in block.citations:
        lines.append(_citation_markdown(citation))
    lines.append("")
    if block.human_decision:
        lines.append(f"Researcher decision: {block.human_decision}")
    else:
        lines.append("Researcher decision: none recorded.")
    lines.append("")
    return lines


def _citation_markdown(citation: CitationView) -> str:
    head = f"{citation.evidence_id} ({citation.tier}, {citation.locator})"
    biblio = citation.biblio
    rest: list[str] = []
    if biblio is not None:
        name_bits = [bit for bit in (biblio.short_authors, biblio.year) if bit]
        if biblio.short_title:
            name_bits.append(f'"{biblio.short_title}"')
        if name_bits:
            rest.append(", ".join(name_bits))
        links = biblio.links_markdown()
        if links:
            rest.append(links)
    body = f"{head} — {', '.join(rest)}" if rest else head
    if citation.excerpt:
        return f'- {body}: "{citation.excerpt}"'
    return f"- {body}"


def _excluded_markdown(item: ExcludedView) -> str:
    base = f'- {item.source_id} | "{item.title}" | {item.status} | {item.reason_text}'
    links = item.biblio.links_markdown()
    if links:
        return f"{base} | {links}"
    return base


def _reference_intro(view: ReportView) -> str:
    sources = len(view.references)
    records = view.evidence_cited
    record_word = "record" if records == 1 else "records"
    return (
        f"Unique cited sources ({sources}), corresponding to {records} evidence {record_word}. "
        "Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs "
        "that cite it. Each source is listed once."
    )


def _reference_markdown(index: int, ref: ReferenceView) -> str:
    biblio = ref.biblio
    authors = biblio.authors or "Author not recorded"
    year = biblio.year or "n.d."
    title = (biblio.title or "Untitled").replace("*", r"\*").replace("_", r"\_")
    venue = biblio.venue or "Venue not recorded"
    sentence = f"{index}. {authors} ({year}). *{title}*. {venue}. Tier: {biblio.tier}."
    if biblio.doi_url:
        sentence += f" DOI: {_md_link(biblio.doi, biblio.doi_url)}."
    elif biblio.doi:
        sentence += f" DOI: {biblio.doi}."
    if biblio.work_url:
        sentence += f" Link: <{_angle_url(biblio.work_url)}>."
    elif biblio.doi_url:
        sentence += f" Link: <{biblio.doi_url}>."
    ids = ", ".join(ref.evidence_ids) if ref.evidence_ids else "none"
    return f"{sentence} Evidence IDs: {ids}."


def _biblio_from_line(item: SourceLine) -> Biblio:
    doi = normalize_doi(item.doi) or ""
    return Biblio(
        source_id=item.source_id,
        authors="",
        short_authors="",
        year="",
        title=item.title,
        short_title=_short_title(item.title),
        venue="",
        tier="unset",
        doi=doi,
        doi_url=_doi_url(doi),
        work_url=_safe_http_url(item.url),
    )


def _short_authors(author: str | None) -> str:
    names = _split_authors(author or "")
    if not names:
        return ""
    surname = _surname(names[0])
    if len(names) == 1:
        return surname
    return f"{surname} et al."


def _split_authors(author: str) -> list[str]:
    text = author.strip()
    if not text:
        return []
    if ";" in text:
        return [part.strip() for part in text.split(";") if part.strip()]
    if " and " in text:
        return [part.strip() for part in text.split(" and ") if part.strip()]
    return [text]


def _surname(name: str) -> str:
    parts = [part.strip(",") for part in name.split() if part.strip(",")]
    if not parts:
        return name.strip()
    index = len(parts) - 1
    while index > 0 and parts[index - 1].lower().rstrip(".") in _PARTICLES:
        index -= 1
    return " ".join(parts[index:])


def _year(published_at: str | None) -> str:
    if not published_at:
        return ""
    match = _YEAR.search(published_at)
    return match.group(1) if match else ""


def _short_title(title: str) -> str:
    text = " ".join(title.split())
    if len(text) >= 2 and text[0] in {'"', "“", "'"} and text[-1] in {'"', "”", "'"}:
        text = text[1:-1].strip()
    head, separator, _tail = text.partition(":")
    if separator and head.strip():
        return head.strip()
    return text


def _heading(text: str, fallback: str) -> str:
    cleaned = " ".join(text.replace("`", "'").split())
    cleaned = cleaned.lstrip("#").strip()
    return cleaned or fallback


def _doi_url(doi: str) -> str:
    if not doi or not _DOI_SHAPE.match(doi):
        return ""
    return f"https://doi.org/{doi}"


def _safe_http_url(value: str | None) -> str:
    if not value:
        return ""
    text = value.strip()
    parts = urlsplit(text)
    if parts.scheme.lower() not in {"http", "https"} or not parts.netloc:
        return ""
    return text


def _is_doi_org(url: str) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    return host in {"doi.org", "dx.doi.org"}


def _md_link(label: str, url: str) -> str:
    safe_label = label.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]")
    href = url.replace(" ", "%20").replace("(", "%28").replace(")", "%29")
    return f"[{safe_label}]({href})"


def _angle_url(url: str) -> str:
    return url.replace(" ", "%20").replace("<", "%3C").replace(">", "%3E")


def _clean_reasons(reasons: Sequence[str] | None) -> tuple[str, ...] | None:
    if reasons is None:
        return None
    cleaned = tuple(" ".join(item.split()) for item in reasons if item and item.strip())
    return cleaned


def _coerce_reasons(value: object) -> list[str]:
    if isinstance(value, str):
        text = " ".join(value.split())
        return [text] if text else []
    if isinstance(value, list):
        found: list[str] = []
        for item in value:
            found.extend(_coerce_reasons(item))
        return found
    if isinstance(value, dict):
        found = []
        for key in _REASON_FIELDS:
            if key in value:
                found.extend(_coerce_reasons(value[key]))
        return found
    return []

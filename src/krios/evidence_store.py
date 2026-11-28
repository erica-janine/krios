"""KRIOS evidence store: long-term structured provenance (SQLite-backed).

Deterministic code owns this store: the LLM proposes, the store records.
Every evidence record links a source to a claim with an excerpt and a locator,
so any conclusion can be traced back to the exact text it rests on.

Status changes are append-only. A demotion, exclusion, or reversal is a new
row, not an edit of an old one.
"""

from __future__ import annotations

import sqlite3
import uuid
from dataclasses import astuple, dataclass, field, fields
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, TypeVar

from krios.governance.reasons import canonicalize_reason


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _id() -> str:
    return uuid.uuid4().hex


class Stance(str, Enum):
    """How an evidence record bears on a claim."""

    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    NEUTRAL = "neutral"


@dataclass
class Source:
    """Metadata about a retrieved source.

    ``independence_group`` identifies sources that are not independent of each
    other (for example the same publisher, the same underlying dataset, or
    syndicated copies). Sources sharing a group count once toward sufficiency.
    Defaults to the source's own id, that is, independent unless stated otherwise.

    ``tier`` is the tier code assigned. ``tier_ceiling`` is the highest tier
    metadata allows. ``status`` is admitted, corroborative, pending, or excluded.
    ``contribution`` is primary, secondary, or forecast. ``cutoff_waived`` is set
    only by a human decision that restores a below-cutoff source.
    ``tier_earned`` is the best tier an evidence-backed agent proposal has
    earned for this source so far. It is None until the first proposal.
    """

    url: str
    title: str = ""
    publisher: str = ""
    published_at: str | None = None
    credibility: float | None = None  # 0..1, assigned by code, not by an agent
    independence_group: str | None = None
    id: str = field(default_factory=_id)
    retrieved_at: str = field(default_factory=_now)
    work_type: str | None = None
    venue: str | None = None
    peer_reviewed: bool | None = None
    is_retracted: bool = False
    venue_indexed: bool | None = None
    tier: str | None = None
    tier_ceiling: str | None = None
    status: str = "admitted"
    doi: str | None = None
    work_id: str | None = None
    author: str | None = None
    licensed: bool = False
    contribution: str = "primary"
    published_doi: str | None = None
    doi_resolves: bool | None = None
    cutoff_waived: bool = False
    fast_moving: bool = False
    citekey: str | None = None
    tier_earned: str | None = None


@dataclass
class Claim:
    """A claim under investigation."""

    text: str
    is_key: bool = False
    id: str = field(default_factory=_id)
    created_at: str = field(default_factory=_now)
    grade: str | None = None
    contested: bool = False
    flagged: bool = False
    carries_finding: bool = False
    is_conceptual: bool = False


@dataclass
class EvidenceRecord:
    """A specific excerpt from a source, linked to a claim with a stance."""

    source_id: str
    claim_id: str
    excerpt: str
    locator: str  # page, section, paragraph, timestamp, etc.
    stance: Stance
    credibility: float  # 0..1, credibility of this evidence for this claim
    id: str = field(default_factory=_id)
    retrieved_at: str = field(default_factory=_now)
    committed: bool = True
    branch_id: str | None = None
    branch_pruned: bool = False


@dataclass
class Contradiction:
    """Two evidence records that conflict on a claim."""

    claim_id: str
    evidence_a_id: str
    evidence_b_id: str
    description: str = ""
    resolved: bool = False
    resolution_note: str = ""
    id: str = field(default_factory=_id)
    created_at: str = field(default_factory=_now)


@dataclass
class SearchLog:
    """A search that was run, so it is not silently repeated or forgotten."""

    query: str
    tool: str
    result_count: int = 0
    id: str = field(default_factory=_id)
    run_at: str = field(default_factory=_now)


@dataclass
class Decision:
    """A recorded decision, including who made it (agent or human)."""

    description: str
    made_by: str  # "agent" | "human"
    rationale: str = ""
    claim_id: str | None = None
    id: str = field(default_factory=_id)
    created_at: str = field(default_factory=_now)


@dataclass
class StatusChange:
    """One append-only demotion, exclusion, flag, or reversal.

    ``made_by`` is ``agent``, ``code``, or ``human``. ``reason_code`` is one of
    the closed reason codes. A retired name is stored as its canonical code.
    """

    reason_code: str
    made_by: str
    new_status: str
    previous_status: str | None = None
    source_id: str | None = None
    claim_id: str | None = None
    evidence_id: str | None = None
    rule_or_excerpt_id: str | None = None
    note: str = ""
    reversal: bool = False
    reverses_id: str | None = None
    lane: str | None = None
    id: str = field(default_factory=_id)
    created_at: str = field(default_factory=_now)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY, url TEXT NOT NULL, title TEXT, publisher TEXT,
    published_at TEXT, credibility REAL, independence_group TEXT,
    retrieved_at TEXT NOT NULL,
    work_type TEXT, venue TEXT, peer_reviewed INTEGER,
    is_retracted INTEGER NOT NULL, venue_indexed INTEGER,
    tier TEXT, tier_ceiling TEXT, status TEXT NOT NULL,
    doi TEXT, work_id TEXT, author TEXT, licensed INTEGER NOT NULL,
    contribution TEXT NOT NULL, published_doi TEXT,     doi_resolves INTEGER,
    cutoff_waived INTEGER NOT NULL, fast_moving INTEGER NOT NULL,
    citekey TEXT, tier_earned TEXT
);
CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY, text TEXT NOT NULL, is_key INTEGER NOT NULL,
    created_at TEXT NOT NULL, grade TEXT, contested INTEGER NOT NULL,
    flagged INTEGER NOT NULL, carries_finding INTEGER NOT NULL,
    is_conceptual INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(id),
    claim_id TEXT NOT NULL REFERENCES claims(id),
    excerpt TEXT NOT NULL, locator TEXT NOT NULL,
    stance TEXT NOT NULL CHECK (stance IN ('supports','contradicts','neutral')),
    credibility REAL NOT NULL CHECK (credibility BETWEEN 0 AND 1),
    retrieved_at TEXT NOT NULL,
    committed INTEGER NOT NULL, branch_id TEXT, branch_pruned INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS contradictions (
    id TEXT PRIMARY KEY,
    claim_id TEXT NOT NULL REFERENCES claims(id),
    evidence_a_id TEXT NOT NULL REFERENCES evidence(id),
    evidence_b_id TEXT NOT NULL REFERENCES evidence(id),
    description TEXT, resolved INTEGER NOT NULL, resolution_note TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS searches (
    id TEXT PRIMARY KEY, query TEXT NOT NULL, tool TEXT NOT NULL,
    result_count INTEGER NOT NULL, run_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
    id TEXT PRIMARY KEY, description TEXT NOT NULL, made_by TEXT NOT NULL,
    rationale TEXT, claim_id TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS status_changes (
    id TEXT PRIMARY KEY,
    reason_code TEXT NOT NULL,
    made_by TEXT NOT NULL CHECK (made_by IN ('agent','code','human')),
    new_status TEXT NOT NULL,
    previous_status TEXT,
    source_id TEXT REFERENCES sources(id),
    claim_id TEXT REFERENCES claims(id),
    evidence_id TEXT REFERENCES evidence(id),
    rule_or_excerpt_id TEXT,
    note TEXT,
    reversal INTEGER NOT NULL,
    reverses_id TEXT,
    lane TEXT,
    created_at TEXT NOT NULL
);
"""

_MADE_BY = {"agent", "code", "human"}

_BOOL_FIELDS = {
    "is_key",
    "resolved",
    "is_retracted",
    "licensed",
    "cutoff_waived",
    "fast_moving",
    "contested",
    "flagged",
    "carries_finding",
    "is_conceptual",
    "committed",
    "branch_pruned",
    "reversal",
}
_OPTIONAL_BOOL_FIELDS = {"peer_reviewed", "venue_indexed", "doi_resolves"}

T = TypeVar("T")


class EvidenceStore:
    """SQLite-backed store for sources, claims, evidence, and decisions.

    Use ``":memory:"`` (the default) for tests or ephemeral runs.
    """

    _TABLES: dict[type, str] = {
        Source: "sources",
        Claim: "claims",
        EvidenceRecord: "evidence",
        Contradiction: "contradictions",
        SearchLog: "searches",
        Decision: "decisions",
        StatusChange: "status_changes",
    }

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.conn = sqlite3.connect(str(path))
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(_SCHEMA)
        self._migrate()

    def _migrate(self) -> None:
        """Add columns introduced after a database file was first created."""
        columns = {row[1] for row in self.conn.execute("PRAGMA table_info(sources)")}
        if "citekey" not in columns:
            self.conn.execute("ALTER TABLE sources ADD COLUMN citekey TEXT")
            self.conn.commit()
        if "tier_earned" not in columns:
            self.conn.execute("ALTER TABLE sources ADD COLUMN tier_earned TEXT")
            self.conn.commit()

    def close(self) -> None:
        """Close the underlying connection."""
        self.conn.close()

    # -- generic helpers -------------------------------------------------
    def _insert(self, obj: Any) -> Any:
        table = self._TABLES[type(obj)]
        names = [f.name for f in fields(obj)]
        values = [v.value if isinstance(v, Enum) else v for v in astuple(obj)]
        placeholders = ", ".join("?" for _ in names)
        with self.conn:
            self.conn.execute(
                f"INSERT INTO {table} ({', '.join(names)}) VALUES ({placeholders})",
                values,
            )
        return obj

    def _update(self, obj: Any) -> None:
        table = self._TABLES[type(obj)]
        names = [item.name for item in fields(obj) if item.name != "id"]
        values: list[Any] = []
        for item, value in zip(fields(obj), astuple(obj), strict=True):
            if item.name == "id":
                continue
            values.append(value.value if isinstance(value, Enum) else value)
        values.append(obj.id)
        assignments = ", ".join(f"{name} = ?" for name in names)
        with self.conn:
            cursor = self.conn.execute(
                f"UPDATE {table} SET {assignments} WHERE id = ?",
                values,
            )
        if cursor.rowcount == 0:
            raise KeyError(obj.id)

    def _select(self, cls: type[T], where: str = "", params: tuple[Any, ...] = ()) -> list[T]:
        table = self._TABLES[cls]
        names = [f.name for f in fields(cls)]  # type: ignore[arg-type]
        sql = f"SELECT {', '.join(names)} FROM {table}"
        if where:
            sql += f" WHERE {where}"
        sql += " ORDER BY rowid"
        rows = self.conn.execute(sql, params).fetchall()
        out: list[T] = []
        for row in rows:
            kwargs = dict(zip(names, row, strict=True))
            if cls is EvidenceRecord:
                kwargs["stance"] = Stance(kwargs["stance"])
            for key in _BOOL_FIELDS:
                if key in kwargs and kwargs[key] is not None:
                    kwargs[key] = bool(kwargs[key])
            for key in _OPTIONAL_BOOL_FIELDS:
                if key in kwargs and kwargs[key] is not None:
                    kwargs[key] = bool(kwargs[key])
            out.append(cls(**kwargs))
        return out

    # -- writes ----------------------------------------------------------
    def add_source(self, source: Source) -> Source:
        """Store source metadata."""
        return self._insert(source)

    def update_source(self, source: Source) -> None:
        """Replace a source row. Governance uses this; agents do not."""
        self._update(source)

    def add_claim(self, claim: Claim) -> Claim:
        """Store a claim."""
        return self._insert(claim)

    def update_claim(self, claim: Claim) -> None:
        """Replace a claim row. Governance uses this to persist a grade."""
        self._update(claim)

    def add_evidence(self, record: EvidenceRecord) -> EvidenceRecord:
        """Store an evidence record. Source and claim must already exist."""
        if not 0.0 <= record.credibility <= 1.0:
            raise ValueError("credibility must be between 0 and 1")
        if not record.excerpt.strip() or not record.locator.strip():
            raise ValueError("evidence requires a non-empty excerpt and locator")
        return self._insert(record)

    def update_evidence(self, record: EvidenceRecord) -> None:
        """Replace an evidence row. Used to tag a pruned branch."""
        self._update(record)

    def add_contradiction(self, contradiction: Contradiction) -> Contradiction:
        """Record a contradiction between two evidence records."""
        return self._insert(contradiction)

    def resolve_contradiction(self, contradiction_id: str, note: str) -> None:
        """Mark a contradiction resolved. Resolution should come from a human
        or be recorded as an explicit Decision."""
        with self.conn:
            cur = self.conn.execute(
                "UPDATE contradictions SET resolved = 1, resolution_note = ? WHERE id = ?",
                (note, contradiction_id),
            )
        if cur.rowcount == 0:
            raise KeyError(contradiction_id)

    def log_search(self, search: SearchLog) -> SearchLog:
        """Record a search that was run."""
        return self._insert(search)

    def add_decision(self, decision: Decision) -> Decision:
        """Record a decision and who made it."""
        return self._insert(decision)

    def add_status_change(self, change: StatusChange) -> StatusChange:
        """Append a status change. Rows are not updated or deleted.

        A retired reason code is stored as its Module 6 equivalent. The retired
        name is kept in the note so the audit trail still shows the old label.
        """
        if change.made_by not in _MADE_BY:
            raise ValueError("made_by must be agent, code, or human")
        canonical, retired = canonicalize_reason(change.reason_code)
        change.reason_code = canonical.value
        if retired:
            suffix = f"mapped from {retired}"
            change.note = f"{change.note}; {suffix}" if change.note else suffix
        return self._insert(change)

    # -- reads -----------------------------------------------------------
    def get_source(self, source_id: str) -> Source | None:
        """Fetch one source by id."""
        rows = self._select(Source, "id = ?", (source_id,))
        return rows[0] if rows else None

    def sources(self) -> list[Source]:
        """All sources."""
        return self._select(Source)

    def get_claim(self, claim_id: str) -> Claim | None:
        """Fetch one claim by id."""
        rows = self._select(Claim, "id = ?", (claim_id,))
        return rows[0] if rows else None

    def claims(self, key_only: bool = False) -> list[Claim]:
        """All claims, or only key claims."""
        return self._select(Claim, "is_key = 1") if key_only else self._select(Claim)

    def get_evidence(self, evidence_id: str) -> EvidenceRecord | None:
        """Fetch one evidence record by id."""
        rows = self._select(EvidenceRecord, "id = ?", (evidence_id,))
        return rows[0] if rows else None

    def evidence(self) -> list[EvidenceRecord]:
        """All evidence records."""
        return self._select(EvidenceRecord)

    def evidence_for_claim(self, claim_id: str) -> list[EvidenceRecord]:
        """All evidence records linked to a claim."""
        return self._select(EvidenceRecord, "claim_id = ?", (claim_id,))

    def contradictions(self, claim_id: str | None = None, unresolved_only: bool = False) -> list[Contradiction]:
        """Contradictions, optionally filtered by claim and resolution status."""
        clauses: list[str] = []
        params: list[Any] = []
        if claim_id is not None:
            clauses.append("claim_id = ?")
            params.append(claim_id)
        if unresolved_only:
            clauses.append("resolved = 0")
        return self._select(Contradiction, " AND ".join(clauses), tuple(params))

    def searches(self) -> list[SearchLog]:
        """All logged searches."""
        return self._select(SearchLog)

    def has_searched(self, query: str) -> bool:
        """Whether this exact query has already been run."""
        return bool(self._select(SearchLog, "query = ?", (query,)))

    def decisions(self) -> list[Decision]:
        """All recorded decisions."""
        return self._select(Decision)

    def status_changes(
        self,
        source_id: str | None = None,
        claim_id: str | None = None,
        evidence_id: str | None = None,
    ) -> list[StatusChange]:
        """Append-only status changes, oldest first."""
        clauses: list[str] = []
        params: list[Any] = []
        if source_id is not None:
            clauses.append("source_id = ?")
            params.append(source_id)
        if claim_id is not None:
            clauses.append("claim_id = ?")
            params.append(claim_id)
        if evidence_id is not None:
            clauses.append("evidence_id = ?")
            params.append(evidence_id)
        return self._select(StatusChange, " AND ".join(clauses), tuple(params))

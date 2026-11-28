"""sqlite-vec index in the evidence-store database.

Chunks and their embeddings live on the same SQLite connection as the
sources. Chroma implements the same two operations and raises
``NotImplementedError``. It is the deferred fallback from the design, not a
second store.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Protocol, Sequence

import sqlite_vec

from krios.chunking import TextChunk, chunk_text
from krios.embeddings import Embedder
from krios.evidence_store import EvidenceStore
from krios.guardrails.content import scan_untrusted

_CHROMA = (
    "Chroma is deferred. sqlite-vec is the vector index. "
    "This class matches VectorIndex so a later backend can be swapped in."
)


class VectorStoreError(RuntimeError):
    """The index could not store or read a chunk."""


@dataclass(frozen=True)
class ChunkMatch:
    """One nearest chunk."""

    chunk_id: str
    source_id: str
    text: str
    locator: str
    ordinal: int
    distance: float


class VectorIndex(Protocol):
    """Add chunks and search them by embedding."""

    def add_chunks(
        self,
        source_id: str,
        chunks: Sequence[TextChunk],
        embeddings: Sequence[Sequence[float]],
    ) -> list[str]:
        """Replace this source's chunks. Return the chunk ids in ordinal order."""

    def search(
        self,
        embedding: Sequence[float],
        *,
        limit: int,
        max_distance: float | None = None,
    ) -> list[ChunkMatch]:
        """Return up to ``limit`` nearest chunks."""


class ChromaIndex:
    """Deferred Chroma fallback. Interface-compatible and not implemented."""

    def add_chunks(
        self,
        source_id: str,
        chunks: Sequence[TextChunk],
        embeddings: Sequence[Sequence[float]],
    ) -> list[str]:
        raise NotImplementedError(_CHROMA)

    def search(
        self,
        embedding: Sequence[float],
        *,
        limit: int,
        max_distance: float | None = None,
    ) -> list[ChunkMatch]:
        raise NotImplementedError(_CHROMA)


class SqliteVecIndex:
    """vec0 index plus a ``chunks`` table on an existing connection."""

    def __init__(self, connection: sqlite3.Connection, *, dimension: int) -> None:
        if dimension < 1:
            raise VectorStoreError("dimension must be at least 1")
        self.conn = connection
        self.dimension = dimension
        _load_sqlite_vec(connection)
        self._ensure_schema()

    def add_chunks(
        self,
        source_id: str,
        chunks: Sequence[TextChunk],
        embeddings: Sequence[Sequence[float]],
    ) -> list[str]:
        if len(chunks) != len(embeddings):
            raise VectorStoreError("each chunk needs one embedding")
        ids: list[str] = []
        with self.conn:
            self._delete_source(source_id)
            for chunk, embedding in zip(chunks, embeddings, strict=True):
                if len(embedding) != self.dimension:
                    raise VectorStoreError(
                        f"embedding length {len(embedding)} does not match dimension {self.dimension}"
                    )
                chunk_id = f"{source_id}:{chunk.ordinal}"
                self.conn.execute(
                    """
                    INSERT INTO chunks (
                        id, source_id, ordinal, text, token_count, start_char, end_char, locator
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk_id,
                        source_id,
                        chunk.ordinal,
                        chunk.text,
                        chunk.token_count,
                        chunk.start_char,
                        chunk.end_char,
                        chunk.locator,
                    ),
                )
                self.conn.execute(
                    "INSERT INTO chunk_vectors(embedding, chunk_id) VALUES (?, ?)",
                    (sqlite_vec.serialize_float32(list(embedding)), chunk_id),
                )
                ids.append(chunk_id)
        return ids

    def search(
        self,
        embedding: Sequence[float],
        *,
        limit: int,
        max_distance: float | None = None,
    ) -> list[ChunkMatch]:
        if limit < 1:
            raise VectorStoreError("limit must be at least 1")
        if len(embedding) != self.dimension:
            raise VectorStoreError(
                f"embedding length {len(embedding)} does not match dimension {self.dimension}"
            )
        rows = self.conn.execute(
            """
            SELECT chunk_id, distance
            FROM chunk_vectors
            WHERE embedding MATCH ? AND k = ?
            ORDER BY distance
            """,
            (sqlite_vec.serialize_float32(list(embedding)), limit),
        ).fetchall()
        matches: list[ChunkMatch] = []
        for chunk_id, distance in rows:
            if max_distance is not None and float(distance) > max_distance:
                continue
            row = self.conn.execute(
                "SELECT source_id, text, locator, ordinal FROM chunks WHERE id = ?",
                (chunk_id,),
            ).fetchone()
            if row is None:
                continue
            matches.append(
                ChunkMatch(
                    chunk_id=chunk_id,
                    source_id=row[0],
                    text=row[1],
                    locator=row[2],
                    ordinal=row[3],
                    distance=float(distance),
                )
            )
        return matches

    def _ensure_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS vector_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL REFERENCES sources(id),
                ordinal INTEGER NOT NULL,
                text TEXT NOT NULL,
                token_count INTEGER NOT NULL,
                start_char INTEGER NOT NULL,
                end_char INTEGER NOT NULL,
                locator TEXT NOT NULL
            )
            """
        )
        existing = self.conn.execute(
            "SELECT value FROM vector_meta WHERE key = 'dimension'"
        ).fetchone()
        if existing is None:
            self.conn.execute("CREATE VIRTUAL TABLE chunk_vectors USING vec0(embedding float[%d], +chunk_id text)" % self.dimension)
            self.conn.execute(
                "INSERT INTO vector_meta (key, value) VALUES ('dimension', ?)",
                (str(self.dimension),),
            )
            self.conn.commit()
        elif int(existing[0]) != self.dimension:
            raise VectorStoreError(
                f"this database already stores dimension {existing[0]}, not {self.dimension}"
            )

    def _delete_source(self, source_id: str) -> None:
        rows = self.conn.execute("SELECT id FROM chunks WHERE source_id = ?", (source_id,)).fetchall()
        for (chunk_id,) in rows:
            self.conn.execute("DELETE FROM chunk_vectors WHERE chunk_id = ?", (chunk_id,))
        self.conn.execute("DELETE FROM chunks WHERE source_id = ?", (source_id,))


def index_source_text(
    store: EvidenceStore,
    index: VectorIndex,
    embedder: Embedder,
    source_id: str,
    text: str,
    *,
    min_tokens: int,
    max_tokens: int,
    overlap_tokens: int,
) -> list[str]:
    """Chunk and index admitted source text.

    Pending, excluded, and suspect text are not indexed. Observations are not
    evidence, and a quarantined source must not be retrievable as instructions.
    """
    source = store.get_source(source_id)
    if source is None:
        raise VectorStoreError(f"unknown source {source_id}")
    if source.status != "admitted":
        raise VectorStoreError("only admitted source text is indexed")
    if scan_untrusted(text).suspect:
        raise VectorStoreError("suspect source text is not indexed")
    chunks = chunk_text(text, min_tokens=min_tokens, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
    if not chunks:
        return []
    vectors = embedder.embed([chunk.text for chunk in chunks])
    return index.add_chunks(source_id, chunks, vectors)


def _load_sqlite_vec(connection: sqlite3.Connection) -> None:
    try:
        connection.enable_load_extension(True)
        sqlite_vec.load(connection)
        connection.enable_load_extension(False)
    except (AttributeError, sqlite3.OperationalError) as exc:
        raise VectorStoreError("sqlite-vec could not be loaded") from exc

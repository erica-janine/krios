"""Embedding interface.

``DeterministicEmbedder`` is a hashing embedder. The same text always yields
the same vector, and it does not download a model. ``SentenceTransformerEmbedder``
is the pluggable local model (all-MiniLM-L6-v2 by default). It imports
sentence-transformers only when constructed.

The shipped policy selects the deterministic embedder. Tests use that path.
"""

from __future__ import annotations

import hashlib
import math
from typing import Protocol

from krios.policy import EmbeddingsPolicy


class EmbedderError(RuntimeError):
    """The requested embedder cannot be constructed."""


class Embedder(Protocol):
    """Turn texts into equal-length vectors."""

    dimension: int

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed ``texts`` in order."""


class DeterministicEmbedder:
    """Hash each word into a bucket. Identical text produces an identical vector."""

    def __init__(self, dimension: int = 32) -> None:
        if dimension < 1:
            raise EmbedderError("dimension must be at least 1")
        self.dimension = dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._one(text) for text in texts]

    def _one(self, text: str) -> list[float]:
        vector = [0.0] * self.dimension
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            bucket = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[bucket] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0.0:
            return vector
        return [value / norm for value in vector]


class SentenceTransformerEmbedder:
    """Local sentence-transformers model. Not used by the test suite."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbedderError(
                "sentence-transformers is not installed. The deterministic embedder "
                "is the offline default. Install the embeddings extra to plug in a local model."
            ) from exc
        self.model_name = model_name
        self._model = SentenceTransformer(model_name)
        self.dimension = int(self._model.get_sentence_embedding_dimension())

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [list(map(float, row)) for row in vectors]


def embedder_from_policy(policy: EmbeddingsPolicy) -> Embedder:
    """Construct the embedder named in policy. Does not download anything for the default."""
    if policy.provider == "deterministic":
        return DeterministicEmbedder(dimension=policy.dimension)
    if policy.provider == "sentence-transformers":
        return SentenceTransformerEmbedder(policy.model)
    raise EmbedderError(f"unknown embeddings provider {policy.provider}")

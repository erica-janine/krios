from __future__ import annotations

import os
from collections.abc import Iterator

os.environ["KRIOS_NETWORK"] = "disabled"
os.environ["KRIOS_LLM"] = "mock"

import pytest

from krios.evidence_store import EvidenceStore


@pytest.fixture
def store() -> Iterator[EvidenceStore]:
    s = EvidenceStore(":memory:")
    yield s
    s.close()

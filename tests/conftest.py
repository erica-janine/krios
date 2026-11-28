from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from pathlib import Path

# Test this checkout's source, not whatever checkout an editable install in the
# active virtualenv points at. One venv shared by several worktrees otherwise
# ran the tests against a stale copy (the box venv pointed at an old clone).
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
for _name in [name for name in sys.modules if name == "krios" or name.startswith("krios.")]:
    _loaded = getattr(sys.modules[_name], "__file__", None) or ""
    if not _loaded.startswith(str(_SRC)):
        del sys.modules[_name]

os.environ["KRIOS_NETWORK"] = "disabled"
os.environ["KRIOS_LLM"] = "mock"

import pytest

from krios.evidence_store import EvidenceStore


@pytest.fixture(autouse=True)
def _no_openalex_mailto(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests never read the real polite-pool address from the shell.

    A test that needs it sets it with ``monkeypatch.setenv``. Without this,
    ``test_openalex_polite_pool_mailto_is_configurable`` failed whenever
    OPENALEX_MAILTO was exported for live runs.
    """
    monkeypatch.delenv("OPENALEX_MAILTO", raising=False)


@pytest.fixture
def store() -> Iterator[EvidenceStore]:
    s = EvidenceStore(":memory:")
    yield s
    s.close()

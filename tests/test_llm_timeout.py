"""Model-call timeouts.

Model calls get their own socket timeout from policy. Retrieval keeps 30
seconds. A timeout surfaces as a clean error naming the role, the model, and
the timeout. No test opens a socket. Keys here are synthetic.
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from urllib.error import URLError

import pytest

import krios.cli as cli
import krios.http as http
from krios.http import HttpTimeout, UrllibTransport
from krios.llm import LLMClient, LLMResponse
from krios.policy import DEFAULT_LLM_TIMEOUT_SECONDS, PolicyError, load_policy, policy_from_mapping
from krios.providers.factory import build_llm
from krios.shuriken.retrieval.live import openalex_from_env, zotero_from_env
from test_budget_retention import _mock, _session
from test_p3 import QUESTION


def _raw_policy() -> dict:
    path = Path(__file__).resolve().parents[1] / "config" / "policy.toml"
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_model_calls_get_the_policy_timeout_and_retrieval_keeps_30_seconds(monkeypatch: pytest.MonkeyPatch) -> None:
    policy = load_policy()
    for spec in (
        policy.models.researcher,
        policy.models.synthesizer,
        policy.models.extractor_evaluator,
        policy.models.critic,
    ):
        assert spec.request_timeout_seconds == 300
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "synthetic-anthropic-key")
    monkeypatch.setenv("XAI_API_KEY", "synthetic-xai-key")
    assert build_llm(policy.models.researcher).transport.timeout == 300
    assert build_llm(policy.models.critic).transport.timeout == 300
    monkeypatch.setenv("ZOTERO_API_KEY", "synthetic-zotero-key")
    monkeypatch.setenv("ZOTERO_LIBRARY_ID", "1")
    assert openalex_from_env(mailto="synthetic@example.org").transport.timeout == 30.0
    assert zotero_from_env().transport.timeout == 30.0


def test_request_timeout_is_validated_and_defaults_to_300() -> None:
    raw = _raw_policy()
    del raw["models"]["critic"]["request_timeout_seconds"]
    assert policy_from_mapping(raw).models.critic.request_timeout_seconds == DEFAULT_LLM_TIMEOUT_SECONDS == 300
    for bad in (0, -5):
        raw = _raw_policy()
        raw["models"]["researcher"]["request_timeout_seconds"] = bad
        with pytest.raises(PolicyError, match="models.researcher.request_timeout_seconds must be positive"):
            policy_from_mapping(raw)


def test_transport_timeout_becomes_a_named_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def opener_raising(error: BaseException):
        def build(*_args, **_kwargs):
            class Opener:
                def open(self, request, timeout):
                    assert timeout == 300
                    raise error

            return Opener()

        return build

    monkeypatch.setenv("KRIOS_NETWORK", "enabled")
    transport = UrllibTransport({"api.anthropic.com"}, timeout=300)
    for error in (TimeoutError("The read operation timed out"), URLError(TimeoutError("timed out"))):
        monkeypatch.setattr(http, "build_opener", opener_raising(error))
        with pytest.raises(HttpTimeout, match=r"^POST api\.anthropic\.com timed out after 300 s$"):
            transport.request("POST", "https://api.anthropic.com/v1/messages", headers={}, body=b"{}")


class _Slow(LLMClient):
    def complete(self, prompt, *, system=None, temperature=None, output_schema=None) -> LLMResponse:
        raise HttpTimeout("POST api.anthropic.com timed out after 300 s")


def test_a_timeout_names_the_role_and_model_and_prints_cleanly(tmp_path: Path, monkeypatch, capsys) -> None:
    session = _session(tmp_path, load_policy(), planner=_Slow(), extractor=_mock())
    with pytest.raises(HttpTimeout) as caught:
        session.start(QUESTION)
    assert str(caught.value) == "researcher (claude-opus-5-5): POST api.anthropic.com timed out after 300 s"
    # The wall-clock meter still closed the segment the failed call ran in.
    assert session.meter._started is None

    slow = _Slow()
    monkeypatch.setattr(cli, "_role_clients", lambda policy, scripts: (slow, slow, slow, slow))
    monkeypatch.setattr(cli, "_adapters", lambda path, mailto=None, policy=None: ([], ()))
    monkeypatch.setenv("KRIOS_LLM", "live")
    code = cli.main(["run", "--question", QUESTION, "--run-dir", str(tmp_path / "cli-run")])
    err = capsys.readouterr().err
    assert code == 2
    assert err.strip() == "researcher (claude-opus-5-5): POST api.anthropic.com timed out after 300 s"
    assert "Traceback" not in err

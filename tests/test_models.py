"""Model configuration, family enforcement, and provider clients.

No test in this module calls a live model. The factory returns the mock
unless KRIOS_LLM=live, and the urllib transport refuses while the network
flag is disabled.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from krios.http import HttpResponse, MapTransport, NetworkDisabled, UrllibTransport
from krios.policy import PolicyError, load_policy, policy_from_mapping
from krios.providers.anthropic import parse_anthropic_body
from krios.providers.errors import LLMConfigError
from krios.providers.factory import build_llm
from krios.providers.mock import MockLLM
from krios.providers.xai import parse_xai_body

FIXTURES = Path(__file__).parent / "fixtures"


def _raw() -> dict:
    import tomllib

    return tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))


def test_shipped_models_are_real_ids_and_the_critic_family_differs() -> None:
    policy = load_policy()
    assert policy.models.researcher.model == "claude-opus-5-5"
    assert policy.models.researcher.provider == "anthropic"
    assert policy.models.synthesizer.model == "claude-opus-5-5"
    assert policy.models.synthesizer.family == "anthropic"
    assert policy.models.extractor_evaluator.model == "claude-sonnet-5-5"
    assert policy.models.extractor_evaluator.temperature == 0
    assert policy.models.critic.model == "grok-4.7"
    assert policy.models.critic.provider == "xai"
    assert policy.models.critic.family == "xai"
    assert policy.models.critic.api_base == "https://api.x.ai/v1"
    assert policy.models.critic.temperature == 0
    assert policy.critic.model_family == "xai"
    assert policy.critic.generator_model_family == "anthropic"
    assert policy.critic.model_family != policy.critic.generator_model_family
    assert "placeholder" not in policy.models.critic.model


def test_critic_family_cannot_match_a_generator() -> None:
    raw = _raw()
    raw["models"]["extractor_evaluator"]["family"] = "xai"
    raw["models"]["extractor_evaluator"]["provider"] = "xai"
    with pytest.raises(PolicyError, match="generator_model_family"):
        policy_from_mapping(raw)


def test_critic_section_must_match_the_critic_model_family() -> None:
    raw = _raw()
    raw["models"]["critic"]["family"] = "anthropic"
    raw["models"]["critic"]["provider"] = "anthropic"
    with pytest.raises(PolicyError, match="model family"):
        policy_from_mapping(raw)


def test_placeholder_model_id_is_rejected() -> None:
    raw = _raw()
    raw["models"]["researcher"]["model"] = "claude-opus-placeholder"
    with pytest.raises(PolicyError, match="placeholder"):
        policy_from_mapping(raw)


def test_extractor_temperature_must_stay_zero() -> None:
    raw = _raw()
    raw["models"]["extractor_evaluator"]["temperature"] = 0.2
    with pytest.raises(PolicyError, match="temperature must be 0"):
        policy_from_mapping(raw)


def test_build_llm_is_mock_by_default_even_when_a_key_is_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    monkeypatch.setenv("KRIOS_LLM", "mock")
    client = build_llm(load_policy().models.extractor_evaluator)
    assert isinstance(client, MockLLM)


def test_live_anthropic_client_reads_the_key_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    transport = MapTransport({"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())})
    client = build_llm(load_policy().models.extractor_evaluator, transport=transport)
    response = client.complete("Return JSON.", system="You extract evidence.", temperature=0)
    assert response.provider == "anthropic"
    assert response.model == "claude-sonnet-5-5"
    assert response.text == '{"claim": "synthetic"}'
    call = transport.calls[0]
    assert call.method == "POST"
    assert call.url == "https://api.anthropic.com/v1/messages"
    assert call.headers["x-api-key"] == "test-anthropic-key"
    assert "test-anthropic-key" not in call.url
    body = json.loads(call.body or b"{}")
    assert body["model"] == "claude-sonnet-5-5"
    # Sonnet 5.5 rejects temperature, so the shipped policy omits it.
    assert "temperature" not in body
    assert body["system"] == "You extract evidence."


def test_live_client_requires_the_environment_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(LLMConfigError, match="ANTHROPIC_API_KEY"):
        build_llm(load_policy().models.researcher, transport=MapTransport({}))


def test_live_xai_client_uses_the_responses_api(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KRIOS_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-xai-key")
    transport = MapTransport({"/v1/responses": HttpResponse(200, (FIXTURES / "xai_response.json").read_bytes())})
    client = build_llm(load_policy().models.critic, transport=transport)
    response = client.complete("Review the plan.", system="You are the critic.", temperature=0)
    assert response.text == "A synthetic critic note."
    assert response.model == "grok-4.7"
    assert response.provider == "xai"
    call = transport.calls[0]
    assert call.url == "https://api.x.ai/v1/responses"
    assert call.headers["authorization"] == "Bearer test-xai-key"
    assert "test-xai-key" not in call.url
    body = json.loads(call.body or b"{}")
    assert body["model"] == "grok-4.7"
    assert body["temperature"] == 0
    assert body["store"] is False
    assert body["input"][0]["role"] == "system"


def test_xai_message_items_parse_without_output_text() -> None:
    body = json.dumps(
        {
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": "Synthetic item text."}],
                }
            ]
        }
    ).encode()
    assert parse_xai_body(body) == "Synthetic item text."
    assert parse_anthropic_body((FIXTURES / "anthropic_message.json").read_bytes()) == '{"claim": "synthetic"}'


def test_urllib_transport_does_not_call_the_network() -> None:
    transport = UrllibTransport(allow_hosts={"api.openalex.org", "api.zotero.org", "api.anthropic.com", "api.x.ai"})
    with pytest.raises(NetworkDisabled):
        transport.request("GET", "https://api.openalex.org/works", headers={})
    with pytest.raises(Exception, match="allowlist"):
        transport.request("GET", "https://example.invalid/works", headers={})

"""Provider request bodies and provider error messages.

Every call goes through a map transport or a patched opener. No test opens a
socket. Keys here are synthetic strings.
"""

from __future__ import annotations

import io
import json
from dataclasses import replace
from pathlib import Path
from urllib.error import HTTPError

import pytest

import krios.cli as cli
import krios.http as http
from krios.http import HttpError, HttpResponse, MapTransport, UrllibTransport, error_detail, status_error
import tomllib

from krios.policy import PolicyError, load_policy, policy_from_mapping
from krios.providers.anthropic import AnthropicClient
from krios.providers.errors import LLMConfigError
from krios.providers.xai import XAIClient
from test_budget_retention import _events, _mock, _session
from test_p3 import QUESTION

FIXTURES = Path(__file__).parent / "fixtures"
FAKE_KEY = "sk-ant-synthetic-NOTAKEY-123456"
TEMPERATURE_400 = json.dumps(
    {
        "type": "error",
        "error": {"type": "invalid_request_error", "message": "`temperature` is deprecated for this model."},
    }
).encode()


def _anthropic(spec, routes):
    transport = MapTransport(routes)
    return AnthropicClient(spec, transport=transport, api_key=FAKE_KEY), transport


def test_anthropic_omits_temperature_when_the_model_rejects_it() -> None:
    policy = load_policy()
    for spec in (policy.models.researcher, policy.models.synthesizer, policy.models.extractor_evaluator):
        assert spec.supports_temperature is False
        assert spec.temperature == 0.0
        ok = {"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())}
        client, transport = _anthropic(spec, ok)
        client.complete("Return JSON.", system="You extract evidence.", temperature=0)
        body = json.loads(transport.calls[0].body or b"{}")
        assert "temperature" not in body
        assert body["model"] == spec.model
    flagged_on = replace(policy.models.extractor_evaluator, supports_temperature=True)
    client, transport = _anthropic(
        flagged_on, {"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())}
    )
    client.complete("Return JSON.", temperature=0)
    assert json.loads(transport.calls[0].body or b"{}")["temperature"] == 0


def test_xai_still_sends_temperature_zero() -> None:
    spec = load_policy().models.critic
    assert spec.supports_temperature is True
    transport = MapTransport({"/v1/responses": HttpResponse(200, (FIXTURES / "xai_response.json").read_bytes())})
    XAIClient(spec, transport=transport, api_key="xai-synthetic-NOTAKEY-0000000000").complete("Review.", temperature=0)
    assert json.loads(transport.calls[0].body or b"{}")["temperature"] == 0


def test_provider_error_text_surfaces_redacted_and_truncated(monkeypatch: pytest.MonkeyPatch) -> None:
    client, _ = _anthropic(load_policy().models.researcher, {"/v1/messages": HttpResponse(400, TEMPERATURE_400)})
    with pytest.raises(LLMConfigError) as caught:
        client.complete("Plan.")
    assert str(caught.value) == (
        "Anthropic request failed with status 400: invalid_request_error: `temperature` is deprecated for this model."
    )
    xai_body = json.dumps({"code": "Client specified an invalid argument", "error": "Model not found"}).encode()
    transport = MapTransport({"/v1/responses": HttpResponse(404, xai_body)})
    with pytest.raises(LLMConfigError, match="status 404: Client specified an invalid argument: Model not found"):
        XAIClient(load_policy().models.critic, transport=transport, api_key="xai-synthetic-NOTAKEY-0000000000").complete(
            "Review."
        )

    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    leaky = json.dumps({"error": {"type": "authentication_error", "message": f"bad key {FAKE_KEY} " + "x" * 400}})
    detail = error_detail(leaky.encode())
    assert FAKE_KEY not in detail
    assert detail.startswith("authentication_error: bad key [REDACTED]")
    assert len(detail) <= 200 and detail.endswith("...")
    assert error_detail(b"plain text failure") == "plain text failure"
    assert error_detail(b"") == ""

    def refuse(*_args, **_kwargs):
        class Opener:
            def open(self, request, timeout):
                raise HTTPError(request.full_url, 400, "Bad Request", {}, io.BytesIO(TEMPERATURE_400))

        return Opener()

    monkeypatch.setenv("KRIOS_NETWORK", "enabled")
    monkeypatch.setattr(http, "build_opener", refuse)
    live = UrllibTransport({"api.anthropic.com"})
    with pytest.raises(HttpError) as raised:
        live.request("POST", "https://api.anthropic.com/v1/messages", headers={"x-api-key": FAKE_KEY}, body=b"{}")
    assert raised.value.status == 400
    assert str(raised.value) == (
        "POST api.anthropic.com failed with status 400: "
        "invalid_request_error: `temperature` is deprecated for this model."
    )
    assert FAKE_KEY not in str(raised.value)


def test_cli_prints_the_provider_message_without_a_traceback(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    def fail(_args):
        raise status_error("POST api.anthropic.com", 400, TEMPERATURE_400)

    monkeypatch.setattr(cli, "_run", fail)
    code = cli.main(["run", "--question", QUESTION, "--run-dir", "unused"])
    err = capsys.readouterr().err
    assert code == 2
    assert "status 400: invalid_request_error: `temperature` is deprecated" in err
    assert "Traceback" not in err


def test_models_event_names_roles_without_temperature_control(tmp_path: Path) -> None:
    session = _session(tmp_path, load_policy(), planner=_mock(), extractor=_mock())
    session.start(QUESTION)
    models = [event for event in _events(session.run_dir) if event["event"] == "models"]
    assert len(models) == 1
    assert models[0]["no_temperature_roles"] == ["researcher", "extractor_evaluator", "synthesizer"]
    assert models[0]["effort"] == {
        "researcher": "high",
        "extractor_evaluator": "medium",
        "critic": "high",
        "synthesizer": "high",
    }


def test_effort_is_sent_per_provider_and_shipped_per_role() -> None:
    policy = load_policy()
    assert policy.models.researcher.effort == "high"
    assert policy.models.synthesizer.effort == "high"
    assert policy.models.extractor_evaluator.effort == "medium"
    assert policy.models.critic.effort == "high"
    ok = {"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())}
    client, transport = _anthropic(policy.models.extractor_evaluator, ok)
    client.complete("Return JSON.")
    body = json.loads(transport.calls[0].body or b"{}")
    assert body["output_config"] == {"effort": "medium"}
    assert "reasoning" not in body
    client, transport = _anthropic(replace(policy.models.researcher, effort=None), ok)
    client.complete("Plan.")
    assert "output_config" not in json.loads(transport.calls[0].body or b"{}")
    xai = MapTransport({"/v1/responses": HttpResponse(200, (FIXTURES / "xai_response.json").read_bytes())})
    XAIClient(policy.models.critic, transport=xai, api_key="xai-synthetic-NOTAKEY-0000000000").complete("Review.")
    body = json.loads(xai.calls[0].body or b"{}")
    assert body["reasoning"] == {"effort": "high"}
    assert "output_config" not in body


def _raw_policy() -> dict:
    path = Path(__file__).resolve().parents[1] / "config" / "policy.toml"
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_effort_is_validated_at_policy_load() -> None:
    raw = _raw_policy()
    raw["models"]["researcher"]["effort"] = "MAX"
    assert policy_from_mapping(raw).models.researcher.effort == "max"
    raw["models"]["researcher"]["effort"] = "extreme"
    with pytest.raises(PolicyError, match=r"models.researcher.effort must be one of low, medium, high, xhigh, max"):
        policy_from_mapping(raw)
    raw = _raw_policy()
    raw["models"]["critic"]["effort"] = "max"
    with pytest.raises(PolicyError, match=r"models.critic.effort must be one of low, medium, high, xhigh for xai"):
        policy_from_mapping(raw)
    raw = _raw_policy()
    raw["models"]["critic"]["effort"] = 3
    with pytest.raises(PolicyError, match="models.critic.effort must be a string"):
        policy_from_mapping(raw)
    raw = _raw_policy()
    del raw["models"]["synthesizer"]["effort"]
    assert policy_from_mapping(raw).models.synthesizer.effort is None

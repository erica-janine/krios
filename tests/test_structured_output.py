"""Structured outputs: every JSON task sends its schema to the provider.

The schema comes from the same pydantic model the strict parser checks, so
there is one source of truth. The parser is unchanged and still rejects a
fence or a preface. Every call goes through a map transport or a MockLLM; no
test opens a socket. Keys are synthetic strings.
"""

from __future__ import annotations

import ast
import json
from dataclasses import replace
from pathlib import Path

import pytest
import tomllib

from krios.http import HttpResponse, MapTransport
from krios.policy import PolicyError, load_policy, policy_from_mapping
from krios.providers.anthropic import AnthropicClient
from krios.providers.xai import XAIClient
from krios.shuriken.agents import critic, extractor, researcher, synthesizer
from krios.shuriken.agents import schemas as s
from krios.shuriken.agents.schema import ExtractorOutput, ExtractorSchemaError, parse_extractor_output
from krios.structured import dropped_constraints, output_schema, wire_schema
from test_budget_retention import _events, _mock, _session
from test_p3 import QUESTION

FIXTURES = Path(__file__).parent / "fixtures"
AGENTS = Path(__file__).resolve().parents[1] / "src" / "krios" / "shuriken" / "agents"

# Every JSON task, the model its reply is parsed as, and its wire name.
TASKS = {
    "researcher_plans": s.PlanBatch,
    "researcher_follow_up": s.FollowUpProposal,
    "critic_plan_score": s.PlanScoreOutput,
    "critic_tier_challenge": s.TierChallengeOutput,
    "critic_contradiction_brief": s.BriefOutput,
    "critic_draft_review": s.DraftReviewOutput,
    "synthesizer_draft": s.SynthesisDraft,
    "extractor_evaluator": ExtractorOutput,
}

# Keywords Anthropic's structured outputs reject (platform.claude.com,
# build-with-claude/structured-outputs, "Not supported").
UNSUPPORTED = {"minLength", "maxLength", "minimum", "maximum", "exclusiveMinimum",
               "exclusiveMaximum", "multipleOf", "oneOf", "not"}


def _walk(node, visit):
    if isinstance(node, dict):
        visit(node)
        for value in node.values():
            _walk(value, visit)
    elif isinstance(node, list):
        for item in node:
            _walk(item, visit)


def test_each_agent_task_ships_the_schema_of_the_model_it_parses() -> None:
    shipped = {**researcher._SCHEMAS, **critic._SCHEMAS, **synthesizer._SCHEMAS,
               "extractor_evaluator": extractor._SCHEMA}
    assert set(shipped) == set(TASKS)
    for name, model in TASKS.items():
        assert shipped[name].name == name
        assert shipped[name].schema == wire_schema(model)


def test_every_model_call_in_the_agents_passes_an_output_schema() -> None:
    calls = 0
    for path in AGENTS.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "complete":
                calls += 1
                assert "output_schema" in {kw.arg for kw in node.keywords}, f"{path.name}:{node.lineno}"
    assert calls == 8


def test_wire_schemas_fit_the_provider_subset() -> None:
    for name, model in TASKS.items():
        schema = wire_schema(model)
        unions = 0

        def visit(node):
            nonlocal unions
            assert not UNSUPPORTED & set(node), (name, UNSUPPORTED & set(node))
            assert node.get("minItems", 0) in (0, 1), name
            if node.get("type") == "object":
                assert node["additionalProperties"] is False, name
                assert node["required"] == list(node["properties"]), name
            if "anyOf" in node:
                unions += 1
                assert not {"type", "properties"} & set(node), name
            ref = node.get("$ref")
            if ref is not None:
                assert ref.startswith("#/$defs/") and ref.removeprefix("#/$defs/") in schema["$defs"], name

        _walk(schema, visit)
        assert schema["type"] == "object"
        assert unions <= 16, name  # Anthropic's union-parameter limit
        json.dumps(schema)  # serialisable


def test_dropped_constraints_are_listed_and_pydantic_still_enforces_them() -> None:
    assert dropped_constraints(s.PlanScoreOutput) == ("/relevance:maximum", "/relevance:minimum")
    assert "#ContestedClaim/evidence_ids:minItems=2->1" in dropped_constraints(s.SynthesisDraft)
    assert dropped_constraints(s.DraftReviewOutput) == ()
    with pytest.raises(s.SchemaError):
        s.parse_model(json.dumps({"relevance": 1.5, "element_ids": [], "note": ""}), s.PlanScoreOutput)


def test_the_parser_still_rejects_a_fence_and_a_preface() -> None:
    bare = json.dumps({"accept": True, "excerpt_ids": ["e1"], "claim_ids": [], "note": ""})
    assert s.parse_model(bare, s.DraftReviewOutput)
    for text in (f"```json\n{bare}\n```", f"Here is the JSON:\n{bare}"):
        with pytest.raises(s.SchemaError):
            s.parse_model(text, s.DraftReviewOutput)
    with pytest.raises(ExtractorSchemaError):
        parse_extractor_output("```json\n{}\n```")


def test_anthropic_sends_output_config_format_beside_effort() -> None:
    policy = load_policy()
    schema = output_schema(ExtractorOutput, "extractor_evaluator")
    transport = MapTransport({"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())})
    client = AnthropicClient(policy.models.extractor_evaluator, transport=transport, api_key="sk-ant-synthetic-NOTAKEY-1")
    client.complete("Extract.", output_schema=schema)
    body = json.loads(transport.calls[0].body or b"{}")
    assert body["output_config"] == {
        "effort": "medium",
        "format": {"type": "json_schema", "schema": wire_schema(ExtractorOutput)},
    }
    assert "text" not in body and "response_format" not in body


def test_xai_sends_text_format_json_schema_strict() -> None:
    policy = load_policy()
    schema = output_schema(s.PlanScoreOutput, "critic_plan_score")
    transport = MapTransport({"/v1/responses": HttpResponse(200, (FIXTURES / "xai_response.json").read_bytes())})
    XAIClient(policy.models.critic, transport=transport, api_key="xai-synthetic-NOTAKEY-0").complete(
        "Score.", output_schema=schema
    )
    body = json.loads(transport.calls[0].body or b"{}")
    assert body["text"] == {
        "format": {
            "type": "json_schema",
            "name": "critic_plan_score",
            "schema": wire_schema(s.PlanScoreOutput),
            "strict": True,
        }
    }
    assert body["reasoning"] == {"effort": "high"}


def test_toggle_off_or_no_schema_sends_no_format() -> None:
    policy = load_policy()
    schema = output_schema(s.BriefOutput, "critic_contradiction_brief")
    ok = {"/v1/messages": HttpResponse(200, (FIXTURES / "anthropic_message.json").read_bytes())}
    for spec, passed in ((replace(policy.models.synthesizer, structured_output=False), schema),
                         (policy.models.synthesizer, None)):
        transport = MapTransport(ok)
        AnthropicClient(spec, transport=transport, api_key="sk-ant-synthetic-NOTAKEY-1").complete("x", output_schema=passed)
        assert json.loads(transport.calls[0].body or b"{}")["output_config"] == {"effort": "high"}
    transport = MapTransport({"/v1/responses": HttpResponse(200, (FIXTURES / "xai_response.json").read_bytes())})
    XAIClient(replace(policy.models.critic, structured_output=False), transport=transport,
              api_key="xai-synthetic-NOTAKEY-0").complete("x", output_schema=schema)
    assert "text" not in json.loads(transport.calls[0].body or b"{}")


def _raw_policy() -> dict:
    path = Path(__file__).resolve().parents[1] / "config" / "policy.toml"
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_structured_output_policy_toggle_defaults_true_and_is_validated() -> None:
    policy = load_policy()
    for spec in (policy.models.researcher, policy.models.synthesizer,
                 policy.models.extractor_evaluator, policy.models.critic):
        assert spec.structured_output is True
    raw = _raw_policy()
    del raw["models"]["critic"]["structured_output"]
    assert policy_from_mapping(raw).models.critic.structured_output is True
    raw["models"]["critic"]["structured_output"] = False
    assert policy_from_mapping(raw).models.critic.structured_output is False
    raw["models"]["critic"]["structured_output"] = "yes"
    with pytest.raises(PolicyError, match="structured_output must be a boolean"):
        policy_from_mapping(raw)


def test_mock_run_passes_schemas_and_logs_structured_output(tmp_path: Path) -> None:
    planner, extractor_llm = _mock(), _mock()
    session = _session(tmp_path, load_policy(), planner=planner, extractor=extractor_llm)
    session.start(QUESTION)
    session.approve("Scope is right")
    names = {call["output_schema"] for call in planner.calls + extractor_llm.calls}
    assert None not in names
    assert {"researcher_plans", "critic_plan_score", "extractor_evaluator"} <= names
    models = [event for event in _events(session.run_dir) if event["event"] == "models"]
    assert models[0]["structured_output"] == {
        "researcher": True,
        "extractor_evaluator": True,
        "critic": True,
        "synthesizer": True,
    }

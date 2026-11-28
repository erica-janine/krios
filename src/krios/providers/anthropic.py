"""Anthropic Messages API client.

The key is read from ``ANTHROPIC_API_KEY`` or passed in by the factory.
It is sent as the ``x-api-key`` header and is never written into the URL,
the run log, or an exception message.
"""

from __future__ import annotations

import json
import os

from krios.http import HttpTransport, error_detail
from krios.llm import LLMClient, LLMResponse, OutputSchema
from krios.policy import ModelSpec
from krios.providers.errors import LLMConfigError

_API_VERSION = "2023-06-01"
_DEFAULT_BASE = "https://api.anthropic.com"
# max_tokens caps thinking plus answer text. The 5.5 models always think
# adaptively, and at high effort 2048 could be spent before any text is
# written. Only tokens actually produced are billed, and the run's cost
# ceiling still applies.
_MAX_OUTPUT_TOKENS = 16000


def anthropic_api_key() -> str:
    """Return ``ANTHROPIC_API_KEY``. Raise when it is missing."""
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise LLMConfigError("ANTHROPIC_API_KEY is not set")
    return key


def parse_anthropic_body(body: bytes) -> str:
    """Pull the text blocks out of a Messages API response. Do not repair them."""
    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise LLMConfigError("Anthropic response was not JSON") from exc
    parts: list[str] = []
    content = payload.get("content")
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
                parts.append(block["text"])
    text = "".join(parts).strip()
    if not text:
        raise LLMConfigError("Anthropic response had no text")
    return text


def parse_anthropic_usage(body: bytes) -> tuple[int | None, int | None]:
    """Return ``(input_tokens, output_tokens)`` from ``usage``, or None for a missing count.

    Cache writes and cache reads are added to the input count. Pricing them at
    the base input rate overstates the cost, which is the safe direction.
    """
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return None, None
    usage = payload.get("usage") if isinstance(payload, dict) else None
    if not isinstance(usage, dict):
        return None, None
    input_tokens = _count(usage.get("input_tokens"))
    if input_tokens is not None:
        for key in ("cache_creation_input_tokens", "cache_read_input_tokens"):
            input_tokens += _count(usage.get(key)) or 0
    return input_tokens, _count(usage.get("output_tokens"))


def _count(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return None
    return value


class AnthropicClient(LLMClient):
    """One Anthropic model, as named by the policy."""

    def __init__(self, spec: ModelSpec, *, transport: HttpTransport, api_key: str) -> None:
        if spec.provider != "anthropic":
            raise LLMConfigError("AnthropicClient requires the anthropic provider")
        self.spec = spec
        self.transport = transport
        self.api_key = api_key
        self.base = (spec.api_base or _DEFAULT_BASE).rstrip("/")

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        temp = self.spec.temperature if temperature is None else temperature
        body: dict[str, object] = {
            "model": self.spec.model,
            "max_tokens": _MAX_OUTPUT_TOKENS,
            "messages": [{"role": "user", "content": prompt}],
        }
        # Opus 5.5 and Sonnet 5.5 reject `temperature` (HTTP 400, "deprecated
        # for this model"). The policy marks them supports_temperature = false
        # and the field is left out. For those roles determinism rests on the
        # frozen, hashed plan, the logged outputs, and code-side governance,
        # not on sampling temperature.
        if self.spec.supports_temperature:
            body["temperature"] = temp
        # Effort is how hard the model thinks (depth and cost, not randomness).
        output_config: dict[str, object] = {}
        if self.spec.effort is not None:
            output_config["effort"] = self.spec.effort
        # Structured outputs: the reply is constrained to this JSON Schema, so
        # it comes back as bare JSON with no fence or preface.
        # https://platform.claude.com/docs/en/build-with-claude/structured-outputs
        if output_schema is not None and self.spec.structured_output:
            output_config["format"] = {"type": "json_schema", "schema": output_schema.schema}
        if output_config:
            body["output_config"] = output_config
        if system:
            body["system"] = system
        response = self.transport.request(
            "POST",
            f"{self.base}/v1/messages",
            headers={
                "content-type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": _API_VERSION,
            },
            body=json.dumps(body).encode("utf-8"),
        )
        if response.status >= 400:
            detail = error_detail(response.body)
            suffix = f": {detail}" if detail else ""
            raise LLMConfigError(f"Anthropic request failed with status {response.status}{suffix}")
        input_tokens, output_tokens = parse_anthropic_usage(response.body)
        return LLMResponse(
            text=parse_anthropic_body(response.body),
            model=self.spec.model,
            provider="anthropic",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )

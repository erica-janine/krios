"""xAI Responses API client.

The Critic uses this client. The key is read from ``XAI_API_KEY``. Requests
set ``store`` to false so source text is not retained on the provider side
for later retrieval. The key travels in the Authorization header only.
"""

from __future__ import annotations

import json
import os

from krios.http import HttpTransport, error_detail
from krios.llm import LLMClient, LLMResponse, OutputSchema
from krios.policy import ModelSpec
from krios.providers.errors import LLMConfigError


def xai_api_key() -> str:
    """Return ``XAI_API_KEY``. Raise when it is missing."""
    key = os.environ.get("XAI_API_KEY", "").strip()
    if not key:
        raise LLMConfigError("XAI_API_KEY is not set")
    return key


def parse_xai_body(body: bytes) -> str:
    """Read ``output_text`` or the message items. Do not repair the text."""
    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise LLMConfigError("xAI response was not JSON") from exc
    output_text = payload.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text
    parts: list[str] = []
    output = payload.get("output")
    if isinstance(output, list):
        for item in output:
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and isinstance(block.get("text"), str):
                        parts.append(block["text"])
            elif isinstance(content, str):
                parts.append(content)
    text = "".join(parts).strip()
    if not text:
        raise LLMConfigError("xAI response had no text")
    return text


def parse_xai_usage(body: bytes) -> tuple[int | None, int | None]:
    """Return ``(input_tokens, output_tokens)`` from ``usage``, or None for a missing count.

    On the Responses API, ``output_tokens`` already includes reasoning tokens.
    """
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return None, None
    usage = payload.get("usage") if isinstance(payload, dict) else None
    if not isinstance(usage, dict):
        return None, None
    return _count(usage.get("input_tokens")), _count(usage.get("output_tokens"))


def _count(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return None
    return value


class XAIClient(LLMClient):
    """Grok via the Responses API at the policy's ``api_base``."""

    def __init__(self, spec: ModelSpec, *, transport: HttpTransport, api_key: str) -> None:
        if spec.provider != "xai":
            raise LLMConfigError("XAIClient requires the xai provider")
        if not spec.api_base:
            raise LLMConfigError("models.critic.api_base is required")
        self.spec = spec
        self.transport = transport
        self.api_key = api_key
        self.base = spec.api_base.rstrip("/")

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        temp = self.spec.temperature if temperature is None else temperature
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body: dict[str, object] = {
            "model": self.spec.model,
            "store": False,
            "input": messages,
        }
        if self.spec.supports_temperature:
            body["temperature"] = temp
        # Responses API reasoning depth for grok-4.7 (low/medium/high/xhigh).
        if self.spec.effort is not None:
            body["reasoning"] = {"effort": self.spec.effort}
        # Responses API structured output
        # (https://docs.x.ai/developers/model-capabilities/text/structured-outputs).
        if output_schema is not None and self.spec.structured_output:
            body["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": output_schema.name,
                    "schema": output_schema.schema,
                    "strict": True,
                }
            }
        response = self.transport.request(
            "POST",
            f"{self.base}/responses",
            headers={
                "content-type": "application/json",
                "authorization": f"Bearer {self.api_key}",
            },
            body=json.dumps(body).encode("utf-8"),
        )
        if response.status >= 400:
            detail = error_detail(response.body)
            suffix = f": {detail}" if detail else ""
            raise LLMConfigError(f"xAI request failed with status {response.status}{suffix}")
        input_tokens, output_tokens = parse_xai_usage(response.body)
        return LLMResponse(
            text=parse_xai_body(response.body),
            model=self.spec.model,
            provider="xai",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )

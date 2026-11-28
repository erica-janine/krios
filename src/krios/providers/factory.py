"""Build the LLM client named by policy.

The default mode is mock, including when API keys happen to be present.
Live clients are built only when ``KRIOS_LLM=live``.
"""

from __future__ import annotations

import os
from urllib.parse import urlsplit

from krios.http import HttpTransport, UrllibTransport
from krios.llm import LLMClient
from krios.policy import ModelSpec
from krios.providers.anthropic import AnthropicClient, anthropic_api_key
from krios.providers.errors import LLMConfigError
from krios.providers.mock import MockLLM
from krios.providers.xai import XAIClient, xai_api_key


def llm_mode() -> str:
    """``live`` only when ``KRIOS_LLM`` is ``live``. Every other value is mock."""
    mode = os.environ.get("KRIOS_LLM", "mock").strip().lower()
    return "live" if mode == "live" else "mock"


def build_llm(spec: ModelSpec, *, transport: HttpTransport | None = None) -> LLMClient:
    """Return a mock client unless ``KRIOS_LLM`` is ``live``.

    A caller-supplied transport is used for the live client so tests can
    replay a recorded body. The mock path ignores ``transport``.
    """
    if llm_mode() != "live":
        return MockLLM()
    if spec.provider == "anthropic":
        client_transport = transport or UrllibTransport(
            allow_hosts={_host(spec.api_base or "https://api.anthropic.com")},
            timeout=spec.request_timeout_seconds,
        )
        return AnthropicClient(spec, transport=client_transport, api_key=anthropic_api_key())
    if spec.provider == "xai":
        if not spec.api_base:
            raise LLMConfigError("models.critic.api_base is required")
        client_transport = transport or UrllibTransport(
            allow_hosts={_host(spec.api_base)},
            timeout=spec.request_timeout_seconds,
        )
        return XAIClient(spec, transport=client_transport, api_key=xai_api_key())
    raise LLMConfigError(f"unknown provider {spec.provider}")


def _host(url: str) -> str:
    host = urlsplit(url).hostname
    if not host:
        raise LLMConfigError(f"model api_base has no host: {url}")
    return host

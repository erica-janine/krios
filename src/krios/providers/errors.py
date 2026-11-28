"""Errors raised while configuring or calling a model provider."""

from __future__ import annotations


class LLMConfigError(RuntimeError):
    """The provider is missing a key, a model, or a usable response."""


def is_provider_failure(error: BaseException | str) -> bool:
    """True when a model call failed in transport or at the provider.

    A schema miss, an empty script, or a body that is not the model's JSON
    is a rejected output. Those are not retried. A timeout, a disabled
    network, or an HTTP error such as a credit-balance refusal is retried
    on resume, and it stays inside the run's budget meter.
    """
    if isinstance(error, BaseException):
        text = f"{type(error).__name__}: {error}"
    else:
        text = error
    lowered = text.lower()
    if "no scripted response" in lowered or "had no text" in lowered or "was not json" in lowered:
        return False
    markers = (
        "httperror",
        "httptimeout",
        "networkdisabled",
        "credit balance",
        "timed out",
        "request failed",
        "llmconfigerror",
        "status 400",
        "status 401",
        "status 403",
        "status 408",
        "status 429",
        "status 500",
        "status 502",
        "status 503",
        "status 504",
    )
    return any(marker in lowered for marker in markers)

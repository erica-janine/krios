"""Errors raised while configuring or calling a model provider."""


class LLMConfigError(RuntimeError):
    """The provider is missing a key, a model, or a usable response."""

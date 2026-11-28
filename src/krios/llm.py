"""Provider-agnostic LLM interface for the KRIOS platform.

The LLM handles interpretation and reasoning. Shuriken calls this wrapper.
It does not write the evidence store and it does not decide when to stop.
Deterministic code does that.

Concrete clients live in :mod:`krios.providers`. Tests use ``MockLLM``.
Live clients read ``ANTHROPIC_API_KEY`` and ``XAI_API_KEY`` from the
environment when ``KRIOS_LLM=live``. Nothing in the default test run selects
that mode.

Researcher-facing output is written in UK English. Callers should pass
``krios.output_style.DEFAULT_OUTPUT_STYLE.system_instruction()`` as (or within)
the ``system`` prompt for any call that produces text the researcher reads.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class LLMResponse:
    """Text plus provenance about which model produced it.

    ``input_tokens`` and ``output_tokens`` are the provider's reported usage.
    They stay None when the provider did not report usage. The controller's
    cost meter estimates a missing count from the text length instead.
    """

    text: str
    model: str
    provider: str
    input_tokens: int | None = None
    output_tokens: int | None = None


@dataclass(frozen=True)
class OutputSchema:
    """A JSON Schema the provider must constrain the reply to.

    Built by :func:`krios.structured.output_schema`. A client may ignore it
    (the mock does); the strict parser still checks every reply.
    """

    name: str
    schema: dict[str, Any] = field(hash=False, compare=False)


class LLMClient(ABC):
    """Abstract LLM client. Implement per provider; no keys live in this repo."""

    @abstractmethod
    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        """Return a completion for ``prompt``.

        ``temperature`` overrides the client's configured temperature when
        it is not None. Extraction and review pass 0. ``output_schema`` asks
        the provider for structured output in that shape.
        """


class NullLLM(LLMClient):
    """Placeholder that refuses to run. Prefer ``krios.providers.build_llm``."""

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        raise NotImplementedError("No LLM provider configured.")

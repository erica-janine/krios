"""Scripted LLM client. This is the default in tests.

Responses are chosen from the prompt header that sits before
``<untrusted_data>``. Source text inside that wrapper cannot select a
different scripted reply.
"""

from __future__ import annotations

import threading

from krios.llm import LLMClient, LLMResponse, OutputSchema
from krios.providers.errors import LLMConfigError

_MARKER = "<untrusted_data>"


class MockLLM(LLMClient):
    """Return scripted text. Records each call. Never opens a socket."""

    def __init__(
        self,
        *,
        by_source: dict[str, str] | None = None,
        by_task: dict[str, str] | None = None,
        text: str | None = None,
        usage: tuple[int, int] | None = None,
    ) -> None:
        self.by_source = dict(by_source or {})
        self.by_task = dict(by_task or {})
        self.text = text
        # Optional (input_tokens, output_tokens) reported on every reply.
        # Budget tests use it. Without it a mock reply reports no usage and
        # the cost meter charges nothing for it.
        self.usage = usage
        self.calls: list[dict[str, str | float | None]] = []
        self._lock = threading.Lock()

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float | None = None,
        output_schema: OutputSchema | None = None,
    ) -> LLMResponse:
        with self._lock:
            self.calls.append(
                {
                    "prompt": prompt,
                    "system": system,
                    "temperature": temperature,
                    "output_schema": output_schema.name if output_schema else None,
                }
            )
        header, _, _ = prompt.partition(_MARKER)
        for source_id, scripted in self.by_source.items():
            if f"Source-Id: {source_id}" in header:
                return self._reply(scripted)
        header_lines = set(header.splitlines())
        for task_id, scripted in self.by_task.items():
            if f"Task: {task_id}" in header_lines:
                return self._reply(scripted)
        if self.text is not None and not self.by_source and not self.by_task:
            return self._reply(self.text)
        raise LLMConfigError("mock provider has no scripted response for this prompt")

    def _reply(self, text: str) -> LLMResponse:
        if self.usage is None:
            return LLMResponse(text=text, model="mock", provider="mock")
        return LLMResponse(
            text=text,
            model="mock",
            provider="mock",
            input_tokens=self.usage[0],
            output_tokens=self.usage[1],
        )

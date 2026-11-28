"""Wire schemas for provider structured outputs.

Each agent output model in ``krios.shuriken.agents.schemas`` (and the
Extractor-Evaluator's ``ExtractorOutput``) is the one source of truth. This
module turns a model into the JSON Schema sent to the provider so the model
can only return bare JSON of that shape. The strict parser is unchanged: it
still rejects a fence, a preface, or an extra key.

The wire schema is the pydantic schema with keywords the providers cannot
enforce removed. Anthropic's structured outputs reject numeric and string
length constraints and any ``minItems`` above 1
(https://platform.claude.com/docs/en/build-with-claude/structured-outputs,
"Supported features" / "Not supported"). Every object gets
``additionalProperties: false`` and lists every property as required, which
keeps Anthropic's optional-parameter count at zero. Dropped constraints are
still enforced by pydantic when the reply is parsed.
"""

from __future__ import annotations

import copy
from functools import lru_cache
from typing import Any

from pydantic import BaseModel

from krios.llm import OutputSchema

# Keywords dropped from the wire schema. Pydantic still checks each of them.
DROPPED_KEYWORDS = (
    "minLength",
    "maxLength",
    "minimum",
    "maximum",
    "exclusiveMinimum",
    "exclusiveMaximum",
    "multipleOf",
    "title",
    "description",
    "default",
)


def output_schema(model: type[BaseModel], name: str) -> OutputSchema:
    """Return the named wire schema for ``model``."""
    return OutputSchema(name=name, schema=wire_schema(model))


@lru_cache(maxsize=None)
def _cached(model: type[BaseModel]) -> tuple[dict[str, Any], tuple[str, ...]]:
    dropped: list[str] = []
    schema = _clean(model.model_json_schema(), dropped, "")
    return schema, tuple(dropped)


def wire_schema(model: type[BaseModel]) -> dict[str, Any]:
    """The provider-safe JSON Schema for ``model``. A fresh copy each call."""
    return copy.deepcopy(_cached(model)[0])


def dropped_constraints(model: type[BaseModel]) -> tuple[str, ...]:
    """Validation keywords removed from the wire schema, as ``path:keyword``.

    ``title``, ``description`` and ``default`` are annotations (docstrings
    meant for developers, not instructions to the model), so they are not
    listed.
    """
    annotations = (":title", ":description", ":default")
    return tuple(item for item in _cached(model)[1] if not item.endswith(annotations))


def _clean(node: Any, dropped: list[str], path: str) -> Any:
    if isinstance(node, list):
        return [_clean(item, dropped, path) for item in node]
    if not isinstance(node, dict):
        return node
    out: dict[str, Any] = {}
    for key, value in node.items():
        if key in DROPPED_KEYWORDS:
            dropped.append(f"{path or '/'}:{key}")
            continue
        if key == "minItems" and isinstance(value, int) and value > 1:
            dropped.append(f"{path or '/'}:minItems={value}->1")
            out[key] = 1
            continue
        if key == "properties" and isinstance(value, dict):
            out[key] = {name: _clean(sub, dropped, f"{path}/{name}") for name, sub in value.items()}
            continue
        if key == "$defs" and isinstance(value, dict):
            out[key] = {name: _clean(sub, dropped, f"#{name}") for name, sub in value.items()}
            continue
        out[key] = _clean(value, dropped, path)
    if out.get("type") == "object" or "properties" in out:
        out["additionalProperties"] = False
        out["required"] = list(out.get("properties", {}))
    return out

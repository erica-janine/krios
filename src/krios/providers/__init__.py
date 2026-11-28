"""Model providers for KRIOS.

``build_llm`` returns ``MockLLM`` unless ``KRIOS_LLM=live``. Live clients
read ``ANTHROPIC_API_KEY`` and ``XAI_API_KEY`` from the environment.
"""

from krios.providers.factory import build_llm
from krios.providers.mock import MockLLM

__all__ = ["MockLLM", "build_llm"]

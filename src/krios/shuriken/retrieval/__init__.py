"""Shuriken retrieval adapters.

OpenAlex and Zotero normalize onto the evidence-store source schema. Dedupe
uses the P1 identity rules. Pass an HTTP transport in tests. Live calls read
the OpenAlex mailto from the CLI flag, ``OPENALEX_MAILTO``, or the policy
file, and the Zotero key from the environment. A loader failure is returned
with its reason so the controller can log it.
"""

from krios.shuriken.retrieval.dedupe import MultiAdapterSearch, dedupe_works
from krios.shuriken.retrieval.live import openalex_from_env, zotero_from_env
from krios.shuriken.retrieval.openalex import OpenAlexAdapter, openalex_mailto
from krios.shuriken.retrieval.types import RetrievedWork, SourceAdapter
from krios.shuriken.retrieval.zotero import ZoteroAdapter, zotero_credentials

__all__ = [
    "MultiAdapterSearch",
    "OpenAlexAdapter",
    "RetrievedWork",
    "SourceAdapter",
    "ZoteroAdapter",
    "dedupe_works",
    "openalex_from_env",
    "openalex_mailto",
    "zotero_credentials",
    "zotero_from_env",
]
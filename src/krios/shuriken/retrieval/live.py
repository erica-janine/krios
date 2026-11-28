"""Live adapters. They read secrets from the environment and use urllib.

pytest sets ``KRIOS_NETWORK=disabled``, so these clients refuse to open a
socket during tests. Pass a ``MapTransport`` to the adapter classes directly
when replaying a fixture.
"""

from __future__ import annotations

from krios.http import UrllibTransport
from krios.policy import Policy, load_policy
from krios.shuriken.retrieval.errors import RetrievalError
from krios.shuriken.retrieval.normalize import host_of
from krios.shuriken.retrieval.openalex import OpenAlexAdapter, openalex_mailto
from krios.shuriken.retrieval.types import AdapterFailure, SourceAdapter
from krios.shuriken.retrieval.zotero import ZoteroAdapter, zotero_credentials, zotero_library_type


def openalex_from_env(
    mailto: str | None = None,
    *,
    api_base: str | None = None,
    policy: Policy | None = None,
) -> OpenAlexAdapter:
    """OpenAlex client. ``mailto`` overrides ``OPENALEX_MAILTO``, which overrides policy."""
    rules = policy or load_policy()
    base = (api_base or rules.retrieval.openalex_api_base).rstrip("/")
    return OpenAlexAdapter(
        UrllibTransport(allow_hosts={host_of(base)}),
        mailto=openalex_mailto(mailto, policy_value=rules.retrieval.openalex_mailto),
        api_base=base,
    )


def zotero_from_env(*, api_base: str | None = None, policy: Policy | None = None) -> ZoteroAdapter:
    """Zotero client using the environment key, library id, and library type."""
    rules = policy or load_policy()
    base = (api_base or rules.retrieval.zotero_api_base).rstrip("/")
    api_key, library_id = zotero_credentials()
    return ZoteroAdapter(
        UrllibTransport(allow_hosts={host_of(base)}),
        api_key=api_key,
        library_id=library_id,
        library_type=zotero_library_type(),
        api_base=base,
    )


def load_live_adapters(
    *,
    policy: Policy | None = None,
    mailto: str | None = None,
) -> tuple[list[SourceAdapter], tuple[AdapterFailure, ...]]:
    """Load every live adapter that can be built.

    A failure is returned with its reason. It is not raised, so one missing
    credential does not hide the adapter that did load. The caller logs the
    failure. No adapter is contacted here.
    """
    rules = policy or load_policy()
    found: list[SourceAdapter] = []
    failures: list[AdapterFailure] = []
    for name, build in (
        ("openalex", lambda: openalex_from_env(mailto, policy=rules)),
        ("zotero", lambda: zotero_from_env(policy=rules)),
    ):
        try:
            found.append(build())
        except RetrievalError as exc:
            failures.append(AdapterFailure(name, str(exc)))
    return found, tuple(failures)

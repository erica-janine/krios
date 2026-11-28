"""HTTP transport for provider and retrieval clients.

Tests pass a ``MapTransport`` loaded with fixtures. The urllib transport is
the live one, and it refuses to run when ``KRIOS_NETWORK=disabled`` (pytest
sets that). Redirects are refused. The API key never goes in the URL.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class HttpError(RuntimeError):
    """A request was refused or the remote side returned an error status.

    ``status`` is the HTTP status when there was one. ``detail`` is the
    provider's own error type and message, truncated and redacted.
    """

    def __init__(self, message: str, *, status: int | None = None, detail: str = "") -> None:
        super().__init__(message)
        self.status = status
        self.detail = detail


_DETAIL_LIMIT = 200


def error_detail(body: bytes | None) -> str:
    """Pull a short, redacted error type and message out of an error body.

    Handles the Anthropic shape (``{"error": {"type", "message"}}``), the
    OpenAI-style shape, and a plain ``{"error": "..."}`` or ``{"message"}``.
    Falls back to the raw text. Keys never appear: the text is redacted.
    """
    if not body:
        return ""
    text = body.decode("utf-8", errors="replace")
    detail = text.strip()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        payload = None
    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict):
            kind = error.get("type") or error.get("code") or ""
            message = error.get("message") or ""
            detail = f"{kind}: {message}" if kind and message else str(message or kind)
        elif isinstance(error, str):
            code = payload.get("code")
            detail = f"{code}: {error}" if isinstance(code, str) and code else error
        elif isinstance(payload.get("message"), str):
            detail = payload["message"]
    from krios.run_log import redact_text  # local import keeps http free of import cycles

    detail = redact_text(" ".join(str(detail).split()))
    if len(detail) > _DETAIL_LIMIT:
        detail = detail[: _DETAIL_LIMIT - 3] + "..."
    return detail


def status_error(prefix: str, status: int, body: bytes | None) -> HttpError:
    """Build an ``HttpError`` naming the status and the provider's detail."""
    detail = error_detail(body)
    message = f"{prefix} failed with status {status}"
    if detail:
        message = f"{message}: {detail}"
    return HttpError(message, status=status, detail=detail)


class HttpTimeout(HttpError):
    """The remote side did not answer within the transport's timeout."""


class NetworkDisabled(HttpError):
    """Live network is off. Tests and CI set ``KRIOS_NETWORK=disabled``."""


@dataclass(frozen=True)
class HttpResponse:
    """A response body. Headers are lower-cased."""

    status: int
    body: bytes
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RecordedCall:
    """One call observed by ``MapTransport``."""

    method: str
    url: str
    headers: dict[str, str]
    params: dict[str, str]
    body: bytes | None


class HttpTransport(Protocol):
    """The only way a client reaches the network."""

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str],
        params: dict[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        """Perform one request and return the response."""


def assert_allowed(url: str, allow_hosts: set[str]) -> None:
    """Reject a URL whose scheme is not https or whose host is off the list."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme != "https":
        raise HttpError(f"only https URLs are allowed, got {parts.scheme or 'none'}")
    if host not in allow_hosts:
        raise HttpError(f"host {host or '(missing)'} is not on the allowlist")


def join_url(base: str, params: dict[str, str] | None) -> str:
    """Append ``params`` to ``base``. Existing query strings are preserved."""
    if not params:
        return base
    parts = urlsplit(base)
    query = parts.query
    extra = urlencode(params)
    combined = f"{query}&{extra}" if query else extra
    return urlunsplit((parts.scheme, parts.netloc, parts.path, combined, parts.fragment))


class MapTransport:
    """In-memory routes keyed by URL path. This transport never opens a socket."""

    def __init__(self, routes: dict[str, HttpResponse]) -> None:
        self.routes = routes
        self.calls: list[RecordedCall] = []

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str],
        params: dict[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        target = join_url(url, params)
        self.calls.append(
            RecordedCall(
                method=method.upper(),
                url=target,
                headers=dict(headers),
                params=dict(params or {}),
                body=body,
            )
        )
        path = urlsplit(url).path
        if path not in self.routes:
            raise HttpError(f"no fixture for {path}")
        return self.routes[path]


class _RefuseRedirect(HTTPRedirectHandler):
    """Redirects can leave the allowlist, so they are errors."""

    def redirect_request(self, req: Request, fp: object, code: int, msg: str, headers: object, newurl: str) -> None:
        raise HttpError(f"redirect refused: {newurl}")


class UrllibTransport:
    """Live HTTP. Disabled under ``KRIOS_NETWORK=disabled``.

    ``timeout`` is the socket timeout in seconds, applied to the connect and to
    each read. Retrieval keeps the 30-second default. Model clients pass the
    policy's ``request_timeout_seconds`` because a high-effort answer can take
    minutes before the first byte arrives.
    """

    def __init__(self, allow_hosts: set[str], *, timeout: float = 30.0) -> None:
        self.allow_hosts = allow_hosts
        self.timeout = timeout

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str],
        params: dict[str, str] | None = None,
        body: bytes | None = None,
    ) -> HttpResponse:
        target = join_url(url, params)
        assert_allowed(target, self.allow_hosts)
        if os.environ.get("KRIOS_NETWORK", "enabled") == "disabled":
            raise NetworkDisabled("Live network is disabled (KRIOS_NETWORK=disabled).")
        request = Request(target, data=body, headers=headers, method=method.upper())
        opener = build_opener(_RefuseRedirect)
        try:
            with opener.open(request, timeout=self.timeout) as response:
                payload = response.read()
                status = getattr(response, "status", 200)
                header_map = {key.lower(): value for key, value in response.headers.items()}
        except HTTPError as exc:
            try:
                error_body = exc.read()
            except Exception:  # an unreadable error body still reports the status
                error_body = b""
            raise status_error(f"{method.upper()} {urlsplit(target).hostname}", exc.code, error_body) from None
        except TimeoutError:
            raise self._timed_out(method, target) from None
        except URLError as exc:
            if isinstance(exc.reason, TimeoutError):
                raise self._timed_out(method, target) from None
            raise HttpError("request failed") from exc
        if status >= 400:
            raise status_error(f"{method.upper()} {urlsplit(target).hostname}", status, payload)
        return HttpResponse(status=status, body=payload, headers=header_map)

    def _timed_out(self, method: str, target: str) -> HttpTimeout:
        seconds = f"{self.timeout:g}"
        return HttpTimeout(f"{method.upper()} {urlsplit(target).hostname} timed out after {seconds} s")

"""Safe HTTP transport for local OpenAI-compatible inference servers."""

from __future__ import annotations

import json
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import (
    HTTPRedirectHandler,
    ProxyHandler,
    Request,
    build_opener,
)

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
_MAX_RESPONSE_BYTES = 4 * 1024 * 1024


class LocalLLMHTTPError(RuntimeError):
    """A local inference server request failed or violated the response contract."""


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, new_url):
        return None


def validate_loopback_base_url(base_url: str) -> str:
    value = str(base_url or "")
    try:
        parsed = urlparse(value)
        port = parsed.port
    except ValueError as exc:
        raise LocalLLMHTTPError("Invalid local inference server base URL.") from exc
    if (parsed.scheme != "http" or parsed.hostname not in _LOCAL_HOSTS
            or parsed.username or parsed.password or parsed.path not in ("", "/")
            or parsed.query or parsed.fragment
            or (port is not None and not 1 <= port <= 65535)):
        raise LocalLLMHTTPError(
            "Base URL must be plain HTTP on localhost, 127.0.0.1, or ::1.")
    return value.rstrip("/")


def validate_timeout(timeout: float) -> float:
    try:
        value = float(timeout)
    except (TypeError, ValueError) as exc:
        raise LocalLLMHTTPError(
            "timeout must be a number greater than 0 and at most 300 seconds.") from exc
    if not 0 < value <= 300:
        raise LocalLLMHTTPError(
            "timeout must be greater than 0 and at most 300 seconds.")
    return value


def _open_local_request(request: Request, timeout: float):
    opener = build_opener(ProxyHandler({}), _NoRedirectHandler())
    return opener.open(request, timeout=timeout)


def request_json(method: str, path: str, base_url: str, timeout: float,
                 payload: dict | None = None) -> Mapping[str, Any]:
    method = str(method or "").upper()
    if method not in ("GET", "POST"):
        raise LocalLLMHTTPError("Only GET and POST are supported.")
    if (not path.startswith("/") or path.startswith("//")
            or "?" in path or "#" in path or ".." in path.split("/")):
        raise LocalLLMHTTPError("Invalid local inference API path.")
    if method == "GET" and payload is not None:
        raise LocalLLMHTTPError("GET requests cannot include a payload.")

    base_url = validate_loopback_base_url(base_url)
    timeout = validate_timeout(timeout)
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(
        base_url + path,
        data=body,
        headers={"Accept": "application/json",
                 "Content-Type": "application/json"},
        method=method,
    )
    try:
        with _open_local_request(request, timeout) as response:
            raw = response.read(_MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise LocalLLMHTTPError(
            "Local inference server returned HTTP %d for %s."
            % (exc.code, path)) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise LocalLLMHTTPError(
            "Could not connect to the local inference server: %s" % exc) from exc
    if len(raw) > _MAX_RESPONSE_BYTES:
        raise LocalLLMHTTPError("Local inference response exceeded 4 MiB.")
    try:
        decoded = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LocalLLMHTTPError("Local inference server returned invalid JSON.") from exc
    if not isinstance(decoded, Mapping):
        raise LocalLLMHTTPError(
            "Local inference server returned a non-object JSON response.")
    return decoded


__all__ = [
    "LocalLLMHTTPError",
    "request_json",
    "validate_loopback_base_url",
    "validate_timeout",
]

"""Native safe Baikal CalDAV/CardDAV service adapter (repo #129).

Baikal 4.x upstream is GPL-3.0-only PHP + SabreDAV. This module never copies
upstream source, starts PHP silently, exposes remote binding, or sends data to
non-loopback hosts. A separately installed Baikal service is required.
"""
from __future__ import annotations

import shutil
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

REPO = "https://github.com/sabre-io/Baikal"
PACKAGE = "sabre/baikal"
LICENSE = "GPL-3.0-only"
UPSTREAM_COMMIT = "ff3fa4ce57e6628e0101d1e5a30e7e5137cf51ac"
ROOT = "integrations/repo129-baikal"
_METHODS = {"GET", "PROPFIND", "REPORT", "PUT", "DELETE", "MKCALENDAR", "MKCOL", "PROPPATCH"}


def info() -> dict[str, Any]:
    return {
        "number": 129,
        "name": "Baikal",
        "repo": REPO,
        "package": PACKAGE,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "native loopback CalDAV/CardDAV adapter for separately running Baikal",
        "native_tools": ["repo129_baikal_request", "repo129_baikal_info"],
        "protocols": ["CalDAV", "CardDAV", "WebDAV"],
        "database": ["SQLite", "MySQL upstream; adapter protocol independent"],
        "php_available": shutil.which("php") is not None,
        "composer_available": shutil.which("composer") is not None,
        "service_required": True,
        "local_only": True,
        "license_boundary": "GPL-3.0-only upstream; no source copy; separate service; original license/credits required",
        "runtime_status": "adapter implemented; no real Baikal runtime tested in this environment",
    }


def _local_base_url(base_url: str) -> str:
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme not in {"http", "https"} or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url must be plain HTTP(S) loopback without credentials/query/fragment")
    host = (parsed.hostname or "").casefold()
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Baikal base_url must be loopback (127.0.0.1, localhost, or ::1); remote services are not allowed")
    return base_url.rstrip("/")


def request_baikal(
    base_url: str,
    method: str,
    path: str = "/",
    *,
    body: str | bytes | None = None,
    content_type: str = "application/xml; charset=utf-8",
    depth: str | None = None,
    username: str | None = None,
    password: str | None = None,
    timeout_seconds: int = 15,
    max_response_bytes: int = 1024 * 1024,
) -> dict[str, Any]:
    """Bounded local CalDAV/CardDAV request; no external network destination.

    HTTP Basic credentials are accepted only from the immediate caller and
    never returned/logged. Against a trusted loopback service this can make
    actual calendar/contact changes with PUT/DELETE; caller policy applies.
    """
    base = _local_base_url(base_url)
    method = method.upper()
    if method not in _METHODS:
        raise ValueError(f"method not allowed: {method}")
    if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or ".." in path or "\\" in path or "?" in path or "#" in path:
        raise ValueError("invalid local collection/item path")
    if len(path) > 2048:
        raise ValueError("path too long")
    if isinstance(body, str):
        payload = body.encode("utf-8")
    elif body is None or isinstance(body, bytes):
        payload = body
    else:
        raise TypeError("body must be string, bytes, or null")
    if payload is not None and len(payload) > 16 * 1024 * 1024:
        raise ValueError("body exceeds 16 MiB")
    if "\r" in content_type or "\n" in content_type or len(content_type) > 256:
        raise ValueError("invalid content_type")
    headers = {"Content-Type": content_type}
    if depth is not None:
        if depth not in {"0", "1", "infinity"}:
            raise ValueError("depth must be 0, 1, or infinity")
        headers["Depth"] = depth
    auth_handler = None
    if username is not None or password is not None:
        if not username or password is None:
            raise ValueError("provide both username and password")
        # Basic auth is limited to already validated loopback URL.
        password_manager = urllib.request.HTTPPasswordMgrWithDefaultRealm()
        password_manager.add_password(None, base, username, password)
        auth_handler = urllib.request.HTTPBasicAuthHandler(password_manager)
    opener = urllib.request.build_opener(auth_handler) if auth_handler is not None else urllib.request.build_opener()
    url = base + urllib.parse.quote(path, safe="/")
    request = urllib.request.Request(url, data=payload, headers=headers, method=method)
    limit = max(1, min(int(max_response_bytes), 16 * 1024 * 1024))
    try:
        with opener.open(request, timeout=max(1, min(int(timeout_seconds), 120))) as response:
            status = response.status
            response_headers = response.headers
            response_body = response.read(limit + 1)
    except urllib.error.HTTPError as exc:
        with exc:
            status = exc.code
            response_headers = exc.headers
            response_body = exc.read(limit + 1)
    truncated = len(response_body) > limit
    return {
        "ok": 200 <= status < 300,
        "status": status,
        "method": method,
        "url": url,
        "body": response_body[:limit].decode("utf-8", errors="replace"),
        "content_type": response_headers.get("Content-Type", ""),
        "etag": response_headers.get("ETag", ""),
        "truncated": truncated,
    }


def tool_request(**kwargs: Any) -> dict[str, Any]:
    try:
        return request_baikal(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "LICENSE", "info", "request_baikal", "tool_request", "tool_info"]

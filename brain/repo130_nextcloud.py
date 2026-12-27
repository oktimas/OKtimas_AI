"""Native Nextcloud Server API/WebDAV adapter (repo #130).

Nextcloud Server is AGPL-3.0-or-later and is a separate PHP service. This
module only makes explicitly authorized HTTPS/loopback requests; it never
vendors upstream source, starts PHP, changes server settings, or hides secrets.
"""
from __future__ import annotations

import shutil
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

REPO = "https://github.com/nextcloud/server"
PACKAGE = "nextcloud/server"
LICENSE = "AGPL-3.0-or-later"
UPSTREAM_COMMIT = "43db0d067b976c4861fd97f7d2b9da1df9b61542"
_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "PROPFIND", "REPORT", "PROPPATCH", "MKCOL", "MKCALENDAR"}


def info() -> dict[str, Any]:
    return {
        "number": 130,
        "name": "Nextcloud Server",
        "repo": REPO,
        "package": PACKAGE,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "native secure API + WebDAV/CalDAV/CardDAV + OCS adapter for separate Nextcloud",
        "native_tools": ["repo130_nextcloud_request", "repo130_nextcloud_info"],
        "features": ["files WebDAV", "CalDAV", "CardDAV", "OCS/API", "optional apps/admin exposed only through Nextcloud itself"],
        "php_available": shutil.which("php") is not None,
        "composer_available": shutil.which("composer") is not None,
        "service_required": True,
        "default_local_only": True,
        "remote_opt_in": "allow_remote=true + HTTPS; no unknown network",
        "secrets": "Basic app-password or Bearer token only; never returned/logged; no URL credentials",
        "runtime_status": "adapter implemented; no real Nextcloud PHP runtime tested in this environment",
        "license_boundary": "AGPL-3.0-or-later; no source copy; separate service; network users' source-access obligations apply",
    }


def _base_url(base_url: str, allow_remote: bool) -> str:
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme not in {"http", "https"} or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url must be plain HTTP(S) without credentials/query/fragment")
    host = (parsed.hostname or "").casefold()
    loopback = host in {"127.0.0.1", "localhost", "::1"}
    if not loopback:
        if not allow_remote:
            raise ValueError("remote Nextcloud requires allow_remote=true")
        if parsed.scheme != "https":
            raise ValueError("remote Nextcloud requires HTTPS")
    if not host:
        raise ValueError("base_url host is required")
    return base_url.rstrip("/")


def request_nextcloud(
    base_url: str,
    method: str,
    path: str = "/",
    *,
    body: str | bytes | None = None,
    content_type: str = "application/json",
    depth: str | None = None,
    auth_mode: str = "none",
    username: str | None = None,
    password: str | None = None,
    token: str | None = None,
    allow_remote: bool = False,
    ocs_api_request: bool = False,
    timeout_seconds: int = 15,
    max_response_bytes: int = 1024 * 1024,
) -> dict[str, Any]:
    """Bounded explicit Nextcloud request; no arbitrary headers/config/exec."""
    base = _base_url(base_url, allow_remote)
    method = method.upper()
    if method not in _METHODS:
        raise ValueError(f"method not allowed: {method}")
    if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or ".." in path or "\\" in path or "?" in path or "#" in path:
        raise ValueError("invalid local API/DAV path")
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
    if auth_mode not in {"none", "basic", "bearer"}:
        raise ValueError("auth_mode must be none, basic, or bearer")
    if "\r" in content_type or "\n" in content_type or len(content_type) > 256:
        raise ValueError("invalid content_type")
    headers = {"Content-Type": content_type}
    if depth is not None:
        if depth not in {"0", "1", "infinity"}:
            raise ValueError("depth must be 0, 1, or infinity")
        headers["Depth"] = depth
    if ocs_api_request:
        headers["OCS-APIRequest"] = "true"
    password_manager = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    auth_handler = None
    if auth_mode == "basic":
        if not username or password is None:
            raise ValueError("basic auth requires username and password")
        password_manager.add_password(None, base, username, password)
        auth_handler = urllib.request.HTTPBasicAuthHandler(password_manager)
    elif auth_mode == "bearer":
        if not token or "\r" in token or "\n" in token or len(token) > 8192:
            raise ValueError("bearer auth requires a bounded token without line breaks")
        headers["Authorization"] = "Bearer " + token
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
        return request_nextcloud(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "LICENSE", "info", "request_nextcloud", "tool_request", "tool_info"]

"""Auth.js integration for OKTIMAS.

Auth.js (unverified) [419] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextauthjs/next-auth

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NEXT_AUTH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXT_AUTH_ENDPOINT = _val
        break
_NEXT_AUTH_AVAILABLE = bool(_NEXT_AUTH_ENDPOINT)
_NEXT_AUTH_IMPORT_ERROR = None if _NEXT_AUTH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Auth.js adapter"
)


_logger = logging.getLogger("oktimas.next_auth")


def is_next_auth_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXT_AUTH_AVAILABLE


def next_auth_memory_add(text: str, namespace: str = "next_auth") -> str:
    """Store a note in the OKTIMAS memory layer under the Auth.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def next_auth_memory_search(query: str, namespace: str = "next_auth", k: int = 3) -> list:
    """Search OKTIMAS memory for Auth.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def next_auth_get_info() -> dict:
    """Return Auth.js integration info for discovery/registry."""
    return {
        "name": "Auth.js",
        "repo": "https://github.com/nextauthjs/next-auth",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXT_AUTH_AVAILABLE,
        "load_error": _NEXT_AUTH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_next_auth_available",
            "next_auth_memory_add",
            "next_auth_memory_search",
        ],
    }


__all__ = [
    "is_next_auth_available",
    "next_auth_memory_add",
    "next_auth_memory_search",
    "next_auth_get_info",
]

if _NEXT_AUTH_AVAILABLE:
    _logger.info("Auth.js adapter configured")
else:
    _logger.debug("Auth.js adapter not configured")

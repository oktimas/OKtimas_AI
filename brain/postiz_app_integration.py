"""Postiz integration for OKTIMAS.

Postiz (unverified) [729] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gitroomhq/postiz-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_POSTIZ_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTIZ_APP_ENDPOINT = _val
        break
_POSTIZ_APP_AVAILABLE = bool(_POSTIZ_APP_ENDPOINT)
_POSTIZ_APP_IMPORT_ERROR = None if _POSTIZ_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Postiz adapter"
)


_logger = logging.getLogger("oktimas.postiz_app")


def is_postiz_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTIZ_APP_AVAILABLE


def postiz_app_memory_add(text: str, namespace: str = "postiz_app") -> str:
    """Store a note in the OKTIMAS memory layer under the Postiz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def postiz_app_memory_search(query: str, namespace: str = "postiz_app", k: int = 3) -> list:
    """Search OKTIMAS memory for Postiz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def postiz_app_get_info() -> dict:
    """Return Postiz integration info for discovery/registry."""
    return {
        "name": "Postiz",
        "repo": "https://github.com/gitroomhq/postiz-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _POSTIZ_APP_AVAILABLE,
        "load_error": _POSTIZ_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_postiz_app_available",
            "postiz_app_memory_add",
            "postiz_app_memory_search",
        ],
    }


__all__ = [
    "is_postiz_app_available",
    "postiz_app_memory_add",
    "postiz_app_memory_search",
    "postiz_app_get_info",
]

if _POSTIZ_APP_AVAILABLE:
    _logger.info("Postiz adapter configured")
else:
    _logger.debug("Postiz adapter not configured")

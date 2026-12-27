"""postiz-app integration for OKTIMAS.

postiz-app (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gitroomhq/postiz-app

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITROOMHQ_POSTIZ_APP_URL',)
_GITROOMHQ_POSTIZ_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITROOMHQ_POSTIZ_APP_ENDPOINT = _val
        break
_GITROOMHQ_POSTIZ_APP_AVAILABLE = bool(_GITROOMHQ_POSTIZ_APP_ENDPOINT)
_GITROOMHQ_POSTIZ_APP_IMPORT_ERROR = None if _GITROOMHQ_POSTIZ_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the postiz-app adapter"
)


_logger = logging.getLogger("oktimas.gitroomhq_postiz_app")


def is_gitroomhq_postiz_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITROOMHQ_POSTIZ_APP_AVAILABLE


def gitroomhq_postiz_app_memory_add(text: str, namespace: str = "gitroomhq_postiz_app") -> str:
    """Store a note in the OKTIMAS memory layer under the postiz-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitroomhq_postiz_app_memory_search(query: str, namespace: str = "gitroomhq_postiz_app", k: int = 3) -> list:
    """Search OKTIMAS memory for postiz-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitroomhq_postiz_app_get_info() -> dict:
    """Return postiz-app integration info for discovery/registry."""
    return {
        "name": "postiz-app",
        "repo": "https://github.com/gitroomhq/postiz-app",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _GITROOMHQ_POSTIZ_APP_AVAILABLE,
        "load_error": _GITROOMHQ_POSTIZ_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gitroomhq_postiz_app_available",
            "gitroomhq_postiz_app_memory_add",
            "gitroomhq_postiz_app_memory_search",
        ],
    }


__all__ = [
    "is_gitroomhq_postiz_app_available",
    "gitroomhq_postiz_app_memory_add",
    "gitroomhq_postiz_app_memory_search",
    "gitroomhq_postiz_app_get_info",
]

if _GITROOMHQ_POSTIZ_APP_AVAILABLE:
    _logger.info("postiz-app adapter configured")
else:
    _logger.debug("postiz-app adapter not configured")

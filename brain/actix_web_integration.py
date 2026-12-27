"""Actix Web integration for OKTIMAS.

Actix Web (unverified) [519] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/actix/actix-web

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ACTIX_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACTIX_WEB_ENDPOINT = _val
        break
_ACTIX_WEB_AVAILABLE = bool(_ACTIX_WEB_ENDPOINT)
_ACTIX_WEB_IMPORT_ERROR = None if _ACTIX_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Actix Web adapter"
)


_logger = logging.getLogger("oktimas.actix_web")


def is_actix_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACTIX_WEB_AVAILABLE


def actix_web_memory_add(text: str, namespace: str = "actix_web") -> str:
    """Store a note in the OKTIMAS memory layer under the Actix Web namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def actix_web_memory_search(query: str, namespace: str = "actix_web", k: int = 3) -> list:
    """Search OKTIMAS memory for Actix Web notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def actix_web_get_info() -> dict:
    """Return Actix Web integration info for discovery/registry."""
    return {
        "name": "Actix Web",
        "repo": "https://github.com/actix/actix-web",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACTIX_WEB_AVAILABLE,
        "load_error": _ACTIX_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_actix_web_available",
            "actix_web_memory_add",
            "actix_web_memory_search",
        ],
    }


__all__ = [
    "is_actix_web_available",
    "actix_web_memory_add",
    "actix_web_memory_search",
    "actix_web_get_info",
]

if _ACTIX_WEB_AVAILABLE:
    _logger.info("Actix Web adapter configured")
else:
    _logger.debug("Actix Web adapter not configured")

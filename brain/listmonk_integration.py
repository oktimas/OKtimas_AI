"""Listmonk integration for OKTIMAS.

Newsletter and mailing-list API.
https://github.com/knadh/listmonk

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LISTMONK_BASE_URL',)
_LISTMONK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LISTMONK_ENDPOINT = _val
        break
_LISTMONK_AVAILABLE = bool(_LISTMONK_ENDPOINT)
_LISTMONK_IMPORT_ERROR = None if _LISTMONK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Listmonk adapter"
)


_logger = logging.getLogger("oktimas.listmonk")


def is_listmonk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LISTMONK_AVAILABLE


def listmonk_memory_add(text: str, namespace: str = "listmonk") -> str:
    """Store a note in the OKTIMAS memory layer under the Listmonk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def listmonk_memory_search(query: str, namespace: str = "listmonk", k: int = 3) -> list:
    """Search OKTIMAS memory for Listmonk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def listmonk_get_info() -> dict:
    """Return Listmonk integration info for discovery/registry."""
    return {
        "name": "Listmonk",
        "repo": "https://github.com/knadh/listmonk",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _LISTMONK_AVAILABLE,
        "load_error": _LISTMONK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_listmonk_available",
            "listmonk_memory_add",
            "listmonk_memory_search",
        ],
    }


__all__ = [
    "is_listmonk_available",
    "listmonk_memory_add",
    "listmonk_memory_search",
    "listmonk_get_info",
]

if _LISTMONK_AVAILABLE:
    _logger.info("Listmonk adapter configured")
else:
    _logger.debug("Listmonk adapter not configured")

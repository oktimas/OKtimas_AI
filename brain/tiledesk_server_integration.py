"""Tiledesk integration for OKTIMAS.

Tiledesk (unverified) [689] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tiledesk/tiledesk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TILEDESK_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TILEDESK_SERVER_ENDPOINT = _val
        break
_TILEDESK_SERVER_AVAILABLE = bool(_TILEDESK_SERVER_ENDPOINT)
_TILEDESK_SERVER_IMPORT_ERROR = None if _TILEDESK_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tiledesk adapter"
)


_logger = logging.getLogger("oktimas.tiledesk_server")


def is_tiledesk_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TILEDESK_SERVER_AVAILABLE


def tiledesk_server_memory_add(text: str, namespace: str = "tiledesk_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Tiledesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tiledesk_server_memory_search(query: str, namespace: str = "tiledesk_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Tiledesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tiledesk_server_get_info() -> dict:
    """Return Tiledesk integration info for discovery/registry."""
    return {
        "name": "Tiledesk",
        "repo": "https://github.com/Tiledesk/tiledesk",
        "license": "unverified",
        "kind": "adapter",
        "available": _TILEDESK_SERVER_AVAILABLE,
        "load_error": _TILEDESK_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tiledesk_server_available",
            "tiledesk_server_memory_add",
            "tiledesk_server_memory_search",
        ],
    }


__all__ = [
    "is_tiledesk_server_available",
    "tiledesk_server_memory_add",
    "tiledesk_server_memory_search",
    "tiledesk_server_get_info",
]

if _TILEDESK_SERVER_AVAILABLE:
    _logger.info("Tiledesk adapter configured")
else:
    _logger.debug("Tiledesk adapter not configured")

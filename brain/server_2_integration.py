"""Nextcloud Server integration for OKTIMAS.

Nextcloud Server (unverified) [650] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextcloud/server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SERVER_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERVER_2_ENDPOINT = _val
        break
_SERVER_2_AVAILABLE = bool(_SERVER_2_ENDPOINT)
_SERVER_2_IMPORT_ERROR = None if _SERVER_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nextcloud Server adapter"
)


_logger = logging.getLogger("oktimas.server_2")


def is_server_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERVER_2_AVAILABLE


def server_2_memory_add(text: str, namespace: str = "server_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Nextcloud Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def server_2_memory_search(query: str, namespace: str = "server_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Nextcloud Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def server_2_get_info() -> dict:
    """Return Nextcloud Server integration info for discovery/registry."""
    return {
        "name": "Nextcloud Server",
        "repo": "https://github.com/nextcloud/server",
        "license": "unverified",
        "kind": "adapter",
        "available": _SERVER_2_AVAILABLE,
        "load_error": _SERVER_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_server_2_available",
            "server_2_memory_add",
            "server_2_memory_search",
        ],
    }


__all__ = [
    "is_server_2_available",
    "server_2_memory_add",
    "server_2_memory_search",
    "server_2_get_info",
]

if _SERVER_2_AVAILABLE:
    _logger.info("Nextcloud Server adapter configured")
else:
    _logger.debug("Nextcloud Server adapter not configured")

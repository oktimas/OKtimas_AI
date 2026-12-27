"""turtl/server integration for OKTIMAS.

turtl/server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/turtl/server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TURTL_SERVER_URL',)
_TURTL_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TURTL_SERVER_ENDPOINT = _val
        break
_TURTL_SERVER_AVAILABLE = bool(_TURTL_SERVER_ENDPOINT)
_TURTL_SERVER_IMPORT_ERROR = None if _TURTL_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the turtl/server adapter"
)


_logger = logging.getLogger("oktimas.turtl_server")


def is_turtl_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TURTL_SERVER_AVAILABLE


def turtl_server_memory_add(text: str, namespace: str = "turtl_server") -> str:
    """Store a note in the OKTIMAS memory layer under the turtl/server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def turtl_server_memory_search(query: str, namespace: str = "turtl_server", k: int = 3) -> list:
    """Search OKTIMAS memory for turtl/server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def turtl_server_get_info() -> dict:
    """Return turtl/server integration info for discovery/registry."""
    return {
        "name": "turtl/server",
        "repo": "https://github.com/turtl/server",
        "license": "unverified",
        "kind": "adapter",
        "available": _TURTL_SERVER_AVAILABLE,
        "load_error": _TURTL_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_turtl_server_available",
            "turtl_server_memory_add",
            "turtl_server_memory_search",
        ],
    }


__all__ = [
    "is_turtl_server_available",
    "turtl_server_memory_add",
    "turtl_server_memory_search",
    "turtl_server_get_info",
]

if _TURTL_SERVER_AVAILABLE:
    _logger.info("turtl/server adapter configured")
else:
    _logger.debug("turtl/server adapter not configured")

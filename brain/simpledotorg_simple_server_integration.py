"""simpledotorg/simple-server integration for OKTIMAS.

simpledotorg/simple-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simpledotorg/simple-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMPLEDOTORG_SIMPLE_SERVER_URL',)
_SIMPLEDOTORG_SIMPLE_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMPLEDOTORG_SIMPLE_SERVER_ENDPOINT = _val
        break
_SIMPLEDOTORG_SIMPLE_SERVER_AVAILABLE = bool(_SIMPLEDOTORG_SIMPLE_SERVER_ENDPOINT)
_SIMPLEDOTORG_SIMPLE_SERVER_IMPORT_ERROR = None if _SIMPLEDOTORG_SIMPLE_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the simpledotorg/simple-server adapter"
)


_logger = logging.getLogger("oktimas.simpledotorg_simple_server")


def is_simpledotorg_simple_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMPLEDOTORG_SIMPLE_SERVER_AVAILABLE


def simpledotorg_simple_server_memory_add(text: str, namespace: str = "simpledotorg_simple_server") -> str:
    """Store a note in the OKTIMAS memory layer under the simpledotorg/simple-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simpledotorg_simple_server_memory_search(query: str, namespace: str = "simpledotorg_simple_server", k: int = 3) -> list:
    """Search OKTIMAS memory for simpledotorg/simple-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simpledotorg_simple_server_get_info() -> dict:
    """Return simpledotorg/simple-server integration info for discovery/registry."""
    return {
        "name": "simpledotorg/simple-server",
        "repo": "https://github.com/simpledotorg/simple-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMPLEDOTORG_SIMPLE_SERVER_AVAILABLE,
        "load_error": _SIMPLEDOTORG_SIMPLE_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simpledotorg_simple_server_available",
            "simpledotorg_simple_server_memory_add",
            "simpledotorg_simple_server_memory_search",
        ],
    }


__all__ = [
    "is_simpledotorg_simple_server_available",
    "simpledotorg_simple_server_memory_add",
    "simpledotorg_simple_server_memory_search",
    "simpledotorg_simple_server_get_info",
]

if _SIMPLEDOTORG_SIMPLE_SERVER_AVAILABLE:
    _logger.info("simpledotorg/simple-server adapter configured")
else:
    _logger.debug("simpledotorg/simple-server adapter not configured")

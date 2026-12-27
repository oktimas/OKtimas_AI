"""Apollo Server integration for OKTIMAS.

Apollo Server (unverified) [534] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apollographql/apollo-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_APOLLO_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APOLLO_SERVER_ENDPOINT = _val
        break
_APOLLO_SERVER_AVAILABLE = bool(_APOLLO_SERVER_ENDPOINT)
_APOLLO_SERVER_IMPORT_ERROR = None if _APOLLO_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apollo Server adapter"
)


_logger = logging.getLogger("oktimas.apollo_server")


def is_apollo_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APOLLO_SERVER_AVAILABLE


def apollo_server_memory_add(text: str, namespace: str = "apollo_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Apollo Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apollo_server_memory_search(query: str, namespace: str = "apollo_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Apollo Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apollo_server_get_info() -> dict:
    """Return Apollo Server integration info for discovery/registry."""
    return {
        "name": "Apollo Server",
        "repo": "https://github.com/apollographql/apollo-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _APOLLO_SERVER_AVAILABLE,
        "load_error": _APOLLO_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apollo_server_available",
            "apollo_server_memory_add",
            "apollo_server_memory_search",
        ],
    }


__all__ = [
    "is_apollo_server_available",
    "apollo_server_memory_add",
    "apollo_server_memory_search",
    "apollo_server_get_info",
]

if _APOLLO_SERVER_AVAILABLE:
    _logger.info("Apollo Server adapter configured")
else:
    _logger.debug("Apollo Server adapter not configured")

"""modelcontextprotocol/servers integration for OKTIMAS.

modelcontextprotocol/servers (unverified) [1131] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/servers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SERVERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERVERS_ENDPOINT = _val
        break
_SERVERS_AVAILABLE = bool(_SERVERS_ENDPOINT)
_SERVERS_IMPORT_ERROR = None if _SERVERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the modelcontextprotocol/servers adapter"
)


_logger = logging.getLogger("oktimas.servers")


def is_servers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERVERS_AVAILABLE


def servers_memory_add(text: str, namespace: str = "servers") -> str:
    """Store a note in the OKTIMAS memory layer under the modelcontextprotocol/servers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def servers_memory_search(query: str, namespace: str = "servers", k: int = 3) -> list:
    """Search OKTIMAS memory for modelcontextprotocol/servers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def servers_get_info() -> dict:
    """Return modelcontextprotocol/servers integration info for discovery/registry."""
    return {
        "name": "modelcontextprotocol/servers",
        "repo": "https://github.com/modelcontextprotocol/servers",
        "license": "unverified",
        "kind": "adapter",
        "available": _SERVERS_AVAILABLE,
        "load_error": _SERVERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_servers_available",
            "servers_memory_add",
            "servers_memory_search",
        ],
    }


__all__ = [
    "is_servers_available",
    "servers_memory_add",
    "servers_memory_search",
    "servers_get_info",
]

if _SERVERS_AVAILABLE:
    _logger.info("modelcontextprotocol/servers adapter configured")
else:
    _logger.debug("modelcontextprotocol/servers adapter not configured")

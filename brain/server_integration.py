"""Bitwarden Server integration for OKTIMAS.

Bitwarden Server (unverified) [420] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bitwarden/server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERVER_ENDPOINT = _val
        break
_SERVER_AVAILABLE = bool(_SERVER_ENDPOINT)
_SERVER_IMPORT_ERROR = None if _SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bitwarden Server adapter"
)


_logger = logging.getLogger("oktimas.server")


def is_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERVER_AVAILABLE


def server_memory_add(text: str, namespace: str = "server") -> str:
    """Store a note in the OKTIMAS memory layer under the Bitwarden Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def server_memory_search(query: str, namespace: str = "server", k: int = 3) -> list:
    """Search OKTIMAS memory for Bitwarden Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def server_get_info() -> dict:
    """Return Bitwarden Server integration info for discovery/registry."""
    return {
        "name": "Bitwarden Server",
        "repo": "https://github.com/bitwarden/server",
        "license": "unverified",
        "kind": "adapter",
        "available": _SERVER_AVAILABLE,
        "load_error": _SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_server_available",
            "server_memory_add",
            "server_memory_search",
        ],
    }


__all__ = [
    "is_server_available",
    "server_memory_add",
    "server_memory_search",
    "server_get_info",
]

if _SERVER_AVAILABLE:
    _logger.info("Bitwarden Server adapter configured")
else:
    _logger.debug("Bitwarden Server adapter not configured")

"""NATS integration for OKTIMAS.

NATS (unverified) [1142] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nats-io/nats-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NATS_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NATS_SERVER_ENDPOINT = _val
        break
_NATS_SERVER_AVAILABLE = bool(_NATS_SERVER_ENDPOINT)
_NATS_SERVER_IMPORT_ERROR = None if _NATS_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NATS adapter"
)


_logger = logging.getLogger("oktimas.nats_server")


def is_nats_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NATS_SERVER_AVAILABLE


def nats_server_memory_add(text: str, namespace: str = "nats_server") -> str:
    """Store a note in the OKTIMAS memory layer under the NATS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nats_server_memory_search(query: str, namespace: str = "nats_server", k: int = 3) -> list:
    """Search OKTIMAS memory for NATS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nats_server_get_info() -> dict:
    """Return NATS integration info for discovery/registry."""
    return {
        "name": "NATS",
        "repo": "https://github.com/nats-io/nats-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _NATS_SERVER_AVAILABLE,
        "load_error": _NATS_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nats_server_available",
            "nats_server_memory_add",
            "nats_server_memory_search",
        ],
    }


__all__ = [
    "is_nats_server_available",
    "nats_server_memory_add",
    "nats_server_memory_search",
    "nats_server_get_info",
]

if _NATS_SERVER_AVAILABLE:
    _logger.info("NATS adapter configured")
else:
    _logger.debug("NATS adapter not configured")

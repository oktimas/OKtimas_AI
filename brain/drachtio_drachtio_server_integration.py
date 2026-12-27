"""drachtio/drachtio-server integration for OKTIMAS.

drachtio/drachtio-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/drachtio/drachtio-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRACHTIO_DRACHTIO_SERVER_URL',)
_DRACHTIO_DRACHTIO_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRACHTIO_DRACHTIO_SERVER_ENDPOINT = _val
        break
_DRACHTIO_DRACHTIO_SERVER_AVAILABLE = bool(_DRACHTIO_DRACHTIO_SERVER_ENDPOINT)
_DRACHTIO_DRACHTIO_SERVER_IMPORT_ERROR = None if _DRACHTIO_DRACHTIO_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the drachtio/drachtio-server adapter"
)


_logger = logging.getLogger("oktimas.drachtio_drachtio_server")


def is_drachtio_drachtio_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRACHTIO_DRACHTIO_SERVER_AVAILABLE


def drachtio_drachtio_server_memory_add(text: str, namespace: str = "drachtio_drachtio_server") -> str:
    """Store a note in the OKTIMAS memory layer under the drachtio/drachtio-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drachtio_drachtio_server_memory_search(query: str, namespace: str = "drachtio_drachtio_server", k: int = 3) -> list:
    """Search OKTIMAS memory for drachtio/drachtio-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drachtio_drachtio_server_get_info() -> dict:
    """Return drachtio/drachtio-server integration info for discovery/registry."""
    return {
        "name": "drachtio/drachtio-server",
        "repo": "https://github.com/drachtio/drachtio-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRACHTIO_DRACHTIO_SERVER_AVAILABLE,
        "load_error": _DRACHTIO_DRACHTIO_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_drachtio_drachtio_server_available",
            "drachtio_drachtio_server_memory_add",
            "drachtio_drachtio_server_memory_search",
        ],
    }


__all__ = [
    "is_drachtio_drachtio_server_available",
    "drachtio_drachtio_server_memory_add",
    "drachtio_drachtio_server_memory_search",
    "drachtio_drachtio_server_get_info",
]

if _DRACHTIO_DRACHTIO_SERVER_AVAILABLE:
    _logger.info("drachtio/drachtio-server adapter configured")
else:
    _logger.debug("drachtio/drachtio-server adapter not configured")

"""FreeRADIUS/freeradius-server integration for OKTIMAS.

FreeRADIUS/freeradius-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freeradius/freeradius-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREERADIUS_FREERADIUS_SERVER_URL',)
_FREERADIUS_FREERADIUS_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREERADIUS_FREERADIUS_SERVER_ENDPOINT = _val
        break
_FREERADIUS_FREERADIUS_SERVER_AVAILABLE = bool(_FREERADIUS_FREERADIUS_SERVER_ENDPOINT)
_FREERADIUS_FREERADIUS_SERVER_IMPORT_ERROR = None if _FREERADIUS_FREERADIUS_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeRADIUS/freeradius-server adapter"
)


_logger = logging.getLogger("oktimas.freeradius_freeradius_server")


def is_freeradius_freeradius_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREERADIUS_FREERADIUS_SERVER_AVAILABLE


def freeradius_freeradius_server_memory_add(text: str, namespace: str = "freeradius_freeradius_server") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeRADIUS/freeradius-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freeradius_freeradius_server_memory_search(query: str, namespace: str = "freeradius_freeradius_server", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeRADIUS/freeradius-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freeradius_freeradius_server_get_info() -> dict:
    """Return FreeRADIUS/freeradius-server integration info for discovery/registry."""
    return {
        "name": "FreeRADIUS/freeradius-server",
        "repo": "https://github.com/freeradius/freeradius-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREERADIUS_FREERADIUS_SERVER_AVAILABLE,
        "load_error": _FREERADIUS_FREERADIUS_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freeradius_freeradius_server_available",
            "freeradius_freeradius_server_memory_add",
            "freeradius_freeradius_server_memory_search",
        ],
    }


__all__ = [
    "is_freeradius_freeradius_server_available",
    "freeradius_freeradius_server_memory_add",
    "freeradius_freeradius_server_memory_search",
    "freeradius_freeradius_server_get_info",
]

if _FREERADIUS_FREERADIUS_SERVER_AVAILABLE:
    _logger.info("FreeRADIUS/freeradius-server adapter configured")
else:
    _logger.debug("FreeRADIUS/freeradius-server adapter not configured")

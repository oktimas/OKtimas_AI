"""Freegle/iznik-server integration for OKTIMAS.

Freegle/iznik-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freegle/iznik-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEGLE_IZNIK_SERVER_URL',)
_FREEGLE_IZNIK_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEGLE_IZNIK_SERVER_ENDPOINT = _val
        break
_FREEGLE_IZNIK_SERVER_AVAILABLE = bool(_FREEGLE_IZNIK_SERVER_ENDPOINT)
_FREEGLE_IZNIK_SERVER_IMPORT_ERROR = None if _FREEGLE_IZNIK_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Freegle/iznik-server adapter"
)


_logger = logging.getLogger("oktimas.freegle_iznik_server")


def is_freegle_iznik_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEGLE_IZNIK_SERVER_AVAILABLE


def freegle_iznik_server_memory_add(text: str, namespace: str = "freegle_iznik_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Freegle/iznik-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freegle_iznik_server_memory_search(query: str, namespace: str = "freegle_iznik_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Freegle/iznik-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freegle_iznik_server_get_info() -> dict:
    """Return Freegle/iznik-server integration info for discovery/registry."""
    return {
        "name": "Freegle/iznik-server",
        "repo": "https://github.com/freegle/iznik-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEGLE_IZNIK_SERVER_AVAILABLE,
        "load_error": _FREEGLE_IZNIK_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freegle_iznik_server_available",
            "freegle_iznik_server_memory_add",
            "freegle_iznik_server_memory_search",
        ],
    }


__all__ = [
    "is_freegle_iznik_server_available",
    "freegle_iznik_server_memory_add",
    "freegle_iznik_server_memory_search",
    "freegle_iznik_server_get_info",
]

if _FREEGLE_IZNIK_SERVER_AVAILABLE:
    _logger.info("Freegle/iznik-server adapter configured")
else:
    _logger.debug("Freegle/iznik-server adapter not configured")

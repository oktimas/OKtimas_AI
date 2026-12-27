"""Rook integration for OKTIMAS.

Rook (unverified) [387] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rook/rook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROOK_URL',)
_ROOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROOK_ENDPOINT = _val
        break
_ROOK_AVAILABLE = bool(_ROOK_ENDPOINT)
_ROOK_IMPORT_ERROR = None if _ROOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rook adapter"
)


_logger = logging.getLogger("oktimas.rook")


def is_rook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROOK_AVAILABLE


def rook_memory_add(text: str, namespace: str = "rook") -> str:
    """Store a note in the OKTIMAS memory layer under the Rook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rook_memory_search(query: str, namespace: str = "rook", k: int = 3) -> list:
    """Search OKTIMAS memory for Rook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rook_get_info() -> dict:
    """Return Rook integration info for discovery/registry."""
    return {
        "name": "Rook",
        "repo": "https://github.com/rook/rook",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROOK_AVAILABLE,
        "load_error": _ROOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rook_available",
            "rook_memory_add",
            "rook_memory_search",
        ],
    }


__all__ = [
    "is_rook_available",
    "rook_memory_add",
    "rook_memory_search",
    "rook_get_info",
]

if _ROOK_AVAILABLE:
    _logger.info("Rook adapter configured")
else:
    _logger.debug("Rook adapter not configured")

"""Neon integration for OKTIMAS.

Neon (unverified) [451] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neondatabase/neon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEON_URL',)
_NEON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEON_ENDPOINT = _val
        break
_NEON_AVAILABLE = bool(_NEON_ENDPOINT)
_NEON_IMPORT_ERROR = None if _NEON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neon adapter"
)


_logger = logging.getLogger("oktimas.neon")


def is_neon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEON_AVAILABLE


def neon_memory_add(text: str, namespace: str = "neon") -> str:
    """Store a note in the OKTIMAS memory layer under the Neon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neon_memory_search(query: str, namespace: str = "neon", k: int = 3) -> list:
    """Search OKTIMAS memory for Neon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neon_get_info() -> dict:
    """Return Neon integration info for discovery/registry."""
    return {
        "name": "Neon",
        "repo": "https://github.com/neondatabase/neon",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEON_AVAILABLE,
        "load_error": _NEON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neon_available",
            "neon_memory_add",
            "neon_memory_search",
        ],
    }


__all__ = [
    "is_neon_available",
    "neon_memory_add",
    "neon_memory_search",
    "neon_get_info",
]

if _NEON_AVAILABLE:
    _logger.info("Neon adapter configured")
else:
    _logger.debug("Neon adapter not configured")

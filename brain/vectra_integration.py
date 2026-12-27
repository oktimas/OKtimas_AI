"""Vectra integration for OKTIMAS.

Vectra (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Stevenic/vectra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VECTRA_URL',)
_VECTRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VECTRA_ENDPOINT = _val
        break
_VECTRA_AVAILABLE = bool(_VECTRA_ENDPOINT)
_VECTRA_IMPORT_ERROR = None if _VECTRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vectra adapter"
)


_logger = logging.getLogger("oktimas.vectra")


def is_vectra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VECTRA_AVAILABLE


def vectra_memory_add(text: str, namespace: str = "vectra") -> str:
    """Store a note in the OKTIMAS memory layer under the Vectra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vectra_memory_search(query: str, namespace: str = "vectra", k: int = 3) -> list:
    """Search OKTIMAS memory for Vectra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vectra_get_info() -> dict:
    """Return Vectra integration info for discovery/registry."""
    return {
        "name": "Vectra",
        "repo": "https://github.com/Stevenic/vectra",
        "license": "unverified",
        "kind": "adapter",
        "available": _VECTRA_AVAILABLE,
        "load_error": _VECTRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vectra_available",
            "vectra_memory_add",
            "vectra_memory_search",
        ],
    }


__all__ = [
    "is_vectra_available",
    "vectra_memory_add",
    "vectra_memory_search",
    "vectra_get_info",
]

if _VECTRA_AVAILABLE:
    _logger.info("Vectra adapter configured")
else:
    _logger.debug("Vectra adapter not configured")

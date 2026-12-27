"""Pelias integration for OKTIMAS.

Pelias (unverified) [776] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pelias/pelias

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PELIAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PELIAS_ENDPOINT = _val
        break
_PELIAS_AVAILABLE = bool(_PELIAS_ENDPOINT)
_PELIAS_IMPORT_ERROR = None if _PELIAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pelias adapter"
)


_logger = logging.getLogger("oktimas.pelias")


def is_pelias_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PELIAS_AVAILABLE


def pelias_memory_add(text: str, namespace: str = "pelias") -> str:
    """Store a note in the OKTIMAS memory layer under the Pelias namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pelias_memory_search(query: str, namespace: str = "pelias", k: int = 3) -> list:
    """Search OKTIMAS memory for Pelias notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pelias_get_info() -> dict:
    """Return Pelias integration info for discovery/registry."""
    return {
        "name": "Pelias",
        "repo": "https://github.com/pelias/pelias",
        "license": "unverified",
        "kind": "adapter",
        "available": _PELIAS_AVAILABLE,
        "load_error": _PELIAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pelias_available",
            "pelias_memory_add",
            "pelias_memory_search",
        ],
    }


__all__ = [
    "is_pelias_available",
    "pelias_memory_add",
    "pelias_memory_search",
    "pelias_get_info",
]

if _PELIAS_AVAILABLE:
    _logger.info("Pelias adapter configured")
else:
    _logger.debug("Pelias adapter not configured")

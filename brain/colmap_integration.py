"""COLMAP integration for OKTIMAS.

COLMAP (unverified) [861] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/colmap/colmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COLMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COLMAP_ENDPOINT = _val
        break
_COLMAP_AVAILABLE = bool(_COLMAP_ENDPOINT)
_COLMAP_IMPORT_ERROR = None if _COLMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the COLMAP adapter"
)


_logger = logging.getLogger("oktimas.colmap")


def is_colmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COLMAP_AVAILABLE


def colmap_memory_add(text: str, namespace: str = "colmap") -> str:
    """Store a note in the OKTIMAS memory layer under the COLMAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def colmap_memory_search(query: str, namespace: str = "colmap", k: int = 3) -> list:
    """Search OKTIMAS memory for COLMAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def colmap_get_info() -> dict:
    """Return COLMAP integration info for discovery/registry."""
    return {
        "name": "COLMAP",
        "repo": "https://github.com/colmap/colmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _COLMAP_AVAILABLE,
        "load_error": _COLMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_colmap_available",
            "colmap_memory_add",
            "colmap_memory_search",
        ],
    }


__all__ = [
    "is_colmap_available",
    "colmap_memory_add",
    "colmap_memory_search",
    "colmap_get_info",
]

if _COLMAP_AVAILABLE:
    _logger.info("COLMAP adapter configured")
else:
    _logger.debug("COLMAP adapter not configured")

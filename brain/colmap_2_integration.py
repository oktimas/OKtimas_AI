"""colmap/colmap integration for OKTIMAS.

colmap/colmap (unverified) [1270] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/colmap/colmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COLMAP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COLMAP_2_ENDPOINT = _val
        break
_COLMAP_2_AVAILABLE = bool(_COLMAP_2_ENDPOINT)
_COLMAP_2_IMPORT_ERROR = None if _COLMAP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the colmap/colmap adapter"
)


_logger = logging.getLogger("oktimas.colmap_2")


def is_colmap_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COLMAP_2_AVAILABLE


def colmap_2_memory_add(text: str, namespace: str = "colmap_2") -> str:
    """Store a note in the OKTIMAS memory layer under the colmap/colmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def colmap_2_memory_search(query: str, namespace: str = "colmap_2", k: int = 3) -> list:
    """Search OKTIMAS memory for colmap/colmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def colmap_2_get_info() -> dict:
    """Return colmap/colmap integration info for discovery/registry."""
    return {
        "name": "colmap/colmap",
        "repo": "https://github.com/colmap/colmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _COLMAP_2_AVAILABLE,
        "load_error": _COLMAP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_colmap_2_available",
            "colmap_2_memory_add",
            "colmap_2_memory_search",
        ],
    }


__all__ = [
    "is_colmap_2_available",
    "colmap_2_memory_add",
    "colmap_2_memory_search",
    "colmap_2_get_info",
]

if _COLMAP_2_AVAILABLE:
    _logger.info("colmap/colmap adapter configured")
else:
    _logger.debug("colmap/colmap adapter not configured")

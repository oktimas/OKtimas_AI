"""Cornerstone3D integration for OKTIMAS.

Cornerstone3D (unverified) [933] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cornerstonejs/cornerstone3D

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CORNERSTONE3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORNERSTONE3D_ENDPOINT = _val
        break
_CORNERSTONE3D_AVAILABLE = bool(_CORNERSTONE3D_ENDPOINT)
_CORNERSTONE3D_IMPORT_ERROR = None if _CORNERSTONE3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cornerstone3D adapter"
)


_logger = logging.getLogger("oktimas.cornerstone3d")


def is_cornerstone3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORNERSTONE3D_AVAILABLE


def cornerstone3d_memory_add(text: str, namespace: str = "cornerstone3d") -> str:
    """Store a note in the OKTIMAS memory layer under the Cornerstone3D namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cornerstone3d_memory_search(query: str, namespace: str = "cornerstone3d", k: int = 3) -> list:
    """Search OKTIMAS memory for Cornerstone3D notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cornerstone3d_get_info() -> dict:
    """Return Cornerstone3D integration info for discovery/registry."""
    return {
        "name": "Cornerstone3D",
        "repo": "https://github.com/cornerstonejs/cornerstone3D",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORNERSTONE3D_AVAILABLE,
        "load_error": _CORNERSTONE3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cornerstone3d_available",
            "cornerstone3d_memory_add",
            "cornerstone3d_memory_search",
        ],
    }


__all__ = [
    "is_cornerstone3d_available",
    "cornerstone3d_memory_add",
    "cornerstone3d_memory_search",
    "cornerstone3d_get_info",
]

if _CORNERSTONE3D_AVAILABLE:
    _logger.info("Cornerstone3D adapter configured")
else:
    _logger.debug("Cornerstone3D adapter not configured")

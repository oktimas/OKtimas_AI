"""3D Slicer integration for OKTIMAS.

3D Slicer (unverified) [934] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Slicer/Slicer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SLICER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SLICER_ENDPOINT = _val
        break
_SLICER_AVAILABLE = bool(_SLICER_ENDPOINT)
_SLICER_IMPORT_ERROR = None if _SLICER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 3D Slicer adapter"
)


_logger = logging.getLogger("oktimas.slicer")


def is_slicer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SLICER_AVAILABLE


def slicer_memory_add(text: str, namespace: str = "slicer") -> str:
    """Store a note in the OKTIMAS memory layer under the 3D Slicer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slicer_memory_search(query: str, namespace: str = "slicer", k: int = 3) -> list:
    """Search OKTIMAS memory for 3D Slicer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slicer_get_info() -> dict:
    """Return 3D Slicer integration info for discovery/registry."""
    return {
        "name": "3D Slicer",
        "repo": "https://github.com/Slicer/Slicer",
        "license": "unverified",
        "kind": "adapter",
        "available": _SLICER_AVAILABLE,
        "load_error": _SLICER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_slicer_available",
            "slicer_memory_add",
            "slicer_memory_search",
        ],
    }


__all__ = [
    "is_slicer_available",
    "slicer_memory_add",
    "slicer_memory_search",
    "slicer_get_info",
]

if _SLICER_AVAILABLE:
    _logger.info("3D Slicer adapter configured")
else:
    _logger.debug("3D Slicer adapter not configured")

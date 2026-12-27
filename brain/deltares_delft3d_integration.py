"""Deltares/Delft3D integration for OKTIMAS.

Deltares/Delft3D (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Deltares/Delft3D

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTARES_DELFT3D_URL',)
_DELTARES_DELFT3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTARES_DELFT3D_ENDPOINT = _val
        break
_DELTARES_DELFT3D_AVAILABLE = bool(_DELTARES_DELFT3D_ENDPOINT)
_DELTARES_DELFT3D_IMPORT_ERROR = None if _DELTARES_DELFT3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deltares/Delft3D adapter"
)


_logger = logging.getLogger("oktimas.deltares_delft3d")


def is_deltares_delft3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTARES_DELFT3D_AVAILABLE


def deltares_delft3d_memory_add(text: str, namespace: str = "deltares_delft3d") -> str:
    """Store a note in the OKTIMAS memory layer under the Deltares/Delft3D namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltares_delft3d_memory_search(query: str, namespace: str = "deltares_delft3d", k: int = 3) -> list:
    """Search OKTIMAS memory for Deltares/Delft3D notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltares_delft3d_get_info() -> dict:
    """Return Deltares/Delft3D integration info for discovery/registry."""
    return {
        "name": "Deltares/Delft3D",
        "repo": "https://github.com/Deltares/Delft3D",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTARES_DELFT3D_AVAILABLE,
        "load_error": _DELTARES_DELFT3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltares_delft3d_available",
            "deltares_delft3d_memory_add",
            "deltares_delft3d_memory_search",
        ],
    }


__all__ = [
    "is_deltares_delft3d_available",
    "deltares_delft3d_memory_add",
    "deltares_delft3d_memory_search",
    "deltares_delft3d_get_info",
]

if _DELTARES_DELFT3D_AVAILABLE:
    _logger.info("Deltares/Delft3D adapter configured")
else:
    _logger.debug("Deltares/Delft3D adapter not configured")

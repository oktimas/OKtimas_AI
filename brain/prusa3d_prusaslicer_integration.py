"""prusa3d/PrusaSlicer integration for OKTIMAS.

prusa3d/PrusaSlicer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/prusa3d/PrusaSlicer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRUSA3D_PRUSASLICER_URL',)
_PRUSA3D_PRUSASLICER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRUSA3D_PRUSASLICER_ENDPOINT = _val
        break
_PRUSA3D_PRUSASLICER_AVAILABLE = bool(_PRUSA3D_PRUSASLICER_ENDPOINT)
_PRUSA3D_PRUSASLICER_IMPORT_ERROR = None if _PRUSA3D_PRUSASLICER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prusa3d/PrusaSlicer adapter"
)


_logger = logging.getLogger("oktimas.prusa3d_prusaslicer")


def is_prusa3d_prusaslicer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRUSA3D_PRUSASLICER_AVAILABLE


def prusa3d_prusaslicer_memory_add(text: str, namespace: str = "prusa3d_prusaslicer") -> str:
    """Store a note in the OKTIMAS memory layer under the prusa3d/PrusaSlicer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prusa3d_prusaslicer_memory_search(query: str, namespace: str = "prusa3d_prusaslicer", k: int = 3) -> list:
    """Search OKTIMAS memory for prusa3d/PrusaSlicer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prusa3d_prusaslicer_get_info() -> dict:
    """Return prusa3d/PrusaSlicer integration info for discovery/registry."""
    return {
        "name": "prusa3d/PrusaSlicer",
        "repo": "https://github.com/prusa3d/PrusaSlicer",
        "license": "unverified",
        "kind": "adapter",
        "available": _PRUSA3D_PRUSASLICER_AVAILABLE,
        "load_error": _PRUSA3D_PRUSASLICER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prusa3d_prusaslicer_available",
            "prusa3d_prusaslicer_memory_add",
            "prusa3d_prusaslicer_memory_search",
        ],
    }


__all__ = [
    "is_prusa3d_prusaslicer_available",
    "prusa3d_prusaslicer_memory_add",
    "prusa3d_prusaslicer_memory_search",
    "prusa3d_prusaslicer_get_info",
]

if _PRUSA3D_PRUSASLICER_AVAILABLE:
    _logger.info("prusa3d/PrusaSlicer adapter configured")
else:
    _logger.debug("prusa3d/PrusaSlicer adapter not configured")

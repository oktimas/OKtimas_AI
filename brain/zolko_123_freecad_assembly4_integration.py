"""Zolko-123/FreeCAD_Assembly4 integration for OKTIMAS.

Zolko-123/FreeCAD_Assembly4 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zolko-123/freecad_assembly4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOLKO_123_FREECAD_ASSEMBLY4_URL',)
_ZOLKO_123_FREECAD_ASSEMBLY4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOLKO_123_FREECAD_ASSEMBLY4_ENDPOINT = _val
        break
_ZOLKO_123_FREECAD_ASSEMBLY4_AVAILABLE = bool(_ZOLKO_123_FREECAD_ASSEMBLY4_ENDPOINT)
_ZOLKO_123_FREECAD_ASSEMBLY4_IMPORT_ERROR = None if _ZOLKO_123_FREECAD_ASSEMBLY4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zolko-123/FreeCAD_Assembly4 adapter"
)


_logger = logging.getLogger("oktimas.zolko_123_freecad_assembly4")


def is_zolko_123_freecad_assembly4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOLKO_123_FREECAD_ASSEMBLY4_AVAILABLE


def zolko_123_freecad_assembly4_memory_add(text: str, namespace: str = "zolko_123_freecad_assembly4") -> str:
    """Store a note in the OKTIMAS memory layer under the Zolko-123/FreeCAD_Assembly4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zolko_123_freecad_assembly4_memory_search(query: str, namespace: str = "zolko_123_freecad_assembly4", k: int = 3) -> list:
    """Search OKTIMAS memory for Zolko-123/FreeCAD_Assembly4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zolko_123_freecad_assembly4_get_info() -> dict:
    """Return Zolko-123/FreeCAD_Assembly4 integration info for discovery/registry."""
    return {
        "name": "Zolko-123/FreeCAD_Assembly4",
        "repo": "https://github.com/zolko-123/freecad_assembly4",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOLKO_123_FREECAD_ASSEMBLY4_AVAILABLE,
        "load_error": _ZOLKO_123_FREECAD_ASSEMBLY4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zolko_123_freecad_assembly4_available",
            "zolko_123_freecad_assembly4_memory_add",
            "zolko_123_freecad_assembly4_memory_search",
        ],
    }


__all__ = [
    "is_zolko_123_freecad_assembly4_available",
    "zolko_123_freecad_assembly4_memory_add",
    "zolko_123_freecad_assembly4_memory_search",
    "zolko_123_freecad_assembly4_get_info",
]

if _ZOLKO_123_FREECAD_ASSEMBLY4_AVAILABLE:
    _logger.info("Zolko-123/FreeCAD_Assembly4 adapter configured")
else:
    _logger.debug("Zolko-123/FreeCAD_Assembly4 adapter not configured")

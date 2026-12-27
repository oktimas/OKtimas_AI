"""shaise/FreeCAD_FastenersWB integration for OKTIMAS.

shaise/FreeCAD_FastenersWB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shaise/freecad_fastenerswb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHAISE_FREECAD_FASTENERSWB_URL',)
_SHAISE_FREECAD_FASTENERSWB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHAISE_FREECAD_FASTENERSWB_ENDPOINT = _val
        break
_SHAISE_FREECAD_FASTENERSWB_AVAILABLE = bool(_SHAISE_FREECAD_FASTENERSWB_ENDPOINT)
_SHAISE_FREECAD_FASTENERSWB_IMPORT_ERROR = None if _SHAISE_FREECAD_FASTENERSWB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shaise/FreeCAD_FastenersWB adapter"
)


_logger = logging.getLogger("oktimas.shaise_freecad_fastenerswb")


def is_shaise_freecad_fastenerswb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHAISE_FREECAD_FASTENERSWB_AVAILABLE


def shaise_freecad_fastenerswb_memory_add(text: str, namespace: str = "shaise_freecad_fastenerswb") -> str:
    """Store a note in the OKTIMAS memory layer under the shaise/FreeCAD_FastenersWB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shaise_freecad_fastenerswb_memory_search(query: str, namespace: str = "shaise_freecad_fastenerswb", k: int = 3) -> list:
    """Search OKTIMAS memory for shaise/FreeCAD_FastenersWB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shaise_freecad_fastenerswb_get_info() -> dict:
    """Return shaise/FreeCAD_FastenersWB integration info for discovery/registry."""
    return {
        "name": "shaise/FreeCAD_FastenersWB",
        "repo": "https://github.com/shaise/freecad_fastenerswb",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHAISE_FREECAD_FASTENERSWB_AVAILABLE,
        "load_error": _SHAISE_FREECAD_FASTENERSWB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shaise_freecad_fastenerswb_available",
            "shaise_freecad_fastenerswb_memory_add",
            "shaise_freecad_fastenerswb_memory_search",
        ],
    }


__all__ = [
    "is_shaise_freecad_fastenerswb_available",
    "shaise_freecad_fastenerswb_memory_add",
    "shaise_freecad_fastenerswb_memory_search",
    "shaise_freecad_fastenerswb_get_info",
]

if _SHAISE_FREECAD_FASTENERSWB_AVAILABLE:
    _logger.info("shaise/FreeCAD_FastenersWB adapter configured")
else:
    _logger.debug("shaise/FreeCAD_FastenersWB adapter not configured")

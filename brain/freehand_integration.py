"""FreeHand integration for OKTIMAS.

FreeHand (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/FreeHand

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEHAND_URL',)
_FREEHAND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEHAND_ENDPOINT = _val
        break
_FREEHAND_AVAILABLE = bool(_FREEHAND_ENDPOINT)
_FREEHAND_IMPORT_ERROR = None if _FREEHAND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeHand adapter"
)


_logger = logging.getLogger("oktimas.freehand")


def is_freehand_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEHAND_AVAILABLE


def freehand_memory_add(text: str, namespace: str = "freehand") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeHand namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freehand_memory_search(query: str, namespace: str = "freehand", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeHand notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freehand_get_info() -> dict:
    """Return FreeHand integration info for discovery/registry."""
    return {
        "name": "FreeHand",
        "repo": "https://github.com/microsoft/FreeHand",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEHAND_AVAILABLE,
        "load_error": _FREEHAND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freehand_available",
            "freehand_memory_add",
            "freehand_memory_search",
        ],
    }


__all__ = [
    "is_freehand_available",
    "freehand_memory_add",
    "freehand_memory_search",
    "freehand_get_info",
]

if _FREEHAND_AVAILABLE:
    _logger.info("FreeHand adapter configured")
else:
    _logger.debug("FreeHand adapter not configured")

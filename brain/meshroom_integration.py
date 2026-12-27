"""Meshroom integration for OKTIMAS.

Meshroom (unverified) [866] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alicevision/Meshroom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MESHROOM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MESHROOM_ENDPOINT = _val
        break
_MESHROOM_AVAILABLE = bool(_MESHROOM_ENDPOINT)
_MESHROOM_IMPORT_ERROR = None if _MESHROOM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Meshroom adapter"
)


_logger = logging.getLogger("oktimas.meshroom")


def is_meshroom_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MESHROOM_AVAILABLE


def meshroom_memory_add(text: str, namespace: str = "meshroom") -> str:
    """Store a note in the OKTIMAS memory layer under the Meshroom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meshroom_memory_search(query: str, namespace: str = "meshroom", k: int = 3) -> list:
    """Search OKTIMAS memory for Meshroom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meshroom_get_info() -> dict:
    """Return Meshroom integration info for discovery/registry."""
    return {
        "name": "Meshroom",
        "repo": "https://github.com/alicevision/Meshroom",
        "license": "unverified",
        "kind": "adapter",
        "available": _MESHROOM_AVAILABLE,
        "load_error": _MESHROOM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meshroom_available",
            "meshroom_memory_add",
            "meshroom_memory_search",
        ],
    }


__all__ = [
    "is_meshroom_available",
    "meshroom_memory_add",
    "meshroom_memory_search",
    "meshroom_get_info",
]

if _MESHROOM_AVAILABLE:
    _logger.info("Meshroom adapter configured")
else:
    _logger.debug("Meshroom adapter not configured")

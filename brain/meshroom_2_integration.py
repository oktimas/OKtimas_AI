"""alicevision/Meshroom integration for OKTIMAS.

alicevision/Meshroom (unverified) [1273] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alicevision/Meshroom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MESHROOM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MESHROOM_2_ENDPOINT = _val
        break
_MESHROOM_2_AVAILABLE = bool(_MESHROOM_2_ENDPOINT)
_MESHROOM_2_IMPORT_ERROR = None if _MESHROOM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the alicevision/Meshroom adapter"
)


_logger = logging.getLogger("oktimas.meshroom_2")


def is_meshroom_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MESHROOM_2_AVAILABLE


def meshroom_2_memory_add(text: str, namespace: str = "meshroom_2") -> str:
    """Store a note in the OKTIMAS memory layer under the alicevision/Meshroom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meshroom_2_memory_search(query: str, namespace: str = "meshroom_2", k: int = 3) -> list:
    """Search OKTIMAS memory for alicevision/Meshroom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meshroom_2_get_info() -> dict:
    """Return alicevision/Meshroom integration info for discovery/registry."""
    return {
        "name": "alicevision/Meshroom",
        "repo": "https://github.com/alicevision/Meshroom",
        "license": "unverified",
        "kind": "adapter",
        "available": _MESHROOM_2_AVAILABLE,
        "load_error": _MESHROOM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meshroom_2_available",
            "meshroom_2_memory_add",
            "meshroom_2_memory_search",
        ],
    }


__all__ = [
    "is_meshroom_2_available",
    "meshroom_2_memory_add",
    "meshroom_2_memory_search",
    "meshroom_2_get_info",
]

if _MESHROOM_2_AVAILABLE:
    _logger.info("alicevision/Meshroom adapter configured")
else:
    _logger.debug("alicevision/Meshroom adapter not configured")

"""Plane integration for OKTIMAS.

Project tracking API.
https://github.com/makeplane/plane

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLANE_BASE_URL',)
_PLANE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANE_ENDPOINT = _val
        break
_PLANE_AVAILABLE = bool(_PLANE_ENDPOINT)
_PLANE_IMPORT_ERROR = None if _PLANE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Plane adapter"
)


_logger = logging.getLogger("oktimas.plane")


def is_plane_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANE_AVAILABLE


def plane_memory_add(text: str, namespace: str = "plane") -> str:
    """Store a note in the OKTIMAS memory layer under the Plane namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plane_memory_search(query: str, namespace: str = "plane", k: int = 3) -> list:
    """Search OKTIMAS memory for Plane notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plane_get_info() -> dict:
    """Return Plane integration info for discovery/registry."""
    return {
        "name": "Plane",
        "repo": "https://github.com/makeplane/plane",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _PLANE_AVAILABLE,
        "load_error": _PLANE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plane_available",
            "plane_memory_add",
            "plane_memory_search",
        ],
    }


__all__ = [
    "is_plane_available",
    "plane_memory_add",
    "plane_memory_search",
    "plane_get_info",
]

if _PLANE_AVAILABLE:
    _logger.info("Plane adapter configured")
else:
    _logger.debug("Plane adapter not configured")

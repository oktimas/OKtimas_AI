"""Leaflet integration for OKTIMAS.

Leaflet (unverified) [785] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Leaflet/Leaflet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LEAFLET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEAFLET_ENDPOINT = _val
        break
_LEAFLET_AVAILABLE = bool(_LEAFLET_ENDPOINT)
_LEAFLET_IMPORT_ERROR = None if _LEAFLET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Leaflet adapter"
)


_logger = logging.getLogger("oktimas.leaflet")


def is_leaflet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEAFLET_AVAILABLE


def leaflet_memory_add(text: str, namespace: str = "leaflet") -> str:
    """Store a note in the OKTIMAS memory layer under the Leaflet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leaflet_memory_search(query: str, namespace: str = "leaflet", k: int = 3) -> list:
    """Search OKTIMAS memory for Leaflet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leaflet_get_info() -> dict:
    """Return Leaflet integration info for discovery/registry."""
    return {
        "name": "Leaflet",
        "repo": "https://github.com/Leaflet/Leaflet",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEAFLET_AVAILABLE,
        "load_error": _LEAFLET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leaflet_available",
            "leaflet_memory_add",
            "leaflet_memory_search",
        ],
    }


__all__ = [
    "is_leaflet_available",
    "leaflet_memory_add",
    "leaflet_memory_search",
    "leaflet_get_info",
]

if _LEAFLET_AVAILABLE:
    _logger.info("Leaflet adapter configured")
else:
    _logger.debug("Leaflet adapter not configured")

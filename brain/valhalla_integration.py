"""Valhalla integration for OKTIMAS.

Multimodal routing engine API.
https://github.com/valhalla/valhalla

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VALHALLA_BASE_URL',)
_VALHALLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VALHALLA_ENDPOINT = _val
        break
_VALHALLA_AVAILABLE = bool(_VALHALLA_ENDPOINT)
_VALHALLA_IMPORT_ERROR = None if _VALHALLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Valhalla adapter"
)


_logger = logging.getLogger("oktimas.valhalla")


def is_valhalla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VALHALLA_AVAILABLE


def valhalla_memory_add(text: str, namespace: str = "valhalla") -> str:
    """Store a note in the OKTIMAS memory layer under the Valhalla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def valhalla_memory_search(query: str, namespace: str = "valhalla", k: int = 3) -> list:
    """Search OKTIMAS memory for Valhalla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def valhalla_get_info() -> dict:
    """Return Valhalla integration info for discovery/registry."""
    return {
        "name": "Valhalla",
        "repo": "https://github.com/valhalla/valhalla",
        "license": "MIT",
        "kind": "adapter",
        "available": _VALHALLA_AVAILABLE,
        "load_error": _VALHALLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_valhalla_available",
            "valhalla_memory_add",
            "valhalla_memory_search",
        ],
    }


__all__ = [
    "is_valhalla_available",
    "valhalla_memory_add",
    "valhalla_memory_search",
    "valhalla_get_info",
]

if _VALHALLA_AVAILABLE:
    _logger.info("Valhalla adapter configured")
else:
    _logger.debug("Valhalla adapter not configured")

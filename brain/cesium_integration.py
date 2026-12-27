"""CesiumJS integration for OKTIMAS.

CesiumJS (unverified) [870] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CesiumGS/cesium

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CESIUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CESIUM_ENDPOINT = _val
        break
_CESIUM_AVAILABLE = bool(_CESIUM_ENDPOINT)
_CESIUM_IMPORT_ERROR = None if _CESIUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CesiumJS adapter"
)


_logger = logging.getLogger("oktimas.cesium")


def is_cesium_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CESIUM_AVAILABLE


def cesium_memory_add(text: str, namespace: str = "cesium") -> str:
    """Store a note in the OKTIMAS memory layer under the CesiumJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cesium_memory_search(query: str, namespace: str = "cesium", k: int = 3) -> list:
    """Search OKTIMAS memory for CesiumJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cesium_get_info() -> dict:
    """Return CesiumJS integration info for discovery/registry."""
    return {
        "name": "CesiumJS",
        "repo": "https://github.com/CesiumGS/cesium",
        "license": "unverified",
        "kind": "adapter",
        "available": _CESIUM_AVAILABLE,
        "load_error": _CESIUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cesium_available",
            "cesium_memory_add",
            "cesium_memory_search",
        ],
    }


__all__ = [
    "is_cesium_available",
    "cesium_memory_add",
    "cesium_memory_search",
    "cesium_get_info",
]

if _CESIUM_AVAILABLE:
    _logger.info("CesiumJS adapter configured")
else:
    _logger.debug("CesiumJS adapter not configured")

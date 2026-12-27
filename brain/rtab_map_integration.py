"""RTAB-Map integration for OKTIMAS.

RTAB-Map (unverified) [164] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/introlab/rtabmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RTAB_MAP_URL',)
_RTAB_MAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RTAB_MAP_ENDPOINT = _val
        break
_RTAB_MAP_AVAILABLE = bool(_RTAB_MAP_ENDPOINT)
_RTAB_MAP_IMPORT_ERROR = None if _RTAB_MAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RTAB-Map adapter"
)


_logger = logging.getLogger("oktimas.rtab_map")


def is_rtab_map_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RTAB_MAP_AVAILABLE


def rtab_map_memory_add(text: str, namespace: str = "rtab_map") -> str:
    """Store a note in the OKTIMAS memory layer under the RTAB-Map namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtab_map_memory_search(query: str, namespace: str = "rtab_map", k: int = 3) -> list:
    """Search OKTIMAS memory for RTAB-Map notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtab_map_get_info() -> dict:
    """Return RTAB-Map integration info for discovery/registry."""
    return {
        "name": "RTAB-Map",
        "repo": "https://github.com/introlab/rtabmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _RTAB_MAP_AVAILABLE,
        "load_error": _RTAB_MAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rtab_map_available",
            "rtab_map_memory_add",
            "rtab_map_memory_search",
        ],
    }


__all__ = [
    "is_rtab_map_available",
    "rtab_map_memory_add",
    "rtab_map_memory_search",
    "rtab_map_get_info",
]

if _RTAB_MAP_AVAILABLE:
    _logger.info("RTAB-Map adapter configured")
else:
    _logger.debug("RTAB-Map adapter not configured")

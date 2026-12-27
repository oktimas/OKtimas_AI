"""GRIDAPPSD/gridappsd-platform integration for OKTIMAS.

GRIDAPPSD/gridappsd-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gridappsd/gridappsd-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRIDAPPSD_GRIDAPPSD_PLATFORM_URL',)
_GRIDAPPSD_GRIDAPPSD_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRIDAPPSD_GRIDAPPSD_PLATFORM_ENDPOINT = _val
        break
_GRIDAPPSD_GRIDAPPSD_PLATFORM_AVAILABLE = bool(_GRIDAPPSD_GRIDAPPSD_PLATFORM_ENDPOINT)
_GRIDAPPSD_GRIDAPPSD_PLATFORM_IMPORT_ERROR = None if _GRIDAPPSD_GRIDAPPSD_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GRIDAPPSD/gridappsd-platform adapter"
)


_logger = logging.getLogger("oktimas.gridappsd_gridappsd_platform")


def is_gridappsd_gridappsd_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRIDAPPSD_GRIDAPPSD_PLATFORM_AVAILABLE


def gridappsd_gridappsd_platform_memory_add(text: str, namespace: str = "gridappsd_gridappsd_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the GRIDAPPSD/gridappsd-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gridappsd_gridappsd_platform_memory_search(query: str, namespace: str = "gridappsd_gridappsd_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for GRIDAPPSD/gridappsd-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gridappsd_gridappsd_platform_get_info() -> dict:
    """Return GRIDAPPSD/gridappsd-platform integration info for discovery/registry."""
    return {
        "name": "GRIDAPPSD/gridappsd-platform",
        "repo": "https://github.com/gridappsd/gridappsd-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRIDAPPSD_GRIDAPPSD_PLATFORM_AVAILABLE,
        "load_error": _GRIDAPPSD_GRIDAPPSD_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gridappsd_gridappsd_platform_available",
            "gridappsd_gridappsd_platform_memory_add",
            "gridappsd_gridappsd_platform_memory_search",
        ],
    }


__all__ = [
    "is_gridappsd_gridappsd_platform_available",
    "gridappsd_gridappsd_platform_memory_add",
    "gridappsd_gridappsd_platform_memory_search",
    "gridappsd_gridappsd_platform_get_info",
]

if _GRIDAPPSD_GRIDAPPSD_PLATFORM_AVAILABLE:
    _logger.info("GRIDAPPSD/gridappsd-platform adapter configured")
else:
    _logger.debug("GRIDAPPSD/gridappsd-platform adapter not configured")

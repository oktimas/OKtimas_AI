"""Shapely integration for OKTIMAS.

Shapely (unverified) [783] — optional Python package bridge with OKTIMAS memory.
https://github.com/shapely/shapely

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SHAPELY_AVAILABLE = False
_SHAPELY_IMPORT_ERROR = None
try:
    import shapely  # type: ignore
    _SHAPELY_AVAILABLE = True
    _SHAPELY_IMPORT_ERROR = None
except BaseException as exc:
    _SHAPELY_AVAILABLE = False
    _SHAPELY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.shapely")
_ENV_REQUIRED = ()


def is_shapely_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SHAPELY_AVAILABLE


def shapely_memory_add(text: str, namespace: str = "shapely") -> str:
    """Store a note in the OKTIMAS memory layer under the Shapely namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shapely_memory_search(query: str, namespace: str = "shapely", k: int = 3) -> list:
    """Search OKTIMAS memory for Shapely notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shapely_get_info() -> dict:
    """Return Shapely integration info for discovery/registry."""
    info = {
        "name": "Shapely",
        "repo": "https://github.com/shapely/shapely",
        "license": "unverified",
        "package": "shapely",
        "available": _SHAPELY_AVAILABLE,
        "load_error": _SHAPELY_IMPORT_ERROR,
        "capabilities": [
            "is_shapely_available",
            "shapely_memory_add",
            "shapely_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_shapely_available",
    "shapely_memory_add",
    "shapely_memory_search",
    "shapely_get_info",
]

if _SHAPELY_AVAILABLE:
    _logger.info("Shapely integration loaded")
else:
    _logger.debug("Shapely not available - no-op bridge")

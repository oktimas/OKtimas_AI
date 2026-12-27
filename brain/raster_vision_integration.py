"""Raster Vision integration for OKTIMAS.

Raster Vision (Apache License 2.0) [856] — optional Python package bridge with OKTIMAS memory.
https://github.com/azavea/raster-vision

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RASTER_VISION_AVAILABLE = False
_RASTER_VISION_IMPORT_ERROR = None
try:
    import rastervision  # type: ignore
    _RASTER_VISION_AVAILABLE = True
    _RASTER_VISION_IMPORT_ERROR = None
except BaseException as exc:
    _RASTER_VISION_AVAILABLE = False
    _RASTER_VISION_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.raster_vision")
_ENV_REQUIRED = ()


def is_raster_vision_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RASTER_VISION_AVAILABLE


def raster_vision_memory_add(text: str, namespace: str = "raster_vision") -> str:
    """Store a note in the OKTIMAS memory layer under the Raster Vision namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def raster_vision_memory_search(query: str, namespace: str = "raster_vision", k: int = 3) -> list:
    """Search OKTIMAS memory for Raster Vision notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def raster_vision_get_info() -> dict:
    """Return Raster Vision integration info for discovery/registry."""
    info = {
        "name": "Raster Vision",
        "repo": "https://github.com/azavea/raster-vision",
        "license": "Apache License 2.0",
        "package": "rastervision",
        "available": _RASTER_VISION_AVAILABLE,
        "load_error": _RASTER_VISION_IMPORT_ERROR,
        "capabilities": [
            "is_raster_vision_available",
            "raster_vision_memory_add",
            "raster_vision_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_raster_vision_available",
    "raster_vision_memory_add",
    "raster_vision_memory_search",
    "raster_vision_get_info",
]

if _RASTER_VISION_AVAILABLE:
    _logger.info("Raster Vision integration loaded")
else:
    _logger.debug("Raster Vision not available - no-op bridge")

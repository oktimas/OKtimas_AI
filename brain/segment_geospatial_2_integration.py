"""opengeos/segment-geospatial integration for OKTIMAS.

opengeos/segment-geospatial (MIT license) [1283] — optional Python package bridge with OKTIMAS memory.
https://github.com/opengeos/segment-geospatial

License: MIT license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEGMENT_GEOSPATIAL_2_AVAILABLE = False
_SEGMENT_GEOSPATIAL_2_IMPORT_ERROR = None
try:
    import samgeo  # type: ignore
    _SEGMENT_GEOSPATIAL_2_AVAILABLE = True
    _SEGMENT_GEOSPATIAL_2_IMPORT_ERROR = None
except BaseException as exc:
    _SEGMENT_GEOSPATIAL_2_AVAILABLE = False
    _SEGMENT_GEOSPATIAL_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.segment_geospatial_2")
_ENV_REQUIRED = ()


def is_segment_geospatial_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEGMENT_GEOSPATIAL_2_AVAILABLE


def segment_geospatial_2_memory_add(text: str, namespace: str = "segment_geospatial_2") -> str:
    """Store a note in the OKTIMAS memory layer under the opengeos/segment-geospatial namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def segment_geospatial_2_memory_search(query: str, namespace: str = "segment_geospatial_2", k: int = 3) -> list:
    """Search OKTIMAS memory for opengeos/segment-geospatial notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def segment_geospatial_2_get_info() -> dict:
    """Return opengeos/segment-geospatial integration info for discovery/registry."""
    info = {
        "name": "opengeos/segment-geospatial",
        "repo": "https://github.com/opengeos/segment-geospatial",
        "license": "MIT license",
        "package": "segment-geospatial",
        "available": _SEGMENT_GEOSPATIAL_2_AVAILABLE,
        "load_error": _SEGMENT_GEOSPATIAL_2_IMPORT_ERROR,
        "capabilities": [
            "is_segment_geospatial_2_available",
            "segment_geospatial_2_memory_add",
            "segment_geospatial_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_segment_geospatial_2_available",
    "segment_geospatial_2_memory_add",
    "segment_geospatial_2_memory_search",
    "segment_geospatial_2_get_info",
]

if _SEGMENT_GEOSPATIAL_2_AVAILABLE:
    _logger.info("opengeos/segment-geospatial integration loaded")
else:
    _logger.debug("opengeos/segment-geospatial not available - no-op bridge")

"""GDAL integration for OKTIMAS.

GDAL (unverified) [780] — optional Python package bridge with OKTIMAS memory.
https://github.com/OSGeo/gdal

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GDAL_AVAILABLE = False
_GDAL_IMPORT_ERROR = None
try:
    import osgeo  # type: ignore
    _GDAL_AVAILABLE = True
    _GDAL_IMPORT_ERROR = None
except BaseException as exc:
    _GDAL_AVAILABLE = False
    _GDAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gdal")
_ENV_REQUIRED = ()


def is_gdal_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GDAL_AVAILABLE


def gdal_memory_add(text: str, namespace: str = "gdal") -> str:
    """Store a note in the OKTIMAS memory layer under the GDAL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gdal_memory_search(query: str, namespace: str = "gdal", k: int = 3) -> list:
    """Search OKTIMAS memory for GDAL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gdal_get_info() -> dict:
    """Return GDAL integration info for discovery/registry."""
    info = {
        "name": "GDAL",
        "repo": "https://github.com/OSGeo/gdal",
        "license": "unverified",
        "package": "GDAL",
        "available": _GDAL_AVAILABLE,
        "load_error": _GDAL_IMPORT_ERROR,
        "capabilities": [
            "is_gdal_available",
            "gdal_memory_add",
            "gdal_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gdal_available",
    "gdal_memory_add",
    "gdal_memory_search",
    "gdal_get_info",
]

if _GDAL_AVAILABLE:
    _logger.info("GDAL integration loaded")
else:
    _logger.debug("GDAL not available - no-op bridge")

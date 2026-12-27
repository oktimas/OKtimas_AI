"""OSGeo/gdal integration for OKTIMAS.

OSGeo/gdal (unverified) [1284] — optional Python package bridge with OKTIMAS memory.
https://github.com/OSGeo/gdal

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GDAL_2_AVAILABLE = False
_GDAL_2_IMPORT_ERROR = None
try:
    import osgeo  # type: ignore
    _GDAL_2_AVAILABLE = True
    _GDAL_2_IMPORT_ERROR = None
except BaseException as exc:
    _GDAL_2_AVAILABLE = False
    _GDAL_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gdal_2")
_ENV_REQUIRED = ()


def is_gdal_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GDAL_2_AVAILABLE


def gdal_2_memory_add(text: str, namespace: str = "gdal_2") -> str:
    """Store a note in the OKTIMAS memory layer under the OSGeo/gdal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gdal_2_memory_search(query: str, namespace: str = "gdal_2", k: int = 3) -> list:
    """Search OKTIMAS memory for OSGeo/gdal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gdal_2_get_info() -> dict:
    """Return OSGeo/gdal integration info for discovery/registry."""
    info = {
        "name": "OSGeo/gdal",
        "repo": "https://github.com/OSGeo/gdal",
        "license": "unverified",
        "package": "GDAL",
        "available": _GDAL_2_AVAILABLE,
        "load_error": _GDAL_2_IMPORT_ERROR,
        "capabilities": [
            "is_gdal_2_available",
            "gdal_2_memory_add",
            "gdal_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gdal_2_available",
    "gdal_2_memory_add",
    "gdal_2_memory_search",
    "gdal_2_get_info",
]

if _GDAL_2_AVAILABLE:
    _logger.info("OSGeo/gdal integration loaded")
else:
    _logger.debug("OSGeo/gdal not available - no-op bridge")

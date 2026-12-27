"""rasterio integration for OKTIMAS.

rasterio (unverified) [853] — optional Python package bridge with OKTIMAS memory.
https://github.com/rasterio/rasterio

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RASTERIO_AVAILABLE = False
_RASTERIO_IMPORT_ERROR = None
try:
    import rasterio  # type: ignore
    _RASTERIO_AVAILABLE = True
    _RASTERIO_IMPORT_ERROR = None
except BaseException as exc:
    _RASTERIO_AVAILABLE = False
    _RASTERIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rasterio")
_ENV_REQUIRED = ()


def is_rasterio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RASTERIO_AVAILABLE


def rasterio_memory_add(text: str, namespace: str = "rasterio") -> str:
    """Store a note in the OKTIMAS memory layer under the rasterio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rasterio_memory_search(query: str, namespace: str = "rasterio", k: int = 3) -> list:
    """Search OKTIMAS memory for rasterio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rasterio_get_info() -> dict:
    """Return rasterio integration info for discovery/registry."""
    info = {
        "name": "rasterio",
        "repo": "https://github.com/rasterio/rasterio",
        "license": "unverified",
        "package": "rasterio",
        "available": _RASTERIO_AVAILABLE,
        "load_error": _RASTERIO_IMPORT_ERROR,
        "capabilities": [
            "is_rasterio_available",
            "rasterio_memory_add",
            "rasterio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rasterio_available",
    "rasterio_memory_add",
    "rasterio_memory_search",
    "rasterio_get_info",
]

if _RASTERIO_AVAILABLE:
    _logger.info("rasterio integration loaded")
else:
    _logger.debug("rasterio not available - no-op bridge")

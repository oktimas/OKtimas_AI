"""gee-community/geemap integration for OKTIMAS.

gee-community/geemap (MIT) [1279] — optional Python package bridge with OKTIMAS memory.
https://github.com/gee-community/geemap

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GEEMAP_AVAILABLE = False
_GEEMAP_IMPORT_ERROR = None
try:
    import geemap  # type: ignore
    _GEEMAP_AVAILABLE = True
    _GEEMAP_IMPORT_ERROR = None
except BaseException as exc:
    _GEEMAP_AVAILABLE = False
    _GEEMAP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.geemap")
_ENV_REQUIRED = ()


def is_geemap_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GEEMAP_AVAILABLE


def geemap_memory_add(text: str, namespace: str = "geemap") -> str:
    """Store a note in the OKTIMAS memory layer under the gee-community/geemap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def geemap_memory_search(query: str, namespace: str = "geemap", k: int = 3) -> list:
    """Search OKTIMAS memory for gee-community/geemap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def geemap_get_info() -> dict:
    """Return gee-community/geemap integration info for discovery/registry."""
    info = {
        "name": "gee-community/geemap",
        "repo": "https://github.com/gee-community/geemap",
        "license": "MIT",
        "package": "geemap",
        "available": _GEEMAP_AVAILABLE,
        "load_error": _GEEMAP_IMPORT_ERROR,
        "capabilities": [
            "is_geemap_available",
            "geemap_memory_add",
            "geemap_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_geemap_available",
    "geemap_memory_add",
    "geemap_memory_search",
    "geemap_get_info",
]

if _GEEMAP_AVAILABLE:
    _logger.info("gee-community/geemap integration loaded")
else:
    _logger.debug("gee-community/geemap not available - no-op bridge")

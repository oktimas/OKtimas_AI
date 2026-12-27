"""OSMnx integration for OKTIMAS.

OSMnx (unverified) [787] — optional Python package bridge with OKTIMAS memory.
https://github.com/gboeing/osmnx

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OSMNX_AVAILABLE = False
_OSMNX_IMPORT_ERROR = None
try:
    import osmnx  # type: ignore
    _OSMNX_AVAILABLE = True
    _OSMNX_IMPORT_ERROR = None
except BaseException as exc:
    _OSMNX_AVAILABLE = False
    _OSMNX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.osmnx")
_ENV_REQUIRED = ()


def is_osmnx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OSMNX_AVAILABLE


def osmnx_memory_add(text: str, namespace: str = "osmnx") -> str:
    """Store a note in the OKTIMAS memory layer under the OSMnx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def osmnx_memory_search(query: str, namespace: str = "osmnx", k: int = 3) -> list:
    """Search OKTIMAS memory for OSMnx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def osmnx_get_info() -> dict:
    """Return OSMnx integration info for discovery/registry."""
    info = {
        "name": "OSMnx",
        "repo": "https://github.com/gboeing/osmnx",
        "license": "unverified",
        "package": "osmnx",
        "available": _OSMNX_AVAILABLE,
        "load_error": _OSMNX_IMPORT_ERROR,
        "capabilities": [
            "is_osmnx_available",
            "osmnx_memory_add",
            "osmnx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_osmnx_available",
    "osmnx_memory_add",
    "osmnx_memory_search",
    "osmnx_get_info",
]

if _OSMNX_AVAILABLE:
    _logger.info("OSMnx integration loaded")
else:
    _logger.debug("OSMnx not available - no-op bridge")

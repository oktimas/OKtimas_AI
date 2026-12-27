"""xarray integration for OKTIMAS.

xarray (unverified) [845] — optional Python package bridge with OKTIMAS memory.
https://github.com/pydata/xarray

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XARRAY_AVAILABLE = False
_XARRAY_IMPORT_ERROR = None
try:
    import xarray  # type: ignore
    _XARRAY_AVAILABLE = True
    _XARRAY_IMPORT_ERROR = None
except BaseException as exc:
    _XARRAY_AVAILABLE = False
    _XARRAY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xarray")
_ENV_REQUIRED = ()


def is_xarray_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XARRAY_AVAILABLE


def xarray_memory_add(text: str, namespace: str = "xarray") -> str:
    """Store a note in the OKTIMAS memory layer under the xarray namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xarray_memory_search(query: str, namespace: str = "xarray", k: int = 3) -> list:
    """Search OKTIMAS memory for xarray notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xarray_get_info() -> dict:
    """Return xarray integration info for discovery/registry."""
    info = {
        "name": "xarray",
        "repo": "https://github.com/pydata/xarray",
        "license": "unverified",
        "package": "xarray",
        "available": _XARRAY_AVAILABLE,
        "load_error": _XARRAY_IMPORT_ERROR,
        "capabilities": [
            "is_xarray_available",
            "xarray_memory_add",
            "xarray_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xarray_available",
    "xarray_memory_add",
    "xarray_memory_search",
    "xarray_get_info",
]

if _XARRAY_AVAILABLE:
    _logger.info("xarray integration loaded")
else:
    _logger.debug("xarray not available - no-op bridge")

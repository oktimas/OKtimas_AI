"""Cartopy integration for OKTIMAS.

Cartopy (unverified) [848] — optional Python package bridge with OKTIMAS memory.
https://github.com/SciTools/cartopy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CARTOPY_AVAILABLE = False
_CARTOPY_IMPORT_ERROR = None
try:
    import cartopy  # type: ignore
    _CARTOPY_AVAILABLE = True
    _CARTOPY_IMPORT_ERROR = None
except BaseException as exc:
    _CARTOPY_AVAILABLE = False
    _CARTOPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cartopy")
_ENV_REQUIRED = ()


def is_cartopy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CARTOPY_AVAILABLE


def cartopy_memory_add(text: str, namespace: str = "cartopy") -> str:
    """Store a note in the OKTIMAS memory layer under the Cartopy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cartopy_memory_search(query: str, namespace: str = "cartopy", k: int = 3) -> list:
    """Search OKTIMAS memory for Cartopy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cartopy_get_info() -> dict:
    """Return Cartopy integration info for discovery/registry."""
    info = {
        "name": "Cartopy",
        "repo": "https://github.com/SciTools/cartopy",
        "license": "unverified",
        "package": "Cartopy",
        "available": _CARTOPY_AVAILABLE,
        "load_error": _CARTOPY_IMPORT_ERROR,
        "capabilities": [
            "is_cartopy_available",
            "cartopy_memory_add",
            "cartopy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cartopy_available",
    "cartopy_memory_add",
    "cartopy_memory_search",
    "cartopy_get_info",
]

if _CARTOPY_AVAILABLE:
    _logger.info("Cartopy integration loaded")
else:
    _logger.debug("Cartopy not available - no-op bridge")

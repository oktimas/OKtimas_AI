"""pymoo integration for OKTIMAS.

pymoo (unverified) [355] — optional Python package bridge with OKTIMAS memory.
https://github.com/the-dual-space/pymoo

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYMOO_AVAILABLE = False
_PYMOO_IMPORT_ERROR = None
try:
    import pymoo  # type: ignore
    _PYMOO_AVAILABLE = True
    _PYMOO_IMPORT_ERROR = None
except BaseException as exc:
    _PYMOO_AVAILABLE = False
    _PYMOO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pymoo")
_ENV_REQUIRED = ()


def is_pymoo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYMOO_AVAILABLE


def pymoo_memory_add(text: str, namespace: str = "pymoo") -> str:
    """Store a note in the OKTIMAS memory layer under the pymoo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymoo_memory_search(query: str, namespace: str = "pymoo", k: int = 3) -> list:
    """Search OKTIMAS memory for pymoo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymoo_get_info() -> dict:
    """Return pymoo integration info for discovery/registry."""
    info = {
        "name": "pymoo",
        "repo": "https://github.com/the-dual-space/pymoo",
        "license": "unverified",
        "package": "pymoo",
        "available": _PYMOO_AVAILABLE,
        "load_error": _PYMOO_IMPORT_ERROR,
        "capabilities": [
            "is_pymoo_available",
            "pymoo_memory_add",
            "pymoo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pymoo_available",
    "pymoo_memory_add",
    "pymoo_memory_search",
    "pymoo_get_info",
]

if _PYMOO_AVAILABLE:
    _logger.info("pymoo integration loaded")
else:
    _logger.debug("pymoo not available - no-op bridge")

"""pvlib integration for OKTIMAS.

pvlib (BSD-3-Clause) [309] — optional Python package bridge with OKTIMAS memory.
https://github.com/pvlib/pvlib-python

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PVLIB_AVAILABLE = False
_PVLIB_IMPORT_ERROR = None
try:
    import pvlib  # type: ignore
    _PVLIB_AVAILABLE = True
    _PVLIB_IMPORT_ERROR = None
except Exception as exc:
    _PVLIB_AVAILABLE = False
    _PVLIB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pvlib")
_ENV_REQUIRED = ()


def is_pvlib_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PVLIB_AVAILABLE


def pvlib_memory_add(text: str, namespace: str = "pvlib") -> str:
    """Store a note in the OKTIMAS memory layer under the pvlib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pvlib_memory_search(query: str, namespace: str = "pvlib", k: int = 3) -> list:
    """Search OKTIMAS memory for pvlib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pvlib_get_info() -> dict:
    """Return pvlib integration info for discovery/registry."""
    info = {
        "name": "pvlib",
        "repo": "https://github.com/pvlib/pvlib-python",
        "license": "BSD-3-Clause",
        "package": "pvlib",
        "available": _PVLIB_AVAILABLE,
        "load_error": _PVLIB_IMPORT_ERROR,
        "capabilities": [
            "is_pvlib_available",
            "pvlib_memory_add",
            "pvlib_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pvlib_available",
    "pvlib_memory_add",
    "pvlib_memory_search",
    "pvlib_get_info",
]

if _PVLIB_AVAILABLE:
    _logger.info("pvlib integration loaded")
else:
    _logger.debug("pvlib not available - no-op bridge")

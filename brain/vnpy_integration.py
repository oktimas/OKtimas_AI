"""vnpy integration for OKTIMAS.

vnpy (MIT) [507] — optional Python package bridge with OKTIMAS memory.
https://github.com/vnpy/vnpy

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VNPY_AVAILABLE = False
_VNPY_IMPORT_ERROR = None
try:
    import vnpy  # type: ignore
    _VNPY_AVAILABLE = True
    _VNPY_IMPORT_ERROR = None
except BaseException as exc:
    _VNPY_AVAILABLE = False
    _VNPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vnpy")
_ENV_REQUIRED = ('VNPY_URL',)


def is_vnpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VNPY_AVAILABLE


def vnpy_memory_add(text: str, namespace: str = "vnpy") -> str:
    """Store a note in the OKTIMAS memory layer under the vnpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vnpy_memory_search(query: str, namespace: str = "vnpy", k: int = 3) -> list:
    """Search OKTIMAS memory for vnpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vnpy_get_info() -> dict:
    """Return vnpy integration info for discovery/registry."""
    info = {
        "name": "vnpy",
        "repo": "https://github.com/vnpy/vnpy",
        "license": "MIT",
        "package": "vnpy",
        "available": _VNPY_AVAILABLE,
        "load_error": _VNPY_IMPORT_ERROR,
        "capabilities": [
            "is_vnpy_available",
            "vnpy_memory_add",
            "vnpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vnpy_available",
    "vnpy_memory_add",
    "vnpy_memory_search",
    "vnpy_get_info",
]

if _VNPY_AVAILABLE:
    _logger.info("vnpy integration loaded")
else:
    _logger.debug("vnpy not available - no-op bridge")

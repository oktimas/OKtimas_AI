"""StarRocks integration for OKTIMAS.

StarRocks (unverified) [446] — optional Python package bridge with OKTIMAS memory.
https://github.com/StarRocks/starrocks

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STARROCKS_AVAILABLE = False
_STARROCKS_IMPORT_ERROR = None
try:
    import starrocks  # type: ignore
    _STARROCKS_AVAILABLE = True
    _STARROCKS_IMPORT_ERROR = None
except BaseException as exc:
    _STARROCKS_AVAILABLE = False
    _STARROCKS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.starrocks")
_ENV_REQUIRED = ('STARROCKS_URL',)


def is_starrocks_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STARROCKS_AVAILABLE


def starrocks_memory_add(text: str, namespace: str = "starrocks") -> str:
    """Store a note in the OKTIMAS memory layer under the StarRocks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def starrocks_memory_search(query: str, namespace: str = "starrocks", k: int = 3) -> list:
    """Search OKTIMAS memory for StarRocks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def starrocks_get_info() -> dict:
    """Return StarRocks integration info for discovery/registry."""
    info = {
        "name": "StarRocks",
        "repo": "https://github.com/StarRocks/starrocks",
        "license": "unverified",
        "package": "starrocks",
        "available": _STARROCKS_AVAILABLE,
        "load_error": _STARROCKS_IMPORT_ERROR,
        "capabilities": [
            "is_starrocks_available",
            "starrocks_memory_add",
            "starrocks_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_starrocks_available",
    "starrocks_memory_add",
    "starrocks_memory_search",
    "starrocks_get_info",
]

if _STARROCKS_AVAILABLE:
    _logger.info("StarRocks integration loaded")
else:
    _logger.debug("StarRocks not available - no-op bridge")

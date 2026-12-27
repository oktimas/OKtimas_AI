"""Hamilton integration for OKTIMAS.

Hamilton (BSD-3-Clause) [B24] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/hamilton

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HAMILTON_AVAILABLE = False
_HAMILTON_IMPORT_ERROR = None
try:
    import hamilton  # type: ignore
    _HAMILTON_AVAILABLE = True
    _HAMILTON_IMPORT_ERROR = None
except Exception as exc:
    _HAMILTON_AVAILABLE = False
    _HAMILTON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.hamilton")
_ENV_REQUIRED = ()


def is_hamilton_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HAMILTON_AVAILABLE


def hamilton_memory_add(text: str, namespace: str = "hamilton") -> str:
    """Store a note in the OKTIMAS memory layer under the Hamilton namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hamilton_memory_search(query: str, namespace: str = "hamilton", k: int = 3) -> list:
    """Search OKTIMAS memory for Hamilton notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hamilton_get_info() -> dict:
    """Return Hamilton integration info for discovery/registry."""
    info = {
        "name": "Hamilton",
        "repo": "https://github.com/apache/hamilton",
        "license": "BSD-3-Clause",
        "package": "sf-hamilton",
        "available": _HAMILTON_AVAILABLE,
        "load_error": _HAMILTON_IMPORT_ERROR,
        "capabilities": [
            "is_hamilton_available",
            "hamilton_memory_add",
            "hamilton_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_hamilton_available",
    "hamilton_memory_add",
    "hamilton_memory_search",
    "hamilton_get_info",
]

if _HAMILTON_AVAILABLE:
    _logger.info("Hamilton integration loaded")
else:
    _logger.debug("Hamilton not available - no-op bridge")

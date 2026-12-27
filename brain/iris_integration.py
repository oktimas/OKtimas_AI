"""Iris integration for OKTIMAS.

Iris (unverified) [849] — optional Python package bridge with OKTIMAS memory.
https://github.com/SciTools/iris

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_IRIS_AVAILABLE = False
_IRIS_IMPORT_ERROR = None
try:
    import iris  # type: ignore
    _IRIS_AVAILABLE = True
    _IRIS_IMPORT_ERROR = None
except BaseException as exc:
    _IRIS_AVAILABLE = False
    _IRIS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.iris")
_ENV_REQUIRED = ()


def is_iris_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _IRIS_AVAILABLE


def iris_memory_add(text: str, namespace: str = "iris") -> str:
    """Store a note in the OKTIMAS memory layer under the Iris namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iris_memory_search(query: str, namespace: str = "iris", k: int = 3) -> list:
    """Search OKTIMAS memory for Iris notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iris_get_info() -> dict:
    """Return Iris integration info for discovery/registry."""
    info = {
        "name": "Iris",
        "repo": "https://github.com/SciTools/iris",
        "license": "unverified",
        "package": "scitools-iris",
        "available": _IRIS_AVAILABLE,
        "load_error": _IRIS_IMPORT_ERROR,
        "capabilities": [
            "is_iris_available",
            "iris_memory_add",
            "iris_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_iris_available",
    "iris_memory_add",
    "iris_memory_search",
    "iris_get_info",
]

if _IRIS_AVAILABLE:
    _logger.info("Iris integration loaded")
else:
    _logger.debug("Iris not available - no-op bridge")

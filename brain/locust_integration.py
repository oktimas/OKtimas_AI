"""Locust integration for OKTIMAS.

Locust (MIT) [1175] — optional Python package bridge with OKTIMAS memory.
https://github.com/locustio/locust

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LOCUST_AVAILABLE = False
_LOCUST_IMPORT_ERROR = None
try:
    import locust  # type: ignore
    _LOCUST_AVAILABLE = True
    _LOCUST_IMPORT_ERROR = None
except BaseException as exc:
    _LOCUST_AVAILABLE = False
    _LOCUST_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.locust")
_ENV_REQUIRED = ()


def is_locust_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LOCUST_AVAILABLE


def locust_memory_add(text: str, namespace: str = "locust") -> str:
    """Store a note in the OKTIMAS memory layer under the Locust namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def locust_memory_search(query: str, namespace: str = "locust", k: int = 3) -> list:
    """Search OKTIMAS memory for Locust notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def locust_get_info() -> dict:
    """Return Locust integration info for discovery/registry."""
    info = {
        "name": "Locust",
        "repo": "https://github.com/locustio/locust",
        "license": "MIT",
        "package": "locust",
        "available": _LOCUST_AVAILABLE,
        "load_error": _LOCUST_IMPORT_ERROR,
        "capabilities": [
            "is_locust_available",
            "locust_memory_add",
            "locust_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_locust_available",
    "locust_memory_add",
    "locust_memory_search",
    "locust_get_info",
]

if _LOCUST_AVAILABLE:
    _logger.info("Locust integration loaded")
else:
    _logger.debug("Locust not available - no-op bridge")

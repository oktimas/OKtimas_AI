"""Materials Project API integration for OKTIMAS.

Materials Project API (unverified) [993] — optional Python package bridge with OKTIMAS memory.
https://github.com/materialsproject/api

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_API_AVAILABLE = False
_API_IMPORT_ERROR = None
try:
    import mp_api  # type: ignore
    _API_AVAILABLE = True
    _API_IMPORT_ERROR = None
except BaseException as exc:
    _API_AVAILABLE = False
    _API_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.api")
_ENV_REQUIRED = ()


def is_api_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _API_AVAILABLE


def api_memory_add(text: str, namespace: str = "api") -> str:
    """Store a note in the OKTIMAS memory layer under the Materials Project API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def api_memory_search(query: str, namespace: str = "api", k: int = 3) -> list:
    """Search OKTIMAS memory for Materials Project API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def api_get_info() -> dict:
    """Return Materials Project API integration info for discovery/registry."""
    info = {
        "name": "Materials Project API",
        "repo": "https://github.com/materialsproject/api",
        "license": "unverified",
        "package": "mp-api",
        "available": _API_AVAILABLE,
        "load_error": _API_IMPORT_ERROR,
        "capabilities": [
            "is_api_available",
            "api_memory_add",
            "api_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_api_available",
    "api_memory_add",
    "api_memory_search",
    "api_get_info",
]

if _API_AVAILABLE:
    _logger.info("Materials Project API integration loaded")
else:
    _logger.debug("Materials Project API not available - no-op bridge")

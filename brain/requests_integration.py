"""Requests integration for OKTIMAS.

Requests (Apache-2.0) [542] — optional Python package bridge with OKTIMAS memory.
https://github.com/psf/requests

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REQUESTS_AVAILABLE = False
_REQUESTS_IMPORT_ERROR = None
try:
    import requests  # type: ignore
    _REQUESTS_AVAILABLE = True
    _REQUESTS_IMPORT_ERROR = None
except BaseException as exc:
    _REQUESTS_AVAILABLE = False
    _REQUESTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.requests")
_ENV_REQUIRED = ()


def is_requests_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REQUESTS_AVAILABLE


def requests_memory_add(text: str, namespace: str = "requests") -> str:
    """Store a note in the OKTIMAS memory layer under the Requests namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def requests_memory_search(query: str, namespace: str = "requests", k: int = 3) -> list:
    """Search OKTIMAS memory for Requests notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def requests_get_info() -> dict:
    """Return Requests integration info for discovery/registry."""
    info = {
        "name": "Requests",
        "repo": "https://github.com/psf/requests",
        "license": "Apache-2.0",
        "package": "requests",
        "available": _REQUESTS_AVAILABLE,
        "load_error": _REQUESTS_IMPORT_ERROR,
        "capabilities": [
            "is_requests_available",
            "requests_memory_add",
            "requests_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_requests_available",
    "requests_memory_add",
    "requests_memory_search",
    "requests_get_info",
]

if _REQUESTS_AVAILABLE:
    _logger.info("Requests integration loaded")
else:
    _logger.debug("Requests not available - no-op bridge")

"""HTTPX integration for OKTIMAS.

HTTPX (BSD License) [543] — optional Python package bridge with OKTIMAS memory.
https://github.com/encode/httpx

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HTTPX_AVAILABLE = False
_HTTPX_IMPORT_ERROR = None
try:
    import httpx  # type: ignore
    _HTTPX_AVAILABLE = True
    _HTTPX_IMPORT_ERROR = None
except BaseException as exc:
    _HTTPX_AVAILABLE = False
    _HTTPX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.httpx")
_ENV_REQUIRED = ()


def is_httpx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HTTPX_AVAILABLE


def httpx_memory_add(text: str, namespace: str = "httpx") -> str:
    """Store a note in the OKTIMAS memory layer under the HTTPX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def httpx_memory_search(query: str, namespace: str = "httpx", k: int = 3) -> list:
    """Search OKTIMAS memory for HTTPX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def httpx_get_info() -> dict:
    """Return HTTPX integration info for discovery/registry."""
    info = {
        "name": "HTTPX",
        "repo": "https://github.com/encode/httpx",
        "license": "BSD License",
        "package": "httpx",
        "available": _HTTPX_AVAILABLE,
        "load_error": _HTTPX_IMPORT_ERROR,
        "capabilities": [
            "is_httpx_available",
            "httpx_memory_add",
            "httpx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_httpx_available",
    "httpx_memory_add",
    "httpx_memory_search",
    "httpx_get_info",
]

if _HTTPX_AVAILABLE:
    _logger.info("HTTPX integration loaded")
else:
    _logger.debug("HTTPX not available - no-op bridge")

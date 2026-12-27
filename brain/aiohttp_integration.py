"""aiohttp integration for OKTIMAS.

aiohttp (unverified) [544] — optional Python package bridge with OKTIMAS memory.
https://github.com/aio-libs/aiohttp

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIOHTTP_AVAILABLE = False
_AIOHTTP_IMPORT_ERROR = None
try:
    import aiohttp  # type: ignore
    _AIOHTTP_AVAILABLE = True
    _AIOHTTP_IMPORT_ERROR = None
except BaseException as exc:
    _AIOHTTP_AVAILABLE = False
    _AIOHTTP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aiohttp")
_ENV_REQUIRED = ()


def is_aiohttp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIOHTTP_AVAILABLE


def aiohttp_memory_add(text: str, namespace: str = "aiohttp") -> str:
    """Store a note in the OKTIMAS memory layer under the aiohttp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiohttp_memory_search(query: str, namespace: str = "aiohttp", k: int = 3) -> list:
    """Search OKTIMAS memory for aiohttp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiohttp_get_info() -> dict:
    """Return aiohttp integration info for discovery/registry."""
    info = {
        "name": "aiohttp",
        "repo": "https://github.com/aio-libs/aiohttp",
        "license": "unverified",
        "package": "aiohttp",
        "available": _AIOHTTP_AVAILABLE,
        "load_error": _AIOHTTP_IMPORT_ERROR,
        "capabilities": [
            "is_aiohttp_available",
            "aiohttp_memory_add",
            "aiohttp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aiohttp_available",
    "aiohttp_memory_add",
    "aiohttp_memory_search",
    "aiohttp_get_info",
]

if _AIOHTTP_AVAILABLE:
    _logger.info("aiohttp integration loaded")
else:
    _logger.debug("aiohttp not available - no-op bridge")

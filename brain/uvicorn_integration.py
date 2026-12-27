"""Uvicorn integration for OKTIMAS.

Uvicorn (unverified) [545] — optional Python package bridge with OKTIMAS memory.
https://github.com/Kludex/uvicorn

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UVICORN_AVAILABLE = False
_UVICORN_IMPORT_ERROR = None
try:
    import uvicorn  # type: ignore
    _UVICORN_AVAILABLE = True
    _UVICORN_IMPORT_ERROR = None
except BaseException as exc:
    _UVICORN_AVAILABLE = False
    _UVICORN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uvicorn")
_ENV_REQUIRED = ()


def is_uvicorn_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UVICORN_AVAILABLE


def uvicorn_memory_add(text: str, namespace: str = "uvicorn") -> str:
    """Store a note in the OKTIMAS memory layer under the Uvicorn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uvicorn_memory_search(query: str, namespace: str = "uvicorn", k: int = 3) -> list:
    """Search OKTIMAS memory for Uvicorn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uvicorn_get_info() -> dict:
    """Return Uvicorn integration info for discovery/registry."""
    info = {
        "name": "Uvicorn",
        "repo": "https://github.com/Kludex/uvicorn",
        "license": "unverified",
        "package": "uvicorn",
        "available": _UVICORN_AVAILABLE,
        "load_error": _UVICORN_IMPORT_ERROR,
        "capabilities": [
            "is_uvicorn_available",
            "uvicorn_memory_add",
            "uvicorn_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uvicorn_available",
    "uvicorn_memory_add",
    "uvicorn_memory_search",
    "uvicorn_get_info",
]

if _UVICORN_AVAILABLE:
    _logger.info("Uvicorn integration loaded")
else:
    _logger.debug("Uvicorn not available - no-op bridge")

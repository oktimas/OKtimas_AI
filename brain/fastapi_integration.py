"""FastAPI integration for OKTIMAS.

Provides select FastAPI capabilities integrated into the OKTIMAS framework.
FastAPI is a modern, fast web framework for building APIs with Python.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/fastapi/fastapi
"""

from __future__ import annotations

import logging

_FASTAPI_AVAILABLE = False

try:
    import fastapi
    _FASTAPI_AVAILABLE = True
except Exception:
    _FASTAPI_AVAILABLE = False

_logger = logging.getLogger("oktimas.fastapi")


def is_fastapi_available() -> bool:
    """Check if FastAPI is available in the current environment."""
    return _FASTAPI_AVAILABLE


def fastapi_get_info() -> dict:
    """Return FastAPI integration info for discovery/registry."""
    return {
        "name": "FastAPI",
        "repo": "https://github.com/fastapi/fastapi",
        "license": "MIT",
        "available": _FASTAPI_AVAILABLE,
        "capabilities": [
            "is_fastapi_available",
            "fastapi_memory_add",
            "fastapi_memory_search",
        ],
    }


def fastapi_memory_add(text: str, namespace: str = "fastapi") -> str:
    """Add memory using FastAPI format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastapi_memory_search(query: str, namespace: str = "fastapi", k: int = 3) -> list:
    """Search memory using FastAPI query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_fastapi_available",
    "fastapi_get_info",
    "fastapi_memory_add",
    "fastapi_memory_search",
]

if _FASTAPI_AVAILABLE:
    _logger.info("FastAPI integration loaded successfully")
else:
    _logger.debug("FastAPI not available - integration will be no-op")

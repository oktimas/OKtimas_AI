"""Starlette integration for OKTIMAS.

Starlette (unverified) [546] — optional Python package bridge with OKTIMAS memory.
https://github.com/Kludex/starlette

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STARLETTE_AVAILABLE = False
_STARLETTE_IMPORT_ERROR = None
try:
    import starlette  # type: ignore
    _STARLETTE_AVAILABLE = True
    _STARLETTE_IMPORT_ERROR = None
except BaseException as exc:
    _STARLETTE_AVAILABLE = False
    _STARLETTE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.starlette")
_ENV_REQUIRED = ()


def is_starlette_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STARLETTE_AVAILABLE


def starlette_memory_add(text: str, namespace: str = "starlette") -> str:
    """Store a note in the OKTIMAS memory layer under the Starlette namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def starlette_memory_search(query: str, namespace: str = "starlette", k: int = 3) -> list:
    """Search OKTIMAS memory for Starlette notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def starlette_get_info() -> dict:
    """Return Starlette integration info for discovery/registry."""
    info = {
        "name": "Starlette",
        "repo": "https://github.com/Kludex/starlette",
        "license": "unverified",
        "package": "starlette",
        "available": _STARLETTE_AVAILABLE,
        "load_error": _STARLETTE_IMPORT_ERROR,
        "capabilities": [
            "is_starlette_available",
            "starlette_memory_add",
            "starlette_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_starlette_available",
    "starlette_memory_add",
    "starlette_memory_search",
    "starlette_get_info",
]

if _STARLETTE_AVAILABLE:
    _logger.info("Starlette integration loaded")
else:
    _logger.debug("Starlette not available - no-op bridge")

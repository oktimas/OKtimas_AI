"""dotagent integration for OKTIMAS.

dotagent (Apache-2.0) [20] — optional Python package bridge with OKTIMAS memory.
https://github.com/dot-agent/nextpy

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEXTPY_AVAILABLE = False
_NEXTPY_IMPORT_ERROR = None
try:
    import nextpy  # type: ignore
    _NEXTPY_AVAILABLE = True
    _NEXTPY_IMPORT_ERROR = None
except BaseException as exc:
    _NEXTPY_AVAILABLE = False
    _NEXTPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nextpy")
_ENV_REQUIRED = ('NEXTPY_URL',)


def is_nextpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEXTPY_AVAILABLE


def nextpy_memory_add(text: str, namespace: str = "nextpy") -> str:
    """Store a note in the OKTIMAS memory layer under the dotagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nextpy_memory_search(query: str, namespace: str = "nextpy", k: int = 3) -> list:
    """Search OKTIMAS memory for dotagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nextpy_get_info() -> dict:
    """Return dotagent integration info for discovery/registry."""
    info = {
        "name": "dotagent",
        "repo": "https://github.com/dot-agent/nextpy",
        "license": "Apache-2.0",
        "package": "nextpy",
        "available": _NEXTPY_AVAILABLE,
        "load_error": _NEXTPY_IMPORT_ERROR,
        "capabilities": [
            "is_nextpy_available",
            "nextpy_memory_add",
            "nextpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nextpy_available",
    "nextpy_memory_add",
    "nextpy_memory_search",
    "nextpy_get_info",
]

if _NEXTPY_AVAILABLE:
    _logger.info("dotagent integration loaded")
else:
    _logger.debug("dotagent not available - no-op bridge")

"""aiortc integration for OKTIMAS.

aiortc (unverified) [127] — optional Python package bridge with OKTIMAS memory.
https://github.com/aiortc/aiortc

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIORTC_AVAILABLE = False
_AIORTC_IMPORT_ERROR = None
try:
    import aiortc  # type: ignore
    _AIORTC_AVAILABLE = True
    _AIORTC_IMPORT_ERROR = None
except BaseException as exc:
    _AIORTC_AVAILABLE = False
    _AIORTC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aiortc")
_ENV_REQUIRED = ('AIORTC_URL',)


def is_aiortc_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIORTC_AVAILABLE


def aiortc_memory_add(text: str, namespace: str = "aiortc") -> str:
    """Store a note in the OKTIMAS memory layer under the aiortc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiortc_memory_search(query: str, namespace: str = "aiortc", k: int = 3) -> list:
    """Search OKTIMAS memory for aiortc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiortc_get_info() -> dict:
    """Return aiortc integration info for discovery/registry."""
    info = {
        "name": "aiortc",
        "repo": "https://github.com/aiortc/aiortc",
        "license": "unverified",
        "package": "aiortc",
        "available": _AIORTC_AVAILABLE,
        "load_error": _AIORTC_IMPORT_ERROR,
        "capabilities": [
            "is_aiortc_available",
            "aiortc_memory_add",
            "aiortc_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aiortc_available",
    "aiortc_memory_add",
    "aiortc_memory_search",
    "aiortc_get_info",
]

if _AIORTC_AVAILABLE:
    _logger.info("aiortc integration loaded")
else:
    _logger.debug("aiortc not available - no-op bridge")

"""LEANN integration for OKTIMAS.

LEANN (MIT) [27] — optional Python package bridge with OKTIMAS memory.
https://github.com/StarTrail-org/LEANN

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LEANN_AVAILABLE = False
_LEANN_IMPORT_ERROR = None
try:
    import leann  # type: ignore
    _LEANN_AVAILABLE = True
    _LEANN_IMPORT_ERROR = None
except BaseException as exc:
    _LEANN_AVAILABLE = False
    _LEANN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.leann")
_ENV_REQUIRED = ('LEANN_URL',)


def is_leann_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LEANN_AVAILABLE


def leann_memory_add(text: str, namespace: str = "leann") -> str:
    """Store a note in the OKTIMAS memory layer under the LEANN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leann_memory_search(query: str, namespace: str = "leann", k: int = 3) -> list:
    """Search OKTIMAS memory for LEANN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leann_get_info() -> dict:
    """Return LEANN integration info for discovery/registry."""
    info = {
        "name": "LEANN",
        "repo": "https://github.com/StarTrail-org/LEANN",
        "license": "MIT",
        "package": "leann",
        "available": _LEANN_AVAILABLE,
        "load_error": _LEANN_IMPORT_ERROR,
        "capabilities": [
            "is_leann_available",
            "leann_memory_add",
            "leann_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_leann_available",
    "leann_memory_add",
    "leann_memory_search",
    "leann_get_info",
]

if _LEANN_AVAILABLE:
    _logger.info("LEANN integration loaded")
else:
    _logger.debug("LEANN not available - no-op bridge")

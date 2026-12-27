"""STUMPY integration for OKTIMAS.

STUMPY (unverified) [366] — optional Python package bridge with OKTIMAS memory.
https://github.com/stumpy-dev/stumpy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STUMPY_AVAILABLE = False
_STUMPY_IMPORT_ERROR = None
try:
    import stumpy  # type: ignore
    _STUMPY_AVAILABLE = True
    _STUMPY_IMPORT_ERROR = None
except BaseException as exc:
    _STUMPY_AVAILABLE = False
    _STUMPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.stumpy")
_ENV_REQUIRED = ()


def is_stumpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STUMPY_AVAILABLE


def stumpy_memory_add(text: str, namespace: str = "stumpy") -> str:
    """Store a note in the OKTIMAS memory layer under the STUMPY namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stumpy_memory_search(query: str, namespace: str = "stumpy", k: int = 3) -> list:
    """Search OKTIMAS memory for STUMPY notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stumpy_get_info() -> dict:
    """Return STUMPY integration info for discovery/registry."""
    info = {
        "name": "STUMPY",
        "repo": "https://github.com/stumpy-dev/stumpy",
        "license": "unverified",
        "package": "stumpy",
        "available": _STUMPY_AVAILABLE,
        "load_error": _STUMPY_IMPORT_ERROR,
        "capabilities": [
            "is_stumpy_available",
            "stumpy_memory_add",
            "stumpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_stumpy_available",
    "stumpy_memory_add",
    "stumpy_memory_search",
    "stumpy_get_info",
]

if _STUMPY_AVAILABLE:
    _logger.info("STUMPY integration loaded")
else:
    _logger.debug("STUMPY not available - no-op bridge")

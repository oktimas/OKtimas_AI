"""sktime integration for OKTIMAS.

sktime (unverified) [1607] — optional Python package bridge with OKTIMAS memory.
https://github.com/sktime/sktime

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SKTIME_2_AVAILABLE = False
_SKTIME_2_IMPORT_ERROR = None
try:
    import sktime  # type: ignore
    _SKTIME_2_AVAILABLE = True
    _SKTIME_2_IMPORT_ERROR = None
except BaseException as exc:
    _SKTIME_2_AVAILABLE = False
    _SKTIME_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sktime_2")
_ENV_REQUIRED = ()


def is_sktime_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SKTIME_2_AVAILABLE


def sktime_2_memory_add(text: str, namespace: str = "sktime_2") -> str:
    """Store a note in the OKTIMAS memory layer under the sktime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sktime_2_memory_search(query: str, namespace: str = "sktime_2", k: int = 3) -> list:
    """Search OKTIMAS memory for sktime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sktime_2_get_info() -> dict:
    """Return sktime integration info for discovery/registry."""
    info = {
        "name": "sktime",
        "repo": "https://github.com/sktime/sktime",
        "license": "unverified",
        "package": "sktime",
        "available": _SKTIME_2_AVAILABLE,
        "load_error": _SKTIME_2_IMPORT_ERROR,
        "capabilities": [
            "is_sktime_2_available",
            "sktime_2_memory_add",
            "sktime_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sktime_2_available",
    "sktime_2_memory_add",
    "sktime_2_memory_search",
    "sktime_2_get_info",
]

if _SKTIME_2_AVAILABLE:
    _logger.info("sktime integration loaded")
else:
    _logger.debug("sktime not available - no-op bridge")

"""Tutor integration for OKTIMAS.

Tutor (AGPL-3.0-only) [1043] — optional Python package bridge with OKTIMAS memory.
https://github.com/overhangio/tutor

License: AGPL-3.0-only. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TUTOR_AVAILABLE = False
_TUTOR_IMPORT_ERROR = None
try:
    import tutor  # type: ignore
    _TUTOR_AVAILABLE = True
    _TUTOR_IMPORT_ERROR = None
except BaseException as exc:
    _TUTOR_AVAILABLE = False
    _TUTOR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tutor")
_ENV_REQUIRED = ()


def is_tutor_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TUTOR_AVAILABLE


def tutor_memory_add(text: str, namespace: str = "tutor") -> str:
    """Store a note in the OKTIMAS memory layer under the Tutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tutor_memory_search(query: str, namespace: str = "tutor", k: int = 3) -> list:
    """Search OKTIMAS memory for Tutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tutor_get_info() -> dict:
    """Return Tutor integration info for discovery/registry."""
    info = {
        "name": "Tutor",
        "repo": "https://github.com/overhangio/tutor",
        "license": "AGPL-3.0-only",
        "package": "tutor",
        "available": _TUTOR_AVAILABLE,
        "load_error": _TUTOR_IMPORT_ERROR,
        "capabilities": [
            "is_tutor_available",
            "tutor_memory_add",
            "tutor_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tutor_available",
    "tutor_memory_add",
    "tutor_memory_search",
    "tutor_get_info",
]

if _TUTOR_AVAILABLE:
    _logger.info("Tutor integration loaded")
else:
    _logger.debug("Tutor not available - no-op bridge")

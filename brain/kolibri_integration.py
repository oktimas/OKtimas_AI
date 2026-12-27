"""Kolibri integration for OKTIMAS.

Kolibri (MIT) [1045] — optional Python package bridge with OKTIMAS memory.
https://github.com/learningequality/kolibri

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KOLIBRI_AVAILABLE = False
_KOLIBRI_IMPORT_ERROR = None
try:
    import kolibri  # type: ignore
    _KOLIBRI_AVAILABLE = True
    _KOLIBRI_IMPORT_ERROR = None
except BaseException as exc:
    _KOLIBRI_AVAILABLE = False
    _KOLIBRI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kolibri")
_ENV_REQUIRED = ()


def is_kolibri_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KOLIBRI_AVAILABLE


def kolibri_memory_add(text: str, namespace: str = "kolibri") -> str:
    """Store a note in the OKTIMAS memory layer under the Kolibri namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kolibri_memory_search(query: str, namespace: str = "kolibri", k: int = 3) -> list:
    """Search OKTIMAS memory for Kolibri notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kolibri_get_info() -> dict:
    """Return Kolibri integration info for discovery/registry."""
    info = {
        "name": "Kolibri",
        "repo": "https://github.com/learningequality/kolibri",
        "license": "MIT",
        "package": "kolibri",
        "available": _KOLIBRI_AVAILABLE,
        "load_error": _KOLIBRI_IMPORT_ERROR,
        "capabilities": [
            "is_kolibri_available",
            "kolibri_memory_add",
            "kolibri_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kolibri_available",
    "kolibri_memory_add",
    "kolibri_memory_search",
    "kolibri_get_info",
]

if _KOLIBRI_AVAILABLE:
    _logger.info("Kolibri integration loaded")
else:
    _logger.debug("Kolibri not available - no-op bridge")

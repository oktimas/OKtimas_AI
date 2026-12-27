"""Camelot integration for OKTIMAS.

Camelot (MIT) [657] — optional Python package bridge with OKTIMAS memory.
https://github.com/camelot-dev/camelot

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CAMELOT_AVAILABLE = False
_CAMELOT_IMPORT_ERROR = None
try:
    import camelot  # type: ignore
    _CAMELOT_AVAILABLE = True
    _CAMELOT_IMPORT_ERROR = None
except BaseException as exc:
    _CAMELOT_AVAILABLE = False
    _CAMELOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.camelot")
_ENV_REQUIRED = ()


def is_camelot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CAMELOT_AVAILABLE


def camelot_memory_add(text: str, namespace: str = "camelot") -> str:
    """Store a note in the OKTIMAS memory layer under the Camelot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camelot_memory_search(query: str, namespace: str = "camelot", k: int = 3) -> list:
    """Search OKTIMAS memory for Camelot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camelot_get_info() -> dict:
    """Return Camelot integration info for discovery/registry."""
    info = {
        "name": "Camelot",
        "repo": "https://github.com/camelot-dev/camelot",
        "license": "MIT",
        "package": "camelot-py",
        "available": _CAMELOT_AVAILABLE,
        "load_error": _CAMELOT_IMPORT_ERROR,
        "capabilities": [
            "is_camelot_available",
            "camelot_memory_add",
            "camelot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_camelot_available",
    "camelot_memory_add",
    "camelot_memory_search",
    "camelot_get_info",
]

if _CAMELOT_AVAILABLE:
    _logger.info("Camelot integration loaded")
else:
    _logger.debug("Camelot not available - no-op bridge")

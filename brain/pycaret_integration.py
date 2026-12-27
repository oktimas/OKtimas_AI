"""PyCaret integration for OKTIMAS.

PyCaret (MIT) [B348] — optional Python package bridge with OKTIMAS memory.
https://github.com/pycaret/pycaret

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYCARET_AVAILABLE = False
_PYCARET_IMPORT_ERROR = None
try:
    import pycaret  # type: ignore
    _PYCARET_AVAILABLE = True
    _PYCARET_IMPORT_ERROR = None
except Exception as exc:
    _PYCARET_AVAILABLE = False
    _PYCARET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pycaret")
_ENV_REQUIRED = ()


def is_pycaret_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYCARET_AVAILABLE


def pycaret_memory_add(text: str, namespace: str = "pycaret") -> str:
    """Store a note in the OKTIMAS memory layer under the PyCaret namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pycaret_memory_search(query: str, namespace: str = "pycaret", k: int = 3) -> list:
    """Search OKTIMAS memory for PyCaret notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pycaret_get_info() -> dict:
    """Return PyCaret integration info for discovery/registry."""
    info = {
        "name": "PyCaret",
        "repo": "https://github.com/pycaret/pycaret",
        "license": "MIT",
        "package": "pycaret",
        "available": _PYCARET_AVAILABLE,
        "load_error": _PYCARET_IMPORT_ERROR,
        "capabilities": [
            "is_pycaret_available",
            "pycaret_memory_add",
            "pycaret_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pycaret_available",
    "pycaret_memory_add",
    "pycaret_memory_search",
    "pycaret_get_info",
]

if _PYCARET_AVAILABLE:
    _logger.info("PyCaret integration loaded")
else:
    _logger.debug("PyCaret not available - no-op bridge")

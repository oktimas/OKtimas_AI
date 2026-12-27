"""PyNite integration for OKTIMAS.

PyNite (MIT) [892] — optional Python package bridge with OKTIMAS memory.
https://github.com/JWock82/Pynite

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYNITE_AVAILABLE = False
_PYNITE_IMPORT_ERROR = None
try:
    import PyNite  # type: ignore
    _PYNITE_AVAILABLE = True
    _PYNITE_IMPORT_ERROR = None
except BaseException as exc:
    _PYNITE_AVAILABLE = False
    _PYNITE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pynite")
_ENV_REQUIRED = ()


def is_pynite_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYNITE_AVAILABLE


def pynite_memory_add(text: str, namespace: str = "pynite") -> str:
    """Store a note in the OKTIMAS memory layer under the PyNite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pynite_memory_search(query: str, namespace: str = "pynite", k: int = 3) -> list:
    """Search OKTIMAS memory for PyNite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pynite_get_info() -> dict:
    """Return PyNite integration info for discovery/registry."""
    info = {
        "name": "PyNite",
        "repo": "https://github.com/JWock82/Pynite",
        "license": "MIT",
        "package": "PyNite",
        "available": _PYNITE_AVAILABLE,
        "load_error": _PYNITE_IMPORT_ERROR,
        "capabilities": [
            "is_pynite_available",
            "pynite_memory_add",
            "pynite_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pynite_available",
    "pynite_memory_add",
    "pynite_memory_search",
    "pynite_get_info",
]

if _PYNITE_AVAILABLE:
    _logger.info("PyNite integration loaded")
else:
    _logger.debug("PyNite not available - no-op bridge")

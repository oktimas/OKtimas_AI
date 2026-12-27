"""Magentic integration for OKTIMAS.

Magentic (MIT) [B44] — optional Python package bridge with OKTIMAS memory.
https://github.com/jackmpcollins/magentic

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MAGENTIC_AVAILABLE = False
_MAGENTIC_IMPORT_ERROR = None
try:
    import magentic  # type: ignore
    _MAGENTIC_AVAILABLE = True
    _MAGENTIC_IMPORT_ERROR = None
except Exception as exc:
    _MAGENTIC_AVAILABLE = False
    _MAGENTIC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.magentic")
_ENV_REQUIRED = ()


def is_magentic_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MAGENTIC_AVAILABLE


def magentic_memory_add(text: str, namespace: str = "magentic") -> str:
    """Store a note in the OKTIMAS memory layer under the Magentic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magentic_memory_search(query: str, namespace: str = "magentic", k: int = 3) -> list:
    """Search OKTIMAS memory for Magentic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magentic_get_info() -> dict:
    """Return Magentic integration info for discovery/registry."""
    info = {
        "name": "Magentic",
        "repo": "https://github.com/jackmpcollins/magentic",
        "license": "MIT",
        "package": "magentic",
        "available": _MAGENTIC_AVAILABLE,
        "load_error": _MAGENTIC_IMPORT_ERROR,
        "capabilities": [
            "is_magentic_available",
            "magentic_memory_add",
            "magentic_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_magentic_available",
    "magentic_memory_add",
    "magentic_memory_search",
    "magentic_get_info",
]

if _MAGENTIC_AVAILABLE:
    _logger.info("Magentic integration loaded")
else:
    _logger.debug("Magentic not available - no-op bridge")

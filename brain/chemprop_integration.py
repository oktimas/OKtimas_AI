"""Chemprop integration for OKTIMAS.

Message-passing molecular property prediction.
https://github.com/chemprop/chemprop

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHEMPROP_AVAILABLE = False
_CHEMPROP_IMPORT_ERROR = None
try:
    import chemprop  # type: ignore
    _CHEMPROP_AVAILABLE = True
    _CHEMPROP_IMPORT_ERROR = None
except Exception as exc:
    _CHEMPROP_AVAILABLE = False
    _CHEMPROP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chemprop")
_ENV_REQUIRED = ()


def is_chemprop_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHEMPROP_AVAILABLE


def chemprop_memory_add(text: str, namespace: str = "chemprop") -> str:
    """Store a note in the OKTIMAS memory layer under the Chemprop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chemprop_memory_search(query: str, namespace: str = "chemprop", k: int = 3) -> list:
    """Search OKTIMAS memory for Chemprop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chemprop_get_info() -> dict:
    """Return Chemprop integration info for discovery/registry."""
    info = {
        "name": "Chemprop",
        "repo": "https://github.com/chemprop/chemprop",
        "license": "MIT",
        "package": "chemprop",
        "available": _CHEMPROP_AVAILABLE,
        "load_error": _CHEMPROP_IMPORT_ERROR,
        "capabilities": [
            "is_chemprop_available",
            "chemprop_memory_add",
            "chemprop_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chemprop_available",
    "chemprop_memory_add",
    "chemprop_memory_search",
    "chemprop_get_info",
]

if _CHEMPROP_AVAILABLE:
    _logger.info("Chemprop integration loaded")
else:
    _logger.debug("Chemprop not available - no-op bridge")

"""Fairlearn integration for OKTIMAS.

Fairlearn (MIT) [B225] — optional Python package bridge with OKTIMAS memory.
https://github.com/fairlearn/fairlearn

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FAIRLEARN_AVAILABLE = False
_FAIRLEARN_IMPORT_ERROR = None
try:
    import fairlearn  # type: ignore
    _FAIRLEARN_AVAILABLE = True
    _FAIRLEARN_IMPORT_ERROR = None
except Exception as exc:
    _FAIRLEARN_AVAILABLE = False
    _FAIRLEARN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fairlearn")
_ENV_REQUIRED = ()


def is_fairlearn_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FAIRLEARN_AVAILABLE


def fairlearn_memory_add(text: str, namespace: str = "fairlearn") -> str:
    """Store a note in the OKTIMAS memory layer under the Fairlearn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fairlearn_memory_search(query: str, namespace: str = "fairlearn", k: int = 3) -> list:
    """Search OKTIMAS memory for Fairlearn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fairlearn_get_info() -> dict:
    """Return Fairlearn integration info for discovery/registry."""
    info = {
        "name": "Fairlearn",
        "repo": "https://github.com/fairlearn/fairlearn",
        "license": "MIT",
        "package": "fairlearn",
        "available": _FAIRLEARN_AVAILABLE,
        "load_error": _FAIRLEARN_IMPORT_ERROR,
        "capabilities": [
            "is_fairlearn_available",
            "fairlearn_memory_add",
            "fairlearn_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fairlearn_available",
    "fairlearn_memory_add",
    "fairlearn_memory_search",
    "fairlearn_get_info",
]

if _FAIRLEARN_AVAILABLE:
    _logger.info("Fairlearn integration loaded")
else:
    _logger.debug("Fairlearn not available - no-op bridge")

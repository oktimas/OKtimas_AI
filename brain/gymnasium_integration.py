"""Gymnasium integration for OKTIMAS.

Reinforcement learning environments API.
https://github.com/Farama-Foundation/Gymnasium

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GYMNASIUM_AVAILABLE = False
_GYMNASIUM_IMPORT_ERROR = None
try:
    import gymnasium  # type: ignore
    _GYMNASIUM_AVAILABLE = True
    _GYMNASIUM_IMPORT_ERROR = None
except Exception as exc:
    _GYMNASIUM_AVAILABLE = False
    _GYMNASIUM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gymnasium")
_ENV_REQUIRED = ()


def is_gymnasium_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GYMNASIUM_AVAILABLE


def gymnasium_memory_add(text: str, namespace: str = "gymnasium") -> str:
    """Store a note in the OKTIMAS memory layer under the Gymnasium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gymnasium_memory_search(query: str, namespace: str = "gymnasium", k: int = 3) -> list:
    """Search OKTIMAS memory for Gymnasium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gymnasium_get_info() -> dict:
    """Return Gymnasium integration info for discovery/registry."""
    info = {
        "name": "Gymnasium",
        "repo": "https://github.com/Farama-Foundation/Gymnasium",
        "license": "MIT",
        "package": "gymnasium",
        "available": _GYMNASIUM_AVAILABLE,
        "load_error": _GYMNASIUM_IMPORT_ERROR,
        "capabilities": [
            "is_gymnasium_available",
            "gymnasium_memory_add",
            "gymnasium_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gymnasium_available",
    "gymnasium_memory_add",
    "gymnasium_memory_search",
    "gymnasium_get_info",
]

if _GYMNASIUM_AVAILABLE:
    _logger.info("Gymnasium integration loaded")
else:
    _logger.debug("Gymnasium not available - no-op bridge")

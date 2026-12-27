"""Kanboard integration for OKTIMAS.

Kanboard (unverified) [759] — optional Python package bridge with OKTIMAS memory.
https://github.com/kanboard/kanboard

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KANBOARD_AVAILABLE = False
_KANBOARD_IMPORT_ERROR = None
try:
    import kanboard  # type: ignore
    _KANBOARD_AVAILABLE = True
    _KANBOARD_IMPORT_ERROR = None
except BaseException as exc:
    _KANBOARD_AVAILABLE = False
    _KANBOARD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kanboard")
_ENV_REQUIRED = ()


def is_kanboard_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KANBOARD_AVAILABLE


def kanboard_memory_add(text: str, namespace: str = "kanboard") -> str:
    """Store a note in the OKTIMAS memory layer under the Kanboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kanboard_memory_search(query: str, namespace: str = "kanboard", k: int = 3) -> list:
    """Search OKTIMAS memory for Kanboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kanboard_get_info() -> dict:
    """Return Kanboard integration info for discovery/registry."""
    info = {
        "name": "Kanboard",
        "repo": "https://github.com/kanboard/kanboard",
        "license": "unverified",
        "package": "kanboard",
        "available": _KANBOARD_AVAILABLE,
        "load_error": _KANBOARD_IMPORT_ERROR,
        "capabilities": [
            "is_kanboard_available",
            "kanboard_memory_add",
            "kanboard_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kanboard_available",
    "kanboard_memory_add",
    "kanboard_memory_search",
    "kanboard_get_info",
]

if _KANBOARD_AVAILABLE:
    _logger.info("Kanboard integration loaded")
else:
    _logger.debug("Kanboard not available - no-op bridge")

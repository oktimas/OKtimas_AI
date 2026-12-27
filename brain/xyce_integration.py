"""Xyce/Xyce integration for OKTIMAS.

Xyce/Xyce (GNU General Public License v3 (GPLv3)) [1262] — optional Python package bridge with OKTIMAS memory.
https://github.com/Xyce/Xyce

License: GNU General Public License v3 (GPLv3). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XYCE_AVAILABLE = False
_XYCE_IMPORT_ERROR = None
try:
    import xyce  # type: ignore
    _XYCE_AVAILABLE = True
    _XYCE_IMPORT_ERROR = None
except BaseException as exc:
    _XYCE_AVAILABLE = False
    _XYCE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xyce")
_ENV_REQUIRED = ()


def is_xyce_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XYCE_AVAILABLE


def xyce_memory_add(text: str, namespace: str = "xyce") -> str:
    """Store a note in the OKTIMAS memory layer under the Xyce/Xyce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xyce_memory_search(query: str, namespace: str = "xyce", k: int = 3) -> list:
    """Search OKTIMAS memory for Xyce/Xyce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xyce_get_info() -> dict:
    """Return Xyce/Xyce integration info for discovery/registry."""
    info = {
        "name": "Xyce/Xyce",
        "repo": "https://github.com/Xyce/Xyce",
        "license": "GNU General Public License v3 (GPLv3)",
        "package": "xyce",
        "available": _XYCE_AVAILABLE,
        "load_error": _XYCE_IMPORT_ERROR,
        "capabilities": [
            "is_xyce_available",
            "xyce_memory_add",
            "xyce_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xyce_available",
    "xyce_memory_add",
    "xyce_memory_search",
    "xyce_get_info",
]

if _XYCE_AVAILABLE:
    _logger.info("Xyce/Xyce integration loaded")
else:
    _logger.debug("Xyce/Xyce not available - no-op bridge")

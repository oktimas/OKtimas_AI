"""Appwrite integration for OKTIMAS.

Appwrite (BSD-3-Clause) [B299] — optional Python package bridge with OKTIMAS memory.
https://github.com/appwrite/appwrite

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_APPWRITE_AVAILABLE = False
_APPWRITE_IMPORT_ERROR = None
try:
    import appwrite  # type: ignore
    _APPWRITE_AVAILABLE = True
    _APPWRITE_IMPORT_ERROR = None
except Exception as exc:
    _APPWRITE_AVAILABLE = False
    _APPWRITE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.appwrite")
_ENV_REQUIRED = ('APPWRITE_URL',)


def is_appwrite_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _APPWRITE_AVAILABLE


def appwrite_memory_add(text: str, namespace: str = "appwrite") -> str:
    """Store a note in the OKTIMAS memory layer under the Appwrite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appwrite_memory_search(query: str, namespace: str = "appwrite", k: int = 3) -> list:
    """Search OKTIMAS memory for Appwrite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appwrite_get_info() -> dict:
    """Return Appwrite integration info for discovery/registry."""
    info = {
        "name": "Appwrite",
        "repo": "https://github.com/appwrite/appwrite",
        "license": "BSD-3-Clause",
        "package": "appwrite",
        "available": _APPWRITE_AVAILABLE,
        "load_error": _APPWRITE_IMPORT_ERROR,
        "capabilities": [
            "is_appwrite_available",
            "appwrite_memory_add",
            "appwrite_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_appwrite_available",
    "appwrite_memory_add",
    "appwrite_memory_search",
    "appwrite_get_info",
]

if _APPWRITE_AVAILABLE:
    _logger.info("Appwrite integration loaded")
else:
    _logger.debug("Appwrite not available - no-op bridge")

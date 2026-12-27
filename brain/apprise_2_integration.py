"""Apprise integration for OKTIMAS.

Apprise (BSD-2-Clause) [1157] — optional Python package bridge with OKTIMAS memory.
https://github.com/caronc/apprise

License: BSD-2-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_APPRISE_2_AVAILABLE = False
_APPRISE_2_IMPORT_ERROR = None
try:
    import apprise  # type: ignore
    _APPRISE_2_AVAILABLE = True
    _APPRISE_2_IMPORT_ERROR = None
except BaseException as exc:
    _APPRISE_2_AVAILABLE = False
    _APPRISE_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.apprise_2")
_ENV_REQUIRED = ()


def is_apprise_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _APPRISE_2_AVAILABLE


def apprise_2_memory_add(text: str, namespace: str = "apprise_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Apprise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apprise_2_memory_search(query: str, namespace: str = "apprise_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Apprise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apprise_2_get_info() -> dict:
    """Return Apprise integration info for discovery/registry."""
    info = {
        "name": "Apprise",
        "repo": "https://github.com/caronc/apprise",
        "license": "BSD-2-Clause",
        "package": "apprise",
        "available": _APPRISE_2_AVAILABLE,
        "load_error": _APPRISE_2_IMPORT_ERROR,
        "capabilities": [
            "is_apprise_2_available",
            "apprise_2_memory_add",
            "apprise_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_apprise_2_available",
    "apprise_2_memory_add",
    "apprise_2_memory_search",
    "apprise_2_get_info",
]

if _APPRISE_2_AVAILABLE:
    _logger.info("Apprise integration loaded")
else:
    _logger.debug("Apprise not available - no-op bridge")

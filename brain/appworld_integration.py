"""AppWorld integration for OKTIMAS.

AppWorld (Apache-2.0) [B200] — optional Python package bridge with OKTIMAS memory.
https://github.com/StonyBrookNLP/appworld

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_APPWORLD_AVAILABLE = False
_APPWORLD_IMPORT_ERROR = None
try:
    import appworld  # type: ignore
    _APPWORLD_AVAILABLE = True
    _APPWORLD_IMPORT_ERROR = None
except Exception as exc:
    _APPWORLD_AVAILABLE = False
    _APPWORLD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.appworld")
_ENV_REQUIRED = ()


def is_appworld_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _APPWORLD_AVAILABLE


def appworld_memory_add(text: str, namespace: str = "appworld") -> str:
    """Store a note in the OKTIMAS memory layer under the AppWorld namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appworld_memory_search(query: str, namespace: str = "appworld", k: int = 3) -> list:
    """Search OKTIMAS memory for AppWorld notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appworld_get_info() -> dict:
    """Return AppWorld integration info for discovery/registry."""
    info = {
        "name": "AppWorld",
        "repo": "https://github.com/StonyBrookNLP/appworld",
        "license": "Apache-2.0",
        "package": "appworld",
        "available": _APPWORLD_AVAILABLE,
        "load_error": _APPWORLD_IMPORT_ERROR,
        "capabilities": [
            "is_appworld_available",
            "appworld_memory_add",
            "appworld_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_appworld_available",
    "appworld_memory_add",
    "appworld_memory_search",
    "appworld_get_info",
]

if _APPWORLD_AVAILABLE:
    _logger.info("AppWorld integration loaded")
else:
    _logger.debug("AppWorld not available - no-op bridge")

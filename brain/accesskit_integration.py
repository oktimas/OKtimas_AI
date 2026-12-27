"""AccessKit integration for OKTIMAS.

AccessKit (unverified) [69] — optional Python package bridge with OKTIMAS memory.
https://github.com/AccessKit/accesskit

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ACCESSKIT_AVAILABLE = False
_ACCESSKIT_IMPORT_ERROR = None
try:
    import accesskit  # type: ignore
    _ACCESSKIT_AVAILABLE = True
    _ACCESSKIT_IMPORT_ERROR = None
except BaseException as exc:
    _ACCESSKIT_AVAILABLE = False
    _ACCESSKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.accesskit")
_ENV_REQUIRED = ('ACCESSKIT_URL',)


def is_accesskit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ACCESSKIT_AVAILABLE


def accesskit_memory_add(text: str, namespace: str = "accesskit") -> str:
    """Store a note in the OKTIMAS memory layer under the AccessKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def accesskit_memory_search(query: str, namespace: str = "accesskit", k: int = 3) -> list:
    """Search OKTIMAS memory for AccessKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def accesskit_get_info() -> dict:
    """Return AccessKit integration info for discovery/registry."""
    info = {
        "name": "AccessKit",
        "repo": "https://github.com/AccessKit/accesskit",
        "license": "unverified",
        "package": "accesskit",
        "available": _ACCESSKIT_AVAILABLE,
        "load_error": _ACCESSKIT_IMPORT_ERROR,
        "capabilities": [
            "is_accesskit_available",
            "accesskit_memory_add",
            "accesskit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_accesskit_available",
    "accesskit_memory_add",
    "accesskit_memory_search",
    "accesskit_get_info",
]

if _ACCESSKIT_AVAILABLE:
    _logger.info("AccessKit integration loaded")
else:
    _logger.debug("AccessKit not available - no-op bridge")

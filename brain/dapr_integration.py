"""Dapr integration for OKTIMAS.

Dapr (Apache-2.0) [243] — optional Python package bridge with OKTIMAS memory.
https://github.com/dapr/dapr

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DAPR_AVAILABLE = False
_DAPR_IMPORT_ERROR = None
try:
    import dapr  # type: ignore
    _DAPR_AVAILABLE = True
    _DAPR_IMPORT_ERROR = None
except BaseException as exc:
    _DAPR_AVAILABLE = False
    _DAPR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dapr")
_ENV_REQUIRED = ('DAPR_URL',)


def is_dapr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DAPR_AVAILABLE


def dapr_memory_add(text: str, namespace: str = "dapr") -> str:
    """Store a note in the OKTIMAS memory layer under the Dapr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dapr_memory_search(query: str, namespace: str = "dapr", k: int = 3) -> list:
    """Search OKTIMAS memory for Dapr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dapr_get_info() -> dict:
    """Return Dapr integration info for discovery/registry."""
    info = {
        "name": "Dapr",
        "repo": "https://github.com/dapr/dapr",
        "license": "Apache-2.0",
        "package": "dapr",
        "available": _DAPR_AVAILABLE,
        "load_error": _DAPR_IMPORT_ERROR,
        "capabilities": [
            "is_dapr_available",
            "dapr_memory_add",
            "dapr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dapr_available",
    "dapr_memory_add",
    "dapr_memory_search",
    "dapr_get_info",
]

if _DAPR_AVAILABLE:
    _logger.info("Dapr integration loaded")
else:
    _logger.debug("Dapr not available - no-op bridge")

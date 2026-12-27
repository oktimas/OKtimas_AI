"""aisuite integration for OKTIMAS.

aisuite (MIT) [B45] — optional Python package bridge with OKTIMAS memory.
https://github.com/andrewyng/aisuite

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AISUITE_AVAILABLE = False
_AISUITE_IMPORT_ERROR = None
try:
    import aisuite  # type: ignore
    _AISUITE_AVAILABLE = True
    _AISUITE_IMPORT_ERROR = None
except Exception as exc:
    _AISUITE_AVAILABLE = False
    _AISUITE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aisuite")
_ENV_REQUIRED = ()


def is_aisuite_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AISUITE_AVAILABLE


def aisuite_memory_add(text: str, namespace: str = "aisuite") -> str:
    """Store a note in the OKTIMAS memory layer under the aisuite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aisuite_memory_search(query: str, namespace: str = "aisuite", k: int = 3) -> list:
    """Search OKTIMAS memory for aisuite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aisuite_get_info() -> dict:
    """Return aisuite integration info for discovery/registry."""
    info = {
        "name": "aisuite",
        "repo": "https://github.com/andrewyng/aisuite",
        "license": "MIT",
        "package": "aisuite",
        "available": _AISUITE_AVAILABLE,
        "load_error": _AISUITE_IMPORT_ERROR,
        "capabilities": [
            "is_aisuite_available",
            "aisuite_memory_add",
            "aisuite_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aisuite_available",
    "aisuite_memory_add",
    "aisuite_memory_search",
    "aisuite_get_info",
]

if _AISUITE_AVAILABLE:
    _logger.info("aisuite integration loaded")
else:
    _logger.debug("aisuite not available - no-op bridge")

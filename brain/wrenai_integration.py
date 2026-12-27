"""WrenAI integration for OKTIMAS.

WrenAI (Apache-2.0) [14] — optional Python package bridge with OKTIMAS memory.
https://github.com/Canner/WrenAI

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WRENAI_AVAILABLE = False
_WRENAI_IMPORT_ERROR = None
try:
    import wrenai  # type: ignore
    _WRENAI_AVAILABLE = True
    _WRENAI_IMPORT_ERROR = None
except BaseException as exc:
    _WRENAI_AVAILABLE = False
    _WRENAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.wrenai")
_ENV_REQUIRED = ('WRENAI_URL',)


def is_wrenai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WRENAI_AVAILABLE


def wrenai_memory_add(text: str, namespace: str = "wrenai") -> str:
    """Store a note in the OKTIMAS memory layer under the WrenAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wrenai_memory_search(query: str, namespace: str = "wrenai", k: int = 3) -> list:
    """Search OKTIMAS memory for WrenAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wrenai_get_info() -> dict:
    """Return WrenAI integration info for discovery/registry."""
    info = {
        "name": "WrenAI",
        "repo": "https://github.com/Canner/WrenAI",
        "license": "Apache-2.0",
        "package": "wrenai",
        "available": _WRENAI_AVAILABLE,
        "load_error": _WRENAI_IMPORT_ERROR,
        "capabilities": [
            "is_wrenai_available",
            "wrenai_memory_add",
            "wrenai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_wrenai_available",
    "wrenai_memory_add",
    "wrenai_memory_search",
    "wrenai_get_info",
]

if _WRENAI_AVAILABLE:
    _logger.info("WrenAI integration loaded")
else:
    _logger.debug("WrenAI not available - no-op bridge")

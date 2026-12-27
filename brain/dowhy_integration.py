"""DoWhy integration for OKTIMAS.

DoWhy (MIT) [B349] — optional Python package bridge with OKTIMAS memory.
https://github.com/py-why/dowhy

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DOWHY_AVAILABLE = False
_DOWHY_IMPORT_ERROR = None
try:
    import dowhy  # type: ignore
    _DOWHY_AVAILABLE = True
    _DOWHY_IMPORT_ERROR = None
except Exception as exc:
    _DOWHY_AVAILABLE = False
    _DOWHY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dowhy")
_ENV_REQUIRED = ()


def is_dowhy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DOWHY_AVAILABLE


def dowhy_memory_add(text: str, namespace: str = "dowhy") -> str:
    """Store a note in the OKTIMAS memory layer under the DoWhy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dowhy_memory_search(query: str, namespace: str = "dowhy", k: int = 3) -> list:
    """Search OKTIMAS memory for DoWhy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dowhy_get_info() -> dict:
    """Return DoWhy integration info for discovery/registry."""
    info = {
        "name": "DoWhy",
        "repo": "https://github.com/py-why/dowhy",
        "license": "MIT",
        "package": "dowhy",
        "available": _DOWHY_AVAILABLE,
        "load_error": _DOWHY_IMPORT_ERROR,
        "capabilities": [
            "is_dowhy_available",
            "dowhy_memory_add",
            "dowhy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dowhy_available",
    "dowhy_memory_add",
    "dowhy_memory_search",
    "dowhy_get_info",
]

if _DOWHY_AVAILABLE:
    _logger.info("DoWhy integration loaded")
else:
    _logger.debug("DoWhy not available - no-op bridge")

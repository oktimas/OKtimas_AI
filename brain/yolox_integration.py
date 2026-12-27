"""YOLOX integration for OKTIMAS.

YOLOX (Apache Software License) [895] — optional Python package bridge with OKTIMAS memory.
https://github.com/Megvii-BaseDetection/YOLOX

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_YOLOX_AVAILABLE = False
_YOLOX_IMPORT_ERROR = None
try:
    import yolox  # type: ignore
    _YOLOX_AVAILABLE = True
    _YOLOX_IMPORT_ERROR = None
except BaseException as exc:
    _YOLOX_AVAILABLE = False
    _YOLOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.yolox")
_ENV_REQUIRED = ()


def is_yolox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _YOLOX_AVAILABLE


def yolox_memory_add(text: str, namespace: str = "yolox") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLOX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolox_memory_search(query: str, namespace: str = "yolox", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLOX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolox_get_info() -> dict:
    """Return YOLOX integration info for discovery/registry."""
    info = {
        "name": "YOLOX",
        "repo": "https://github.com/Megvii-BaseDetection/YOLOX",
        "license": "Apache Software License",
        "package": "yolox",
        "available": _YOLOX_AVAILABLE,
        "load_error": _YOLOX_IMPORT_ERROR,
        "capabilities": [
            "is_yolox_available",
            "yolox_memory_add",
            "yolox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_yolox_available",
    "yolox_memory_add",
    "yolox_memory_search",
    "yolox_get_info",
]

if _YOLOX_AVAILABLE:
    _logger.info("YOLOX integration loaded")
else:
    _logger.debug("YOLOX not available - no-op bridge")

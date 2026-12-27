"""ultralytics/ultralytics integration for OKTIMAS.

ultralytics/ultralytics (AGPL-3.0) [1087] — optional Python package bridge with OKTIMAS memory.
https://github.com/ultralytics/ultralytics

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ULTRALYTICS_2_AVAILABLE = False
_ULTRALYTICS_2_IMPORT_ERROR = None
try:
    import ultralytics  # type: ignore
    _ULTRALYTICS_2_AVAILABLE = True
    _ULTRALYTICS_2_IMPORT_ERROR = None
except BaseException as exc:
    _ULTRALYTICS_2_AVAILABLE = False
    _ULTRALYTICS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ultralytics_2")
_ENV_REQUIRED = ()


def is_ultralytics_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ULTRALYTICS_2_AVAILABLE


def ultralytics_2_memory_add(text: str, namespace: str = "ultralytics_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ultralytics/ultralytics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ultralytics_2_memory_search(query: str, namespace: str = "ultralytics_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ultralytics/ultralytics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ultralytics_2_get_info() -> dict:
    """Return ultralytics/ultralytics integration info for discovery/registry."""
    info = {
        "name": "ultralytics/ultralytics",
        "repo": "https://github.com/ultralytics/ultralytics",
        "license": "AGPL-3.0",
        "package": "ultralytics",
        "available": _ULTRALYTICS_2_AVAILABLE,
        "load_error": _ULTRALYTICS_2_IMPORT_ERROR,
        "capabilities": [
            "is_ultralytics_2_available",
            "ultralytics_2_memory_add",
            "ultralytics_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ultralytics_2_available",
    "ultralytics_2_memory_add",
    "ultralytics_2_memory_search",
    "ultralytics_2_get_info",
]

if _ULTRALYTICS_2_AVAILABLE:
    _logger.info("ultralytics/ultralytics integration loaded")
else:
    _logger.debug("ultralytics/ultralytics not available - no-op bridge")

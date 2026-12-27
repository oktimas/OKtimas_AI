"""GTSAM integration for OKTIMAS.

Factor-graph SLAM library.
https://github.com/borglab/gtsam

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GTSAM_AVAILABLE = False
_GTSAM_IMPORT_ERROR = None
try:
    import gtsam  # type: ignore
    _GTSAM_AVAILABLE = True
    _GTSAM_IMPORT_ERROR = None
except Exception as exc:
    _GTSAM_AVAILABLE = False
    _GTSAM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gtsam")
_ENV_REQUIRED = ()


def is_gtsam_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GTSAM_AVAILABLE


def gtsam_memory_add(text: str, namespace: str = "gtsam") -> str:
    """Store a note in the OKTIMAS memory layer under the GTSAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gtsam_memory_search(query: str, namespace: str = "gtsam", k: int = 3) -> list:
    """Search OKTIMAS memory for GTSAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gtsam_get_info() -> dict:
    """Return GTSAM integration info for discovery/registry."""
    info = {
        "name": "GTSAM",
        "repo": "https://github.com/borglab/gtsam",
        "license": "BSD-3-Clause",
        "package": "gtsam",
        "available": _GTSAM_AVAILABLE,
        "load_error": _GTSAM_IMPORT_ERROR,
        "capabilities": [
            "is_gtsam_available",
            "gtsam_memory_add",
            "gtsam_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gtsam_available",
    "gtsam_memory_add",
    "gtsam_memory_search",
    "gtsam_get_info",
]

if _GTSAM_AVAILABLE:
    _logger.info("GTSAM integration loaded")
else:
    _logger.debug("GTSAM not available - no-op bridge")

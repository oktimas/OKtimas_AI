"""MMPose integration for OKTIMAS.

MMPose (Apache License 2.0) [901] — optional Python package bridge with OKTIMAS memory.
https://github.com/open-mmlab/mmpose

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MMPOSE_AVAILABLE = False
_MMPOSE_IMPORT_ERROR = None
try:
    import mmpose  # type: ignore
    _MMPOSE_AVAILABLE = True
    _MMPOSE_IMPORT_ERROR = None
except BaseException as exc:
    _MMPOSE_AVAILABLE = False
    _MMPOSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mmpose")
_ENV_REQUIRED = ()


def is_mmpose_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MMPOSE_AVAILABLE


def mmpose_memory_add(text: str, namespace: str = "mmpose") -> str:
    """Store a note in the OKTIMAS memory layer under the MMPose namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mmpose_memory_search(query: str, namespace: str = "mmpose", k: int = 3) -> list:
    """Search OKTIMAS memory for MMPose notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mmpose_get_info() -> dict:
    """Return MMPose integration info for discovery/registry."""
    info = {
        "name": "MMPose",
        "repo": "https://github.com/open-mmlab/mmpose",
        "license": "Apache License 2.0",
        "package": "mmpose",
        "available": _MMPOSE_AVAILABLE,
        "load_error": _MMPOSE_IMPORT_ERROR,
        "capabilities": [
            "is_mmpose_available",
            "mmpose_memory_add",
            "mmpose_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mmpose_available",
    "mmpose_memory_add",
    "mmpose_memory_search",
    "mmpose_get_info",
]

if _MMPOSE_AVAILABLE:
    _logger.info("MMPose integration loaded")
else:
    _logger.debug("MMPose not available - no-op bridge")

"""OpenCV integration for OKTIMAS.

OpenCV (Apache-2.0) [304] — optional Python package bridge with OKTIMAS memory.
https://github.com/opencv/opencv

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENCV_AVAILABLE = False
_OPENCV_IMPORT_ERROR = None
try:
    import cv2  # type: ignore
    _OPENCV_AVAILABLE = True
    _OPENCV_IMPORT_ERROR = None
except Exception as exc:
    _OPENCV_AVAILABLE = False
    _OPENCV_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opencv")
_ENV_REQUIRED = ()


def is_opencv_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENCV_AVAILABLE


def opencv_memory_add(text: str, namespace: str = "opencv") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCV namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencv_memory_search(query: str, namespace: str = "opencv", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCV notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencv_get_info() -> dict:
    """Return OpenCV integration info for discovery/registry."""
    info = {
        "name": "OpenCV",
        "repo": "https://github.com/opencv/opencv",
        "license": "Apache-2.0",
        "package": "opencv-python",
        "available": _OPENCV_AVAILABLE,
        "load_error": _OPENCV_IMPORT_ERROR,
        "capabilities": [
            "is_opencv_available",
            "opencv_memory_add",
            "opencv_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opencv_available",
    "opencv_memory_add",
    "opencv_memory_search",
    "opencv_get_info",
]

if _OPENCV_AVAILABLE:
    _logger.info("OpenCV integration loaded")
else:
    _logger.debug("OpenCV not available - no-op bridge")

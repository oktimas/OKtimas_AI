"""YOLOv5 integration for OKTIMAS.

YOLOv5 (GPL) [894] — optional Python package bridge with OKTIMAS memory.
https://github.com/ultralytics/yolov5

License: GPL. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_YOLOV5_AVAILABLE = False
_YOLOV5_IMPORT_ERROR = None
try:
    import yolov5  # type: ignore
    _YOLOV5_AVAILABLE = True
    _YOLOV5_IMPORT_ERROR = None
except BaseException as exc:
    _YOLOV5_AVAILABLE = False
    _YOLOV5_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.yolov5")
_ENV_REQUIRED = ()


def is_yolov5_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _YOLOV5_AVAILABLE


def yolov5_memory_add(text: str, namespace: str = "yolov5") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLOv5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolov5_memory_search(query: str, namespace: str = "yolov5", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLOv5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolov5_get_info() -> dict:
    """Return YOLOv5 integration info for discovery/registry."""
    info = {
        "name": "YOLOv5",
        "repo": "https://github.com/ultralytics/yolov5",
        "license": "GPL",
        "package": "yolov5",
        "available": _YOLOV5_AVAILABLE,
        "load_error": _YOLOV5_IMPORT_ERROR,
        "capabilities": [
            "is_yolov5_available",
            "yolov5_memory_add",
            "yolov5_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_yolov5_available",
    "yolov5_memory_add",
    "yolov5_memory_search",
    "yolov5_get_info",
]

if _YOLOV5_AVAILABLE:
    _logger.info("YOLOv5 integration loaded")
else:
    _logger.debug("YOLOv5 not available - no-op bridge")

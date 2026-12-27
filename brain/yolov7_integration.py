"""YOLOv7 integration for OKTIMAS.

YOLOv7 (unverified) [153] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WongKinYiu/yolov7

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YOLOV7_URL',)
_YOLOV7_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOLOV7_ENDPOINT = _val
        break
_YOLOV7_AVAILABLE = bool(_YOLOV7_ENDPOINT)
_YOLOV7_IMPORT_ERROR = None if _YOLOV7_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YOLOv7 adapter"
)


_logger = logging.getLogger("oktimas.yolov7")


def is_yolov7_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOLOV7_AVAILABLE


def yolov7_memory_add(text: str, namespace: str = "yolov7") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLOv7 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolov7_memory_search(query: str, namespace: str = "yolov7", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLOv7 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolov7_get_info() -> dict:
    """Return YOLOv7 integration info for discovery/registry."""
    return {
        "name": "YOLOv7",
        "repo": "https://github.com/WongKinYiu/yolov7",
        "license": "unverified",
        "kind": "adapter",
        "available": _YOLOV7_AVAILABLE,
        "load_error": _YOLOV7_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yolov7_available",
            "yolov7_memory_add",
            "yolov7_memory_search",
        ],
    }


__all__ = [
    "is_yolov7_available",
    "yolov7_memory_add",
    "yolov7_memory_search",
    "yolov7_get_info",
]

if _YOLOV7_AVAILABLE:
    _logger.info("YOLOv7 adapter configured")
else:
    _logger.debug("YOLOv7 adapter not configured")

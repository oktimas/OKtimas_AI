"""YOLOv10 integration for OKTIMAS.

YOLOv10 (unverified) [155] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THU-MIG/yolov10

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YOLOV10_URL',)
_YOLOV10_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOLOV10_ENDPOINT = _val
        break
_YOLOV10_AVAILABLE = bool(_YOLOV10_ENDPOINT)
_YOLOV10_IMPORT_ERROR = None if _YOLOV10_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YOLOv10 adapter"
)


_logger = logging.getLogger("oktimas.yolov10")


def is_yolov10_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOLOV10_AVAILABLE


def yolov10_memory_add(text: str, namespace: str = "yolov10") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLOv10 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolov10_memory_search(query: str, namespace: str = "yolov10", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLOv10 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolov10_get_info() -> dict:
    """Return YOLOv10 integration info for discovery/registry."""
    return {
        "name": "YOLOv10",
        "repo": "https://github.com/THU-MIG/yolov10",
        "license": "unverified",
        "kind": "adapter",
        "available": _YOLOV10_AVAILABLE,
        "load_error": _YOLOV10_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yolov10_available",
            "yolov10_memory_add",
            "yolov10_memory_search",
        ],
    }


__all__ = [
    "is_yolov10_available",
    "yolov10_memory_add",
    "yolov10_memory_search",
    "yolov10_get_info",
]

if _YOLOV10_AVAILABLE:
    _logger.info("YOLOv10 adapter configured")
else:
    _logger.debug("YOLOv10 adapter not configured")

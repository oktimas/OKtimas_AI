"""YOLOv9 integration for OKTIMAS.

YOLOv9 (unverified) [154] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WongKinYiu/yolov9

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YOLOV9_URL',)
_YOLOV9_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOLOV9_ENDPOINT = _val
        break
_YOLOV9_AVAILABLE = bool(_YOLOV9_ENDPOINT)
_YOLOV9_IMPORT_ERROR = None if _YOLOV9_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YOLOv9 adapter"
)


_logger = logging.getLogger("oktimas.yolov9")


def is_yolov9_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOLOV9_AVAILABLE


def yolov9_memory_add(text: str, namespace: str = "yolov9") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLOv9 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolov9_memory_search(query: str, namespace: str = "yolov9", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLOv9 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolov9_get_info() -> dict:
    """Return YOLOv9 integration info for discovery/registry."""
    return {
        "name": "YOLOv9",
        "repo": "https://github.com/WongKinYiu/yolov9",
        "license": "unverified",
        "kind": "adapter",
        "available": _YOLOV9_AVAILABLE,
        "load_error": _YOLOV9_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yolov9_available",
            "yolov9_memory_add",
            "yolov9_memory_search",
        ],
    }


__all__ = [
    "is_yolov9_available",
    "yolov9_memory_add",
    "yolov9_memory_search",
    "yolov9_get_info",
]

if _YOLOV9_AVAILABLE:
    _logger.info("YOLOv9 adapter configured")
else:
    _logger.debug("YOLOv9 adapter not configured")

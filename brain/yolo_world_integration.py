"""YOLO-World integration for OKTIMAS.

YOLO-World (unverified) [896] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AILab-CVC/YOLO-World

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_YOLO_WORLD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOLO_WORLD_ENDPOINT = _val
        break
_YOLO_WORLD_AVAILABLE = bool(_YOLO_WORLD_ENDPOINT)
_YOLO_WORLD_IMPORT_ERROR = None if _YOLO_WORLD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YOLO-World adapter"
)


_logger = logging.getLogger("oktimas.yolo_world")


def is_yolo_world_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOLO_WORLD_AVAILABLE


def yolo_world_memory_add(text: str, namespace: str = "yolo_world") -> str:
    """Store a note in the OKTIMAS memory layer under the YOLO-World namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yolo_world_memory_search(query: str, namespace: str = "yolo_world", k: int = 3) -> list:
    """Search OKTIMAS memory for YOLO-World notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yolo_world_get_info() -> dict:
    """Return YOLO-World integration info for discovery/registry."""
    return {
        "name": "YOLO-World",
        "repo": "https://github.com/AILab-CVC/YOLO-World",
        "license": "unverified",
        "kind": "adapter",
        "available": _YOLO_WORLD_AVAILABLE,
        "load_error": _YOLO_WORLD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yolo_world_available",
            "yolo_world_memory_add",
            "yolo_world_memory_search",
        ],
    }


__all__ = [
    "is_yolo_world_available",
    "yolo_world_memory_add",
    "yolo_world_memory_search",
    "yolo_world_get_info",
]

if _YOLO_WORLD_AVAILABLE:
    _logger.info("YOLO-World adapter configured")
else:
    _logger.debug("YOLO-World adapter not configured")

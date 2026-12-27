"""canvas-lms integration for OKTIMAS.

canvas-lms (unverified) [1351] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/instructure/canvas-lms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CANVAS_LMS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CANVAS_LMS_2_ENDPOINT = _val
        break
_CANVAS_LMS_2_AVAILABLE = bool(_CANVAS_LMS_2_ENDPOINT)
_CANVAS_LMS_2_IMPORT_ERROR = None if _CANVAS_LMS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the canvas-lms adapter"
)


_logger = logging.getLogger("oktimas.canvas_lms_2")


def is_canvas_lms_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CANVAS_LMS_2_AVAILABLE


def canvas_lms_2_memory_add(text: str, namespace: str = "canvas_lms_2") -> str:
    """Store a note in the OKTIMAS memory layer under the canvas-lms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def canvas_lms_2_memory_search(query: str, namespace: str = "canvas_lms_2", k: int = 3) -> list:
    """Search OKTIMAS memory for canvas-lms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def canvas_lms_2_get_info() -> dict:
    """Return canvas-lms integration info for discovery/registry."""
    return {
        "name": "canvas-lms",
        "repo": "https://github.com/instructure/canvas-lms",
        "license": "unverified",
        "kind": "adapter",
        "available": _CANVAS_LMS_2_AVAILABLE,
        "load_error": _CANVAS_LMS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_canvas_lms_2_available",
            "canvas_lms_2_memory_add",
            "canvas_lms_2_memory_search",
        ],
    }


__all__ = [
    "is_canvas_lms_2_available",
    "canvas_lms_2_memory_add",
    "canvas_lms_2_memory_search",
    "canvas_lms_2_get_info",
]

if _CANVAS_LMS_2_AVAILABLE:
    _logger.info("canvas-lms adapter configured")
else:
    _logger.debug("canvas-lms adapter not configured")

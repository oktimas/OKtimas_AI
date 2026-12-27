"""Canvas LMS integration for OKTIMAS.

Canvas LMS (AGPL-3.0) [323] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/instructure/canvas-lms

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CANVAS_BASE_URL',)
_CANVAS_LMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CANVAS_LMS_ENDPOINT = _val
        break
_CANVAS_LMS_AVAILABLE = bool(_CANVAS_LMS_ENDPOINT)
_CANVAS_LMS_IMPORT_ERROR = None if _CANVAS_LMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Canvas LMS adapter"
)


_logger = logging.getLogger("oktimas.canvas_lms")


def is_canvas_lms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CANVAS_LMS_AVAILABLE


def canvas_lms_memory_add(text: str, namespace: str = "canvas_lms") -> str:
    """Store a note in the OKTIMAS memory layer under the Canvas LMS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def canvas_lms_memory_search(query: str, namespace: str = "canvas_lms", k: int = 3) -> list:
    """Search OKTIMAS memory for Canvas LMS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def canvas_lms_get_info() -> dict:
    """Return Canvas LMS integration info for discovery/registry."""
    return {
        "name": "Canvas LMS",
        "repo": "https://github.com/instructure/canvas-lms",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _CANVAS_LMS_AVAILABLE,
        "load_error": _CANVAS_LMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_canvas_lms_available",
            "canvas_lms_memory_add",
            "canvas_lms_memory_search",
        ],
    }


__all__ = [
    "is_canvas_lms_available",
    "canvas_lms_memory_add",
    "canvas_lms_memory_search",
    "canvas_lms_get_info",
]

if _CANVAS_LMS_AVAILABLE:
    _logger.info("Canvas LMS adapter configured")
else:
    _logger.debug("Canvas LMS adapter not configured")

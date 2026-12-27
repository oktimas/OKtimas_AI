"""opencv_contrib integration for OKTIMAS.

opencv_contrib (unverified) [171] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencv/opencv_contrib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCV_CONTRIB_URL',)
_OPENCV_CONTRIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCV_CONTRIB_ENDPOINT = _val
        break
_OPENCV_CONTRIB_AVAILABLE = bool(_OPENCV_CONTRIB_ENDPOINT)
_OPENCV_CONTRIB_IMPORT_ERROR = None if _OPENCV_CONTRIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencv_contrib adapter"
)


_logger = logging.getLogger("oktimas.opencv_contrib")


def is_opencv_contrib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCV_CONTRIB_AVAILABLE


def opencv_contrib_memory_add(text: str, namespace: str = "opencv_contrib") -> str:
    """Store a note in the OKTIMAS memory layer under the opencv_contrib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencv_contrib_memory_search(query: str, namespace: str = "opencv_contrib", k: int = 3) -> list:
    """Search OKTIMAS memory for opencv_contrib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencv_contrib_get_info() -> dict:
    """Return opencv_contrib integration info for discovery/registry."""
    return {
        "name": "opencv_contrib",
        "repo": "https://github.com/opencv/opencv_contrib",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCV_CONTRIB_AVAILABLE,
        "load_error": _OPENCV_CONTRIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencv_contrib_available",
            "opencv_contrib_memory_add",
            "opencv_contrib_memory_search",
        ],
    }


__all__ = [
    "is_opencv_contrib_available",
    "opencv_contrib_memory_add",
    "opencv_contrib_memory_search",
    "opencv_contrib_get_info",
]

if _OPENCV_CONTRIB_AVAILABLE:
    _logger.info("opencv_contrib adapter configured")
else:
    _logger.debug("opencv_contrib adapter not configured")

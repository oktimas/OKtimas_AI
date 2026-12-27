"""MMDetection integration for OKTIMAS.

MMDetection (unverified) [899] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-mmlab/mmdetection

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MMDETECTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MMDETECTION_ENDPOINT = _val
        break
_MMDETECTION_AVAILABLE = bool(_MMDETECTION_ENDPOINT)
_MMDETECTION_IMPORT_ERROR = None if _MMDETECTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MMDetection adapter"
)


_logger = logging.getLogger("oktimas.mmdetection")


def is_mmdetection_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MMDETECTION_AVAILABLE


def mmdetection_memory_add(text: str, namespace: str = "mmdetection") -> str:
    """Store a note in the OKTIMAS memory layer under the MMDetection namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mmdetection_memory_search(query: str, namespace: str = "mmdetection", k: int = 3) -> list:
    """Search OKTIMAS memory for MMDetection notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mmdetection_get_info() -> dict:
    """Return MMDetection integration info for discovery/registry."""
    return {
        "name": "MMDetection",
        "repo": "https://github.com/open-mmlab/mmdetection",
        "license": "unverified",
        "kind": "adapter",
        "available": _MMDETECTION_AVAILABLE,
        "load_error": _MMDETECTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mmdetection_available",
            "mmdetection_memory_add",
            "mmdetection_memory_search",
        ],
    }


__all__ = [
    "is_mmdetection_available",
    "mmdetection_memory_add",
    "mmdetection_memory_search",
    "mmdetection_get_info",
]

if _MMDETECTION_AVAILABLE:
    _logger.info("MMDetection adapter configured")
else:
    _logger.debug("MMDetection adapter not configured")

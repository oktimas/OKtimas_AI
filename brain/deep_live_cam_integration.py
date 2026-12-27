"""Deep-Live-Cam integration for OKTIMAS.

Deep-Live-Cam (unverified) [585] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hacksider/Deep-Live-Cam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEP_LIVE_CAM_URL',)
_DEEP_LIVE_CAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEP_LIVE_CAM_ENDPOINT = _val
        break
_DEEP_LIVE_CAM_AVAILABLE = bool(_DEEP_LIVE_CAM_ENDPOINT)
_DEEP_LIVE_CAM_IMPORT_ERROR = None if _DEEP_LIVE_CAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deep-Live-Cam adapter"
)


_logger = logging.getLogger("oktimas.deep_live_cam")


def is_deep_live_cam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEP_LIVE_CAM_AVAILABLE


def deep_live_cam_memory_add(text: str, namespace: str = "deep_live_cam") -> str:
    """Store a note in the OKTIMAS memory layer under the Deep-Live-Cam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deep_live_cam_memory_search(query: str, namespace: str = "deep_live_cam", k: int = 3) -> list:
    """Search OKTIMAS memory for Deep-Live-Cam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deep_live_cam_get_info() -> dict:
    """Return Deep-Live-Cam integration info for discovery/registry."""
    return {
        "name": "Deep-Live-Cam",
        "repo": "https://github.com/hacksider/Deep-Live-Cam",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEP_LIVE_CAM_AVAILABLE,
        "load_error": _DEEP_LIVE_CAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deep_live_cam_available",
            "deep_live_cam_memory_add",
            "deep_live_cam_memory_search",
        ],
    }


__all__ = [
    "is_deep_live_cam_available",
    "deep_live_cam_memory_add",
    "deep_live_cam_memory_search",
    "deep_live_cam_get_info",
]

if _DEEP_LIVE_CAM_AVAILABLE:
    _logger.info("Deep-Live-Cam adapter configured")
else:
    _logger.debug("Deep-Live-Cam adapter not configured")

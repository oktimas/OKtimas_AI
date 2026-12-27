"""video-shotcraft integration for OKTIMAS.

video-shotcraft (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vincentwei1021/video-shotcraft

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEO_SHOTCRAFT_URL',)
_VIDEO_SHOTCRAFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_SHOTCRAFT_ENDPOINT = _val
        break
_VIDEO_SHOTCRAFT_AVAILABLE = bool(_VIDEO_SHOTCRAFT_ENDPOINT)
_VIDEO_SHOTCRAFT_IMPORT_ERROR = None if _VIDEO_SHOTCRAFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the video-shotcraft adapter"
)


_logger = logging.getLogger("oktimas.video_shotcraft")


def is_video_shotcraft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_SHOTCRAFT_AVAILABLE


def video_shotcraft_memory_add(text: str, namespace: str = "video_shotcraft") -> str:
    """Store a note in the OKTIMAS memory layer under the video-shotcraft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_shotcraft_memory_search(query: str, namespace: str = "video_shotcraft", k: int = 3) -> list:
    """Search OKTIMAS memory for video-shotcraft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_shotcraft_get_info() -> dict:
    """Return video-shotcraft integration info for discovery/registry."""
    return {
        "name": "video-shotcraft",
        "repo": "https://github.com/vincentwei1021/video-shotcraft",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_SHOTCRAFT_AVAILABLE,
        "load_error": _VIDEO_SHOTCRAFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_shotcraft_available",
            "video_shotcraft_memory_add",
            "video_shotcraft_memory_search",
        ],
    }


__all__ = [
    "is_video_shotcraft_available",
    "video_shotcraft_memory_add",
    "video_shotcraft_memory_search",
    "video_shotcraft_get_info",
]

if _VIDEO_SHOTCRAFT_AVAILABLE:
    _logger.info("video-shotcraft adapter configured")
else:
    _logger.debug("video-shotcraft adapter not configured")

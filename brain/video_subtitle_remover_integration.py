"""video-subtitle-remover integration for OKTIMAS.

video-subtitle-remover (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/YaoFANGUK/video-subtitle-remover

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEO_SUBTITLE_REMOVER_URL',)
_VIDEO_SUBTITLE_REMOVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_SUBTITLE_REMOVER_ENDPOINT = _val
        break
_VIDEO_SUBTITLE_REMOVER_AVAILABLE = bool(_VIDEO_SUBTITLE_REMOVER_ENDPOINT)
_VIDEO_SUBTITLE_REMOVER_IMPORT_ERROR = None if _VIDEO_SUBTITLE_REMOVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the video-subtitle-remover adapter"
)


_logger = logging.getLogger("oktimas.video_subtitle_remover")


def is_video_subtitle_remover_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_SUBTITLE_REMOVER_AVAILABLE


def video_subtitle_remover_memory_add(text: str, namespace: str = "video_subtitle_remover") -> str:
    """Store a note in the OKTIMAS memory layer under the video-subtitle-remover namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_subtitle_remover_memory_search(query: str, namespace: str = "video_subtitle_remover", k: int = 3) -> list:
    """Search OKTIMAS memory for video-subtitle-remover notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_subtitle_remover_get_info() -> dict:
    """Return video-subtitle-remover integration info for discovery/registry."""
    return {
        "name": "video-subtitle-remover",
        "repo": "https://github.com/YaoFANGUK/video-subtitle-remover",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_SUBTITLE_REMOVER_AVAILABLE,
        "load_error": _VIDEO_SUBTITLE_REMOVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_subtitle_remover_available",
            "video_subtitle_remover_memory_add",
            "video_subtitle_remover_memory_search",
        ],
    }


__all__ = [
    "is_video_subtitle_remover_available",
    "video_subtitle_remover_memory_add",
    "video_subtitle_remover_memory_search",
    "video_subtitle_remover_get_info",
]

if _VIDEO_SUBTITLE_REMOVER_AVAILABLE:
    _logger.info("video-subtitle-remover adapter configured")
else:
    _logger.debug("video-subtitle-remover adapter not configured")

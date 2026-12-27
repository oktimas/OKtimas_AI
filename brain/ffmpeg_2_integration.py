"""FFmpeg/FFmpeg integration for OKTIMAS.

FFmpeg/FFmpeg (unverified) [1081] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FFmpeg/FFmpeg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FFMPEG_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FFMPEG_2_ENDPOINT = _val
        break
_FFMPEG_2_AVAILABLE = bool(_FFMPEG_2_ENDPOINT)
_FFMPEG_2_IMPORT_ERROR = None if _FFMPEG_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FFmpeg/FFmpeg adapter"
)


_logger = logging.getLogger("oktimas.ffmpeg_2")


def is_ffmpeg_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FFMPEG_2_AVAILABLE


def ffmpeg_2_memory_add(text: str, namespace: str = "ffmpeg_2") -> str:
    """Store a note in the OKTIMAS memory layer under the FFmpeg/FFmpeg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ffmpeg_2_memory_search(query: str, namespace: str = "ffmpeg_2", k: int = 3) -> list:
    """Search OKTIMAS memory for FFmpeg/FFmpeg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ffmpeg_2_get_info() -> dict:
    """Return FFmpeg/FFmpeg integration info for discovery/registry."""
    return {
        "name": "FFmpeg/FFmpeg",
        "repo": "https://github.com/FFmpeg/FFmpeg",
        "license": "unverified",
        "kind": "adapter",
        "available": _FFMPEG_2_AVAILABLE,
        "load_error": _FFMPEG_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ffmpeg_2_available",
            "ffmpeg_2_memory_add",
            "ffmpeg_2_memory_search",
        ],
    }


__all__ = [
    "is_ffmpeg_2_available",
    "ffmpeg_2_memory_add",
    "ffmpeg_2_memory_search",
    "ffmpeg_2_get_info",
]

if _FFMPEG_2_AVAILABLE:
    _logger.info("FFmpeg/FFmpeg adapter configured")
else:
    _logger.debug("FFmpeg/FFmpeg adapter not configured")

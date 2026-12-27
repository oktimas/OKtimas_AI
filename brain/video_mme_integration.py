"""Video-MME integration for OKTIMAS.

Video-MME (unverified) [92] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MME-Benchmarks/Video-MME

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEO_MME_URL',)
_VIDEO_MME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_MME_ENDPOINT = _val
        break
_VIDEO_MME_AVAILABLE = bool(_VIDEO_MME_ENDPOINT)
_VIDEO_MME_IMPORT_ERROR = None if _VIDEO_MME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Video-MME adapter"
)


_logger = logging.getLogger("oktimas.video_mme")


def is_video_mme_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_MME_AVAILABLE


def video_mme_memory_add(text: str, namespace: str = "video_mme") -> str:
    """Store a note in the OKTIMAS memory layer under the Video-MME namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_mme_memory_search(query: str, namespace: str = "video_mme", k: int = 3) -> list:
    """Search OKTIMAS memory for Video-MME notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_mme_get_info() -> dict:
    """Return Video-MME integration info for discovery/registry."""
    return {
        "name": "Video-MME",
        "repo": "https://github.com/MME-Benchmarks/Video-MME",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_MME_AVAILABLE,
        "load_error": _VIDEO_MME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_mme_available",
            "video_mme_memory_add",
            "video_mme_memory_search",
        ],
    }


__all__ = [
    "is_video_mme_available",
    "video_mme_memory_add",
    "video_mme_memory_search",
    "video_mme_get_info",
]

if _VIDEO_MME_AVAILABLE:
    _logger.info("Video-MME adapter configured")
else:
    _logger.debug("Video-MME adapter not configured")

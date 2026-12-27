"""PKU-YuanGroup/Video-LLaVA integration for OKTIMAS.

PKU-YuanGroup/Video-LLaVA (unverified) [1092] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PKU-YuanGroup/Video-LLaVA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VIDEO_LLAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_LLAVA_ENDPOINT = _val
        break
_VIDEO_LLAVA_AVAILABLE = bool(_VIDEO_LLAVA_ENDPOINT)
_VIDEO_LLAVA_IMPORT_ERROR = None if _VIDEO_LLAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PKU-YuanGroup/Video-LLaVA adapter"
)


_logger = logging.getLogger("oktimas.video_llava")


def is_video_llava_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_LLAVA_AVAILABLE


def video_llava_memory_add(text: str, namespace: str = "video_llava") -> str:
    """Store a note in the OKTIMAS memory layer under the PKU-YuanGroup/Video-LLaVA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_llava_memory_search(query: str, namespace: str = "video_llava", k: int = 3) -> list:
    """Search OKTIMAS memory for PKU-YuanGroup/Video-LLaVA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_llava_get_info() -> dict:
    """Return PKU-YuanGroup/Video-LLaVA integration info for discovery/registry."""
    return {
        "name": "PKU-YuanGroup/Video-LLaVA",
        "repo": "https://github.com/PKU-YuanGroup/Video-LLaVA",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_LLAVA_AVAILABLE,
        "load_error": _VIDEO_LLAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_llava_available",
            "video_llava_memory_add",
            "video_llava_memory_search",
        ],
    }


__all__ = [
    "is_video_llava_available",
    "video_llava_memory_add",
    "video_llava_memory_search",
    "video_llava_get_info",
]

if _VIDEO_LLAVA_AVAILABLE:
    _logger.info("PKU-YuanGroup/Video-LLaVA adapter configured")
else:
    _logger.debug("PKU-YuanGroup/Video-LLaVA adapter not configured")

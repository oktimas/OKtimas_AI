"""Video-ChatGPT integration for OKTIMAS.

Video-ChatGPT (unverified) [87] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mbzuai-oryx/Video-ChatGPT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEO_CHATGPT_URL',)
_VIDEO_CHATGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_CHATGPT_ENDPOINT = _val
        break
_VIDEO_CHATGPT_AVAILABLE = bool(_VIDEO_CHATGPT_ENDPOINT)
_VIDEO_CHATGPT_IMPORT_ERROR = None if _VIDEO_CHATGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Video-ChatGPT adapter"
)


_logger = logging.getLogger("oktimas.video_chatgpt")


def is_video_chatgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_CHATGPT_AVAILABLE


def video_chatgpt_memory_add(text: str, namespace: str = "video_chatgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the Video-ChatGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_chatgpt_memory_search(query: str, namespace: str = "video_chatgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for Video-ChatGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_chatgpt_get_info() -> dict:
    """Return Video-ChatGPT integration info for discovery/registry."""
    return {
        "name": "Video-ChatGPT",
        "repo": "https://github.com/mbzuai-oryx/Video-ChatGPT",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_CHATGPT_AVAILABLE,
        "load_error": _VIDEO_CHATGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_chatgpt_available",
            "video_chatgpt_memory_add",
            "video_chatgpt_memory_search",
        ],
    }


__all__ = [
    "is_video_chatgpt_available",
    "video_chatgpt_memory_add",
    "video_chatgpt_memory_search",
    "video_chatgpt_get_info",
]

if _VIDEO_CHATGPT_AVAILABLE:
    _logger.info("Video-ChatGPT adapter configured")
else:
    _logger.debug("Video-ChatGPT adapter not configured")

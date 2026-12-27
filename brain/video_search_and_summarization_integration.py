"""NVIDIA-AI-Blueprints/video-search-and-summarization integration for OKTIMAS.

NVIDIA-AI-Blueprints/video-search-and-summarization (unverified) [1096] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-AI-Blueprints/video-search-and-summarization

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VIDEO_SEARCH_AND_SUMMARIZATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEO_SEARCH_AND_SUMMARIZATION_ENDPOINT = _val
        break
_VIDEO_SEARCH_AND_SUMMARIZATION_AVAILABLE = bool(_VIDEO_SEARCH_AND_SUMMARIZATION_ENDPOINT)
_VIDEO_SEARCH_AND_SUMMARIZATION_IMPORT_ERROR = None if _VIDEO_SEARCH_AND_SUMMARIZATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA-AI-Blueprints/video-search-and-summarization adapter"
)


_logger = logging.getLogger("oktimas.video_search_and_summarization")


def is_video_search_and_summarization_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEO_SEARCH_AND_SUMMARIZATION_AVAILABLE


def video_search_and_summarization_memory_add(text: str, namespace: str = "video_search_and_summarization") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA-AI-Blueprints/video-search-and-summarization namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def video_search_and_summarization_memory_search(query: str, namespace: str = "video_search_and_summarization", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA-AI-Blueprints/video-search-and-summarization notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def video_search_and_summarization_get_info() -> dict:
    """Return NVIDIA-AI-Blueprints/video-search-and-summarization integration info for discovery/registry."""
    return {
        "name": "NVIDIA-AI-Blueprints/video-search-and-summarization",
        "repo": "https://github.com/NVIDIA-AI-Blueprints/video-search-and-summarization",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEO_SEARCH_AND_SUMMARIZATION_AVAILABLE,
        "load_error": _VIDEO_SEARCH_AND_SUMMARIZATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_video_search_and_summarization_available",
            "video_search_and_summarization_memory_add",
            "video_search_and_summarization_memory_search",
        ],
    }


__all__ = [
    "is_video_search_and_summarization_available",
    "video_search_and_summarization_memory_add",
    "video_search_and_summarization_memory_search",
    "video_search_and_summarization_get_info",
]

if _VIDEO_SEARCH_AND_SUMMARIZATION_AVAILABLE:
    _logger.info("NVIDIA-AI-Blueprints/video-search-and-summarization adapter configured")
else:
    _logger.debug("NVIDIA-AI-Blueprints/video-search-and-summarization adapter not configured")

"""html-video integration for OKTIMAS.

html-video (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nexu-io/html-video

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HTML_VIDEO_URL',)
_HTML_VIDEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HTML_VIDEO_ENDPOINT = _val
        break
_HTML_VIDEO_AVAILABLE = bool(_HTML_VIDEO_ENDPOINT)
_HTML_VIDEO_IMPORT_ERROR = None if _HTML_VIDEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the html-video adapter"
)


_logger = logging.getLogger("oktimas.html_video")


def is_html_video_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HTML_VIDEO_AVAILABLE


def html_video_memory_add(text: str, namespace: str = "html_video") -> str:
    """Store a note in the OKTIMAS memory layer under the html-video namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def html_video_memory_search(query: str, namespace: str = "html_video", k: int = 3) -> list:
    """Search OKTIMAS memory for html-video notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def html_video_get_info() -> dict:
    """Return html-video integration info for discovery/registry."""
    return {
        "name": "html-video",
        "repo": "https://github.com/nexu-io/html-video",
        "license": "unverified",
        "kind": "adapter",
        "available": _HTML_VIDEO_AVAILABLE,
        "load_error": _HTML_VIDEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_html_video_available",
            "html_video_memory_add",
            "html_video_memory_search",
        ],
    }


__all__ = [
    "is_html_video_available",
    "html_video_memory_add",
    "html_video_memory_search",
    "html_video_get_info",
]

if _HTML_VIDEO_AVAILABLE:
    _logger.info("html-video adapter configured")
else:
    _logger.debug("html-video adapter not configured")

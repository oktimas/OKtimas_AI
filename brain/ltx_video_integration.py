"""Lightricks/LTX-Video integration for OKTIMAS.

Lightricks/LTX-Video (Apache-2.0) [1633] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Lightricks/LTX-Video

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LTX_VIDEO_URL',)
_LTX_VIDEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LTX_VIDEO_ENDPOINT = _val
        break
_LTX_VIDEO_AVAILABLE = bool(_LTX_VIDEO_ENDPOINT)
_LTX_VIDEO_IMPORT_ERROR = None if _LTX_VIDEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lightricks/LTX-Video adapter"
)


_logger = logging.getLogger("oktimas.ltx_video")


def is_ltx_video_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LTX_VIDEO_AVAILABLE


def ltx_video_memory_add(text: str, namespace: str = "ltx_video") -> str:
    """Store a note in the OKTIMAS memory layer under the Lightricks/LTX-Video namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ltx_video_memory_search(query: str, namespace: str = "ltx_video", k: int = 3) -> list:
    """Search OKTIMAS memory for Lightricks/LTX-Video notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ltx_video_get_info() -> dict:
    """Return Lightricks/LTX-Video integration info for discovery/registry."""
    return {
        "name": "Lightricks/LTX-Video",
        "repo": "https://github.com/Lightricks/LTX-Video",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LTX_VIDEO_AVAILABLE,
        "load_error": _LTX_VIDEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ltx_video_available",
            "ltx_video_memory_add",
            "ltx_video_memory_search",
        ],
    }


__all__ = [
    "is_ltx_video_available",
    "ltx_video_memory_add",
    "ltx_video_memory_search",
    "ltx_video_get_info",
]

if _LTX_VIDEO_AVAILABLE:
    _logger.info("Lightricks/LTX-Video adapter configured")
else:
    _logger.debug("Lightricks/LTX-Video adapter not configured")

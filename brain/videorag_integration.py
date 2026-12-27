"""VideoRAG integration for OKTIMAS.

VideoRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkuds/videorag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEORAG_URL',)
_VIDEORAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEORAG_ENDPOINT = _val
        break
_VIDEORAG_AVAILABLE = bool(_VIDEORAG_ENDPOINT)
_VIDEORAG_IMPORT_ERROR = None if _VIDEORAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VideoRAG adapter"
)


_logger = logging.getLogger("oktimas.videorag")


def is_videorag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEORAG_AVAILABLE


def videorag_memory_add(text: str, namespace: str = "videorag") -> str:
    """Store a note in the OKTIMAS memory layer under the VideoRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def videorag_memory_search(query: str, namespace: str = "videorag", k: int = 3) -> list:
    """Search OKTIMAS memory for VideoRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def videorag_get_info() -> dict:
    """Return VideoRAG integration info for discovery/registry."""
    return {
        "name": "VideoRAG",
        "repo": "https://github.com/hkuds/videorag",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEORAG_AVAILABLE,
        "load_error": _VIDEORAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_videorag_available",
            "videorag_memory_add",
            "videorag_memory_search",
        ],
    }


__all__ = [
    "is_videorag_available",
    "videorag_memory_add",
    "videorag_memory_search",
    "videorag_get_info",
]

if _VIDEORAG_AVAILABLE:
    _logger.info("VideoRAG adapter configured")
else:
    _logger.debug("VideoRAG adapter not configured")

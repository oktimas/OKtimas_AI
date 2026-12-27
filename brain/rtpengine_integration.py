"""rtpengine integration for OKTIMAS.

rtpengine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sipwise/rtpengine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RTPENGINE_URL',)
_RTPENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RTPENGINE_ENDPOINT = _val
        break
_RTPENGINE_AVAILABLE = bool(_RTPENGINE_ENDPOINT)
_RTPENGINE_IMPORT_ERROR = None if _RTPENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rtpengine adapter"
)


_logger = logging.getLogger("oktimas.rtpengine")


def is_rtpengine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RTPENGINE_AVAILABLE


def rtpengine_memory_add(text: str, namespace: str = "rtpengine") -> str:
    """Store a note in the OKTIMAS memory layer under the rtpengine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtpengine_memory_search(query: str, namespace: str = "rtpengine", k: int = 3) -> list:
    """Search OKTIMAS memory for rtpengine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtpengine_get_info() -> dict:
    """Return rtpengine integration info for discovery/registry."""
    return {
        "name": "rtpengine",
        "repo": "https://github.com/sipwise/rtpengine",
        "license": "unverified",
        "kind": "adapter",
        "available": _RTPENGINE_AVAILABLE,
        "load_error": _RTPENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rtpengine_available",
            "rtpengine_memory_add",
            "rtpengine_memory_search",
        ],
    }


__all__ = [
    "is_rtpengine_available",
    "rtpengine_memory_add",
    "rtpengine_memory_search",
    "rtpengine_get_info",
]

if _RTPENGINE_AVAILABLE:
    _logger.info("rtpengine adapter configured")
else:
    _logger.debug("rtpengine adapter not configured")

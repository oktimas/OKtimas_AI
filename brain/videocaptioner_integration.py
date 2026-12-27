"""VideoCaptioner integration for OKTIMAS.

VideoCaptioner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WEIFENG2333/VideoCaptioner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDEOCAPTIONER_URL',)
_VIDEOCAPTIONER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEOCAPTIONER_ENDPOINT = _val
        break
_VIDEOCAPTIONER_AVAILABLE = bool(_VIDEOCAPTIONER_ENDPOINT)
_VIDEOCAPTIONER_IMPORT_ERROR = None if _VIDEOCAPTIONER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VideoCaptioner adapter"
)


_logger = logging.getLogger("oktimas.videocaptioner")


def is_videocaptioner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEOCAPTIONER_AVAILABLE


def videocaptioner_memory_add(text: str, namespace: str = "videocaptioner") -> str:
    """Store a note in the OKTIMAS memory layer under the VideoCaptioner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def videocaptioner_memory_search(query: str, namespace: str = "videocaptioner", k: int = 3) -> list:
    """Search OKTIMAS memory for VideoCaptioner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def videocaptioner_get_info() -> dict:
    """Return VideoCaptioner integration info for discovery/registry."""
    return {
        "name": "VideoCaptioner",
        "repo": "https://github.com/WEIFENG2333/VideoCaptioner",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEOCAPTIONER_AVAILABLE,
        "load_error": _VIDEOCAPTIONER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_videocaptioner_available",
            "videocaptioner_memory_add",
            "videocaptioner_memory_search",
        ],
    }


__all__ = [
    "is_videocaptioner_available",
    "videocaptioner_memory_add",
    "videocaptioner_memory_search",
    "videocaptioner_get_info",
]

if _VIDEOCAPTIONER_AVAILABLE:
    _logger.info("VideoCaptioner adapter configured")
else:
    _logger.debug("VideoCaptioner adapter not configured")

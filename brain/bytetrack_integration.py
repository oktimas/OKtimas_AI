"""ByteTrack integration for OKTIMAS.

ByteTrack (unverified) [139] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FoundationVision/ByteTrack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BYTETRACK_URL',)
_BYTETRACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BYTETRACK_ENDPOINT = _val
        break
_BYTETRACK_AVAILABLE = bool(_BYTETRACK_ENDPOINT)
_BYTETRACK_IMPORT_ERROR = None if _BYTETRACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ByteTrack adapter"
)


_logger = logging.getLogger("oktimas.bytetrack")


def is_bytetrack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BYTETRACK_AVAILABLE


def bytetrack_memory_add(text: str, namespace: str = "bytetrack") -> str:
    """Store a note in the OKTIMAS memory layer under the ByteTrack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bytetrack_memory_search(query: str, namespace: str = "bytetrack", k: int = 3) -> list:
    """Search OKTIMAS memory for ByteTrack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bytetrack_get_info() -> dict:
    """Return ByteTrack integration info for discovery/registry."""
    return {
        "name": "ByteTrack",
        "repo": "https://github.com/FoundationVision/ByteTrack",
        "license": "unverified",
        "kind": "adapter",
        "available": _BYTETRACK_AVAILABLE,
        "load_error": _BYTETRACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bytetrack_available",
            "bytetrack_memory_add",
            "bytetrack_memory_search",
        ],
    }


__all__ = [
    "is_bytetrack_available",
    "bytetrack_memory_add",
    "bytetrack_memory_search",
    "bytetrack_get_info",
]

if _BYTETRACK_AVAILABLE:
    _logger.info("ByteTrack adapter configured")
else:
    _logger.debug("ByteTrack adapter not configured")

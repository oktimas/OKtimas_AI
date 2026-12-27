"""MediaMTX integration for OKTIMAS.

MediaMTX (unverified) [125] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bluenviron/mediamtx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDIAMTX_URL',)
_MEDIAMTX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDIAMTX_ENDPOINT = _val
        break
_MEDIAMTX_AVAILABLE = bool(_MEDIAMTX_ENDPOINT)
_MEDIAMTX_IMPORT_ERROR = None if _MEDIAMTX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MediaMTX adapter"
)


_logger = logging.getLogger("oktimas.mediamtx")


def is_mediamtx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDIAMTX_AVAILABLE


def mediamtx_memory_add(text: str, namespace: str = "mediamtx") -> str:
    """Store a note in the OKTIMAS memory layer under the MediaMTX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mediamtx_memory_search(query: str, namespace: str = "mediamtx", k: int = 3) -> list:
    """Search OKTIMAS memory for MediaMTX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mediamtx_get_info() -> dict:
    """Return MediaMTX integration info for discovery/registry."""
    return {
        "name": "MediaMTX",
        "repo": "https://github.com/bluenviron/mediamtx",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDIAMTX_AVAILABLE,
        "load_error": _MEDIAMTX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mediamtx_available",
            "mediamtx_memory_add",
            "mediamtx_memory_search",
        ],
    }


__all__ = [
    "is_mediamtx_available",
    "mediamtx_memory_add",
    "mediamtx_memory_search",
    "mediamtx_get_info",
]

if _MEDIAMTX_AVAILABLE:
    _logger.info("MediaMTX adapter configured")
else:
    _logger.debug("MediaMTX adapter not configured")

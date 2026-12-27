"""CogVideo integration for OKTIMAS.

CogVideo (unverified) [916] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/CogVideo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COGVIDEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGVIDEO_ENDPOINT = _val
        break
_COGVIDEO_AVAILABLE = bool(_COGVIDEO_ENDPOINT)
_COGVIDEO_IMPORT_ERROR = None if _COGVIDEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CogVideo adapter"
)


_logger = logging.getLogger("oktimas.cogvideo")


def is_cogvideo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGVIDEO_AVAILABLE


def cogvideo_memory_add(text: str, namespace: str = "cogvideo") -> str:
    """Store a note in the OKTIMAS memory layer under the CogVideo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cogvideo_memory_search(query: str, namespace: str = "cogvideo", k: int = 3) -> list:
    """Search OKTIMAS memory for CogVideo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cogvideo_get_info() -> dict:
    """Return CogVideo integration info for discovery/registry."""
    return {
        "name": "CogVideo",
        "repo": "https://github.com/zai-org/CogVideo",
        "license": "unverified",
        "kind": "adapter",
        "available": _COGVIDEO_AVAILABLE,
        "load_error": _COGVIDEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cogvideo_available",
            "cogvideo_memory_add",
            "cogvideo_memory_search",
        ],
    }


__all__ = [
    "is_cogvideo_available",
    "cogvideo_memory_add",
    "cogvideo_memory_search",
    "cogvideo_get_info",
]

if _COGVIDEO_AVAILABLE:
    _logger.info("CogVideo adapter configured")
else:
    _logger.debug("CogVideo adapter not configured")

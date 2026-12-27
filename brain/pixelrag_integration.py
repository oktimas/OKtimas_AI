"""PixelRAG integration for OKTIMAS.

PixelRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/StarTrail-org/PixelRAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIXELRAG_URL',)
_PIXELRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIXELRAG_ENDPOINT = _val
        break
_PIXELRAG_AVAILABLE = bool(_PIXELRAG_ENDPOINT)
_PIXELRAG_IMPORT_ERROR = None if _PIXELRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PixelRAG adapter"
)


_logger = logging.getLogger("oktimas.pixelrag")


def is_pixelrag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIXELRAG_AVAILABLE


def pixelrag_memory_add(text: str, namespace: str = "pixelrag") -> str:
    """Store a note in the OKTIMAS memory layer under the PixelRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pixelrag_memory_search(query: str, namespace: str = "pixelrag", k: int = 3) -> list:
    """Search OKTIMAS memory for PixelRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pixelrag_get_info() -> dict:
    """Return PixelRAG integration info for discovery/registry."""
    return {
        "name": "PixelRAG",
        "repo": "https://github.com/StarTrail-org/PixelRAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIXELRAG_AVAILABLE,
        "load_error": _PIXELRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pixelrag_available",
            "pixelrag_memory_add",
            "pixelrag_memory_search",
        ],
    }


__all__ = [
    "is_pixelrag_available",
    "pixelrag_memory_add",
    "pixelrag_memory_search",
    "pixelrag_get_info",
]

if _PIXELRAG_AVAILABLE:
    _logger.info("PixelRAG adapter configured")
else:
    _logger.debug("PixelRAG adapter not configured")

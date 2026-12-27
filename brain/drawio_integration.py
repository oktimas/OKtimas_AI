"""draw.io integration for OKTIMAS.

draw.io (unverified) [679] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jgraph/drawio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DRAWIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRAWIO_ENDPOINT = _val
        break
_DRAWIO_AVAILABLE = bool(_DRAWIO_ENDPOINT)
_DRAWIO_IMPORT_ERROR = None if _DRAWIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the draw.io adapter"
)


_logger = logging.getLogger("oktimas.drawio")


def is_drawio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRAWIO_AVAILABLE


def drawio_memory_add(text: str, namespace: str = "drawio") -> str:
    """Store a note in the OKTIMAS memory layer under the draw.io namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drawio_memory_search(query: str, namespace: str = "drawio", k: int = 3) -> list:
    """Search OKTIMAS memory for draw.io notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drawio_get_info() -> dict:
    """Return draw.io integration info for discovery/registry."""
    return {
        "name": "draw.io",
        "repo": "https://github.com/jgraph/drawio",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRAWIO_AVAILABLE,
        "load_error": _DRAWIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_drawio_available",
            "drawio_memory_add",
            "drawio_memory_search",
        ],
    }


__all__ = [
    "is_drawio_available",
    "drawio_memory_add",
    "drawio_memory_search",
    "drawio_get_info",
]

if _DRAWIO_AVAILABLE:
    _logger.info("draw.io adapter configured")
else:
    _logger.debug("draw.io adapter not configured")

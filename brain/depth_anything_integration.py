"""Depth Anything integration for OKTIMAS.

Depth Anything (unverified) [911] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LiheYoung/Depth-Anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DEPTH_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEPTH_ANYTHING_ENDPOINT = _val
        break
_DEPTH_ANYTHING_AVAILABLE = bool(_DEPTH_ANYTHING_ENDPOINT)
_DEPTH_ANYTHING_IMPORT_ERROR = None if _DEPTH_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Depth Anything adapter"
)


_logger = logging.getLogger("oktimas.depth_anything")


def is_depth_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEPTH_ANYTHING_AVAILABLE


def depth_anything_memory_add(text: str, namespace: str = "depth_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the Depth Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def depth_anything_memory_search(query: str, namespace: str = "depth_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for Depth Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def depth_anything_get_info() -> dict:
    """Return Depth Anything integration info for discovery/registry."""
    return {
        "name": "Depth Anything",
        "repo": "https://github.com/LiheYoung/Depth-Anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEPTH_ANYTHING_AVAILABLE,
        "load_error": _DEPTH_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_depth_anything_available",
            "depth_anything_memory_add",
            "depth_anything_memory_search",
        ],
    }


__all__ = [
    "is_depth_anything_available",
    "depth_anything_memory_add",
    "depth_anything_memory_search",
    "depth_anything_get_info",
]

if _DEPTH_ANYTHING_AVAILABLE:
    _logger.info("Depth Anything adapter configured")
else:
    _logger.debug("Depth Anything adapter not configured")

"""CLIP integration for OKTIMAS.

CLIP (unverified) [905] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/CLIP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLIP_ENDPOINT = _val
        break
_CLIP_AVAILABLE = bool(_CLIP_ENDPOINT)
_CLIP_IMPORT_ERROR = None if _CLIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CLIP adapter"
)


_logger = logging.getLogger("oktimas.clip")


def is_clip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLIP_AVAILABLE


def clip_memory_add(text: str, namespace: str = "clip") -> str:
    """Store a note in the OKTIMAS memory layer under the CLIP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clip_memory_search(query: str, namespace: str = "clip", k: int = 3) -> list:
    """Search OKTIMAS memory for CLIP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clip_get_info() -> dict:
    """Return CLIP integration info for discovery/registry."""
    return {
        "name": "CLIP",
        "repo": "https://github.com/openai/CLIP",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLIP_AVAILABLE,
        "load_error": _CLIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clip_available",
            "clip_memory_add",
            "clip_memory_search",
        ],
    }


__all__ = [
    "is_clip_available",
    "clip_memory_add",
    "clip_memory_search",
    "clip_get_info",
]

if _CLIP_AVAILABLE:
    _logger.info("CLIP adapter configured")
else:
    _logger.debug("CLIP adapter not configured")

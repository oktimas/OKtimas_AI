"""clip-retrieval integration for OKTIMAS.

clip-retrieval (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rom1504/clip-retrieval

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLIP_RETRIEVAL_URL',)
_CLIP_RETRIEVAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLIP_RETRIEVAL_ENDPOINT = _val
        break
_CLIP_RETRIEVAL_AVAILABLE = bool(_CLIP_RETRIEVAL_ENDPOINT)
_CLIP_RETRIEVAL_IMPORT_ERROR = None if _CLIP_RETRIEVAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the clip-retrieval adapter"
)


_logger = logging.getLogger("oktimas.clip_retrieval")


def is_clip_retrieval_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLIP_RETRIEVAL_AVAILABLE


def clip_retrieval_memory_add(text: str, namespace: str = "clip_retrieval") -> str:
    """Store a note in the OKTIMAS memory layer under the clip-retrieval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clip_retrieval_memory_search(query: str, namespace: str = "clip_retrieval", k: int = 3) -> list:
    """Search OKTIMAS memory for clip-retrieval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clip_retrieval_get_info() -> dict:
    """Return clip-retrieval integration info for discovery/registry."""
    return {
        "name": "clip-retrieval",
        "repo": "https://github.com/rom1504/clip-retrieval",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLIP_RETRIEVAL_AVAILABLE,
        "load_error": _CLIP_RETRIEVAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clip_retrieval_available",
            "clip_retrieval_memory_add",
            "clip_retrieval_memory_search",
        ],
    }


__all__ = [
    "is_clip_retrieval_available",
    "clip_retrieval_memory_add",
    "clip_retrieval_memory_search",
    "clip_retrieval_get_info",
]

if _CLIP_RETRIEVAL_AVAILABLE:
    _logger.info("clip-retrieval adapter configured")
else:
    _logger.debug("clip-retrieval adapter not configured")

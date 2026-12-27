"""big_vision integration for OKTIMAS.

big_vision (unverified) [77] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research/big_vision

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIG_VISION_URL',)
_BIG_VISION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIG_VISION_ENDPOINT = _val
        break
_BIG_VISION_AVAILABLE = bool(_BIG_VISION_ENDPOINT)
_BIG_VISION_IMPORT_ERROR = None if _BIG_VISION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the big_vision adapter"
)


_logger = logging.getLogger("oktimas.big_vision")


def is_big_vision_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIG_VISION_AVAILABLE


def big_vision_memory_add(text: str, namespace: str = "big_vision") -> str:
    """Store a note in the OKTIMAS memory layer under the big_vision namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def big_vision_memory_search(query: str, namespace: str = "big_vision", k: int = 3) -> list:
    """Search OKTIMAS memory for big_vision notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def big_vision_get_info() -> dict:
    """Return big_vision integration info for discovery/registry."""
    return {
        "name": "big_vision",
        "repo": "https://github.com/google-research/big_vision",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIG_VISION_AVAILABLE,
        "load_error": _BIG_VISION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_big_vision_available",
            "big_vision_memory_add",
            "big_vision_memory_search",
        ],
    }


__all__ = [
    "is_big_vision_available",
    "big_vision_memory_add",
    "big_vision_memory_search",
    "big_vision_get_info",
]

if _BIG_VISION_AVAILABLE:
    _logger.info("big_vision adapter configured")
else:
    _logger.debug("big_vision adapter not configured")

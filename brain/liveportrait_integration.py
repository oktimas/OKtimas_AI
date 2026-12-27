"""KlingAIResearch/LivePortrait integration for OKTIMAS.

KlingAIResearch/LivePortrait (NOASSERTION) [1637] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KlingAIResearch/LivePortrait

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIVEPORTRAIT_URL',)
_LIVEPORTRAIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIVEPORTRAIT_ENDPOINT = _val
        break
_LIVEPORTRAIT_AVAILABLE = bool(_LIVEPORTRAIT_ENDPOINT)
_LIVEPORTRAIT_IMPORT_ERROR = None if _LIVEPORTRAIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KlingAIResearch/LivePortrait adapter"
)


_logger = logging.getLogger("oktimas.liveportrait")


def is_liveportrait_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIVEPORTRAIT_AVAILABLE


def liveportrait_memory_add(text: str, namespace: str = "liveportrait") -> str:
    """Store a note in the OKTIMAS memory layer under the KlingAIResearch/LivePortrait namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def liveportrait_memory_search(query: str, namespace: str = "liveportrait", k: int = 3) -> list:
    """Search OKTIMAS memory for KlingAIResearch/LivePortrait notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def liveportrait_get_info() -> dict:
    """Return KlingAIResearch/LivePortrait integration info for discovery/registry."""
    return {
        "name": "KlingAIResearch/LivePortrait",
        "repo": "https://github.com/KlingAIResearch/LivePortrait",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _LIVEPORTRAIT_AVAILABLE,
        "load_error": _LIVEPORTRAIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_liveportrait_available",
            "liveportrait_memory_add",
            "liveportrait_memory_search",
        ],
    }


__all__ = [
    "is_liveportrait_available",
    "liveportrait_memory_add",
    "liveportrait_memory_search",
    "liveportrait_get_info",
]

if _LIVEPORTRAIT_AVAILABLE:
    _logger.info("KlingAIResearch/LivePortrait adapter configured")
else:
    _logger.debug("KlingAIResearch/LivePortrait adapter not configured")

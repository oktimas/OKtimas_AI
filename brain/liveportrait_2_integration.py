"""LivePortrait integration for OKTIMAS.

LivePortrait (unverified) [579] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KlingAIResearch/LivePortrait

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIVEPORTRAIT_2_URL',)
_LIVEPORTRAIT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIVEPORTRAIT_2_ENDPOINT = _val
        break
_LIVEPORTRAIT_2_AVAILABLE = bool(_LIVEPORTRAIT_2_ENDPOINT)
_LIVEPORTRAIT_2_IMPORT_ERROR = None if _LIVEPORTRAIT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LivePortrait adapter"
)


_logger = logging.getLogger("oktimas.liveportrait_2")


def is_liveportrait_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIVEPORTRAIT_2_AVAILABLE


def liveportrait_2_memory_add(text: str, namespace: str = "liveportrait_2") -> str:
    """Store a note in the OKTIMAS memory layer under the LivePortrait namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def liveportrait_2_memory_search(query: str, namespace: str = "liveportrait_2", k: int = 3) -> list:
    """Search OKTIMAS memory for LivePortrait notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def liveportrait_2_get_info() -> dict:
    """Return LivePortrait integration info for discovery/registry."""
    return {
        "name": "LivePortrait",
        "repo": "https://github.com/KlingAIResearch/LivePortrait",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIVEPORTRAIT_2_AVAILABLE,
        "load_error": _LIVEPORTRAIT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_liveportrait_2_available",
            "liveportrait_2_memory_add",
            "liveportrait_2_memory_search",
        ],
    }


__all__ = [
    "is_liveportrait_2_available",
    "liveportrait_2_memory_add",
    "liveportrait_2_memory_search",
    "liveportrait_2_get_info",
]

if _LIVEPORTRAIT_2_AVAILABLE:
    _logger.info("LivePortrait adapter configured")
else:
    _logger.debug("LivePortrait adapter not configured")

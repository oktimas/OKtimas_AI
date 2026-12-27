"""AnimateDiff integration for OKTIMAS.

AnimateDiff (unverified) [919] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guoyww/AnimateDiff

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ANIMATEDIFF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANIMATEDIFF_ENDPOINT = _val
        break
_ANIMATEDIFF_AVAILABLE = bool(_ANIMATEDIFF_ENDPOINT)
_ANIMATEDIFF_IMPORT_ERROR = None if _ANIMATEDIFF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AnimateDiff adapter"
)


_logger = logging.getLogger("oktimas.animatediff")


def is_animatediff_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANIMATEDIFF_AVAILABLE


def animatediff_memory_add(text: str, namespace: str = "animatediff") -> str:
    """Store a note in the OKTIMAS memory layer under the AnimateDiff namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def animatediff_memory_search(query: str, namespace: str = "animatediff", k: int = 3) -> list:
    """Search OKTIMAS memory for AnimateDiff notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def animatediff_get_info() -> dict:
    """Return AnimateDiff integration info for discovery/registry."""
    return {
        "name": "AnimateDiff",
        "repo": "https://github.com/guoyww/AnimateDiff",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANIMATEDIFF_AVAILABLE,
        "load_error": _ANIMATEDIFF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_animatediff_available",
            "animatediff_memory_add",
            "animatediff_memory_search",
        ],
    }


__all__ = [
    "is_animatediff_available",
    "animatediff_memory_add",
    "animatediff_memory_search",
    "animatediff_get_info",
]

if _ANIMATEDIFF_AVAILABLE:
    _logger.info("AnimateDiff adapter configured")
else:
    _logger.debug("AnimateDiff adapter not configured")

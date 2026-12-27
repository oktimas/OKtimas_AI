"""LiveKit Egress integration for OKTIMAS.

LiveKit Egress (unverified) [132] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/livekit/egress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIVEKIT_EGRESS_URL',)
_LIVEKIT_EGRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIVEKIT_EGRESS_ENDPOINT = _val
        break
_LIVEKIT_EGRESS_AVAILABLE = bool(_LIVEKIT_EGRESS_ENDPOINT)
_LIVEKIT_EGRESS_IMPORT_ERROR = None if _LIVEKIT_EGRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LiveKit Egress adapter"
)


_logger = logging.getLogger("oktimas.livekit_egress")


def is_livekit_egress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIVEKIT_EGRESS_AVAILABLE


def livekit_egress_memory_add(text: str, namespace: str = "livekit_egress") -> str:
    """Store a note in the OKTIMAS memory layer under the LiveKit Egress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def livekit_egress_memory_search(query: str, namespace: str = "livekit_egress", k: int = 3) -> list:
    """Search OKTIMAS memory for LiveKit Egress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def livekit_egress_get_info() -> dict:
    """Return LiveKit Egress integration info for discovery/registry."""
    return {
        "name": "LiveKit Egress",
        "repo": "https://github.com/livekit/egress",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIVEKIT_EGRESS_AVAILABLE,
        "load_error": _LIVEKIT_EGRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_livekit_egress_available",
            "livekit_egress_memory_add",
            "livekit_egress_memory_search",
        ],
    }


__all__ = [
    "is_livekit_egress_available",
    "livekit_egress_memory_add",
    "livekit_egress_memory_search",
    "livekit_egress_get_info",
]

if _LIVEKIT_EGRESS_AVAILABLE:
    _logger.info("LiveKit Egress adapter configured")
else:
    _logger.debug("LiveKit Egress adapter not configured")

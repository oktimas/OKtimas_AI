"""livekit/livekit integration for OKTIMAS.

livekit/livekit (unverified) [1066] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/livekit/livekit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LIVEKIT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIVEKIT_2_ENDPOINT = _val
        break
_LIVEKIT_2_AVAILABLE = bool(_LIVEKIT_2_ENDPOINT)
_LIVEKIT_2_IMPORT_ERROR = None if _LIVEKIT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the livekit/livekit adapter"
)


_logger = logging.getLogger("oktimas.livekit_2")


def is_livekit_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIVEKIT_2_AVAILABLE


def livekit_2_memory_add(text: str, namespace: str = "livekit_2") -> str:
    """Store a note in the OKTIMAS memory layer under the livekit/livekit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def livekit_2_memory_search(query: str, namespace: str = "livekit_2", k: int = 3) -> list:
    """Search OKTIMAS memory for livekit/livekit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def livekit_2_get_info() -> dict:
    """Return livekit/livekit integration info for discovery/registry."""
    return {
        "name": "livekit/livekit",
        "repo": "https://github.com/livekit/livekit",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIVEKIT_2_AVAILABLE,
        "load_error": _LIVEKIT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_livekit_2_available",
            "livekit_2_memory_add",
            "livekit_2_memory_search",
        ],
    }


__all__ = [
    "is_livekit_2_available",
    "livekit_2_memory_add",
    "livekit_2_memory_search",
    "livekit_2_get_info",
]

if _LIVEKIT_2_AVAILABLE:
    _logger.info("livekit/livekit adapter configured")
else:
    _logger.debug("livekit/livekit adapter not configured")

"""WhisperLive integration for OKTIMAS.

WhisperLive (unverified) [196] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/collabora/WhisperLive

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHISPERLIVE_URL',)
_WHISPERLIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHISPERLIVE_ENDPOINT = _val
        break
_WHISPERLIVE_AVAILABLE = bool(_WHISPERLIVE_ENDPOINT)
_WHISPERLIVE_IMPORT_ERROR = None if _WHISPERLIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WhisperLive adapter"
)


_logger = logging.getLogger("oktimas.whisperlive")


def is_whisperlive_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHISPERLIVE_AVAILABLE


def whisperlive_memory_add(text: str, namespace: str = "whisperlive") -> str:
    """Store a note in the OKTIMAS memory layer under the WhisperLive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whisperlive_memory_search(query: str, namespace: str = "whisperlive", k: int = 3) -> list:
    """Search OKTIMAS memory for WhisperLive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whisperlive_get_info() -> dict:
    """Return WhisperLive integration info for discovery/registry."""
    return {
        "name": "WhisperLive",
        "repo": "https://github.com/collabora/WhisperLive",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHISPERLIVE_AVAILABLE,
        "load_error": _WHISPERLIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whisperlive_available",
            "whisperlive_memory_add",
            "whisperlive_memory_search",
        ],
    }


__all__ = [
    "is_whisperlive_available",
    "whisperlive_memory_add",
    "whisperlive_memory_search",
    "whisperlive_get_info",
]

if _WHISPERLIVE_AVAILABLE:
    _logger.info("WhisperLive adapter configured")
else:
    _logger.debug("WhisperLive adapter not configured")

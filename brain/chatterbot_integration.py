"""ChatterBot integration for OKTIMAS.

ChatterBot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gunthercox/ChatterBot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATTERBOT_URL',)
_CHATTERBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATTERBOT_ENDPOINT = _val
        break
_CHATTERBOT_AVAILABLE = bool(_CHATTERBOT_ENDPOINT)
_CHATTERBOT_IMPORT_ERROR = None if _CHATTERBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChatterBot adapter"
)


_logger = logging.getLogger("oktimas.chatterbot")


def is_chatterbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATTERBOT_AVAILABLE


def chatterbot_memory_add(text: str, namespace: str = "chatterbot") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatterBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatterbot_memory_search(query: str, namespace: str = "chatterbot", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatterBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatterbot_get_info() -> dict:
    """Return ChatterBot integration info for discovery/registry."""
    return {
        "name": "ChatterBot",
        "repo": "https://github.com/gunthercox/ChatterBot",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATTERBOT_AVAILABLE,
        "load_error": _CHATTERBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatterbot_available",
            "chatterbot_memory_add",
            "chatterbot_memory_search",
        ],
    }


__all__ = [
    "is_chatterbot_available",
    "chatterbot_memory_add",
    "chatterbot_memory_search",
    "chatterbot_get_info",
]

if _CHATTERBOT_AVAILABLE:
    _logger.info("ChatterBot adapter configured")
else:
    _logger.debug("ChatterBot adapter not configured")

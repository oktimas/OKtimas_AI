"""easy-vibe integration for OKTIMAS.

easy-vibe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/easy-vibe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASY_VIBE_URL',)
_EASY_VIBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASY_VIBE_ENDPOINT = _val
        break
_EASY_VIBE_AVAILABLE = bool(_EASY_VIBE_ENDPOINT)
_EASY_VIBE_IMPORT_ERROR = None if _EASY_VIBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the easy-vibe adapter"
)


_logger = logging.getLogger("oktimas.easy_vibe")


def is_easy_vibe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASY_VIBE_AVAILABLE


def easy_vibe_memory_add(text: str, namespace: str = "easy_vibe") -> str:
    """Store a note in the OKTIMAS memory layer under the easy-vibe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easy_vibe_memory_search(query: str, namespace: str = "easy_vibe", k: int = 3) -> list:
    """Search OKTIMAS memory for easy-vibe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easy_vibe_get_info() -> dict:
    """Return easy-vibe integration info for discovery/registry."""
    return {
        "name": "easy-vibe",
        "repo": "https://github.com/datawhalechina/easy-vibe",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASY_VIBE_AVAILABLE,
        "load_error": _EASY_VIBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easy_vibe_available",
            "easy_vibe_memory_add",
            "easy_vibe_memory_search",
        ],
    }


__all__ = [
    "is_easy_vibe_available",
    "easy_vibe_memory_add",
    "easy_vibe_memory_search",
    "easy_vibe_get_info",
]

if _EASY_VIBE_AVAILABLE:
    _logger.info("easy-vibe adapter configured")
else:
    _logger.debug("easy-vibe adapter not configured")

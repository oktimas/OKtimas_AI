"""meetily integration for OKTIMAS.

meetily (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Zackriya-Solutions/meetily

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEETILY_URL',)
_MEETILY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEETILY_ENDPOINT = _val
        break
_MEETILY_AVAILABLE = bool(_MEETILY_ENDPOINT)
_MEETILY_IMPORT_ERROR = None if _MEETILY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the meetily adapter"
)


_logger = logging.getLogger("oktimas.meetily")


def is_meetily_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEETILY_AVAILABLE


def meetily_memory_add(text: str, namespace: str = "meetily") -> str:
    """Store a note in the OKTIMAS memory layer under the meetily namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meetily_memory_search(query: str, namespace: str = "meetily", k: int = 3) -> list:
    """Search OKTIMAS memory for meetily notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meetily_get_info() -> dict:
    """Return meetily integration info for discovery/registry."""
    return {
        "name": "meetily",
        "repo": "https://github.com/Zackriya-Solutions/meetily",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEETILY_AVAILABLE,
        "load_error": _MEETILY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meetily_available",
            "meetily_memory_add",
            "meetily_memory_search",
        ],
    }


__all__ = [
    "is_meetily_available",
    "meetily_memory_add",
    "meetily_memory_search",
    "meetily_get_info",
]

if _MEETILY_AVAILABLE:
    _logger.info("meetily adapter configured")
else:
    _logger.debug("meetily adapter not configured")

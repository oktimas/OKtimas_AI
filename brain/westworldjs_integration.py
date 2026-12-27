"""westworldjs integration for OKTIMAS.

westworldjs (MIT) [81] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheoLvs/westworldjs

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WESTWORLDJS_URL',)
_WESTWORLDJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WESTWORLDJS_ENDPOINT = _val
        break
_WESTWORLDJS_AVAILABLE = bool(_WESTWORLDJS_ENDPOINT)
_WESTWORLDJS_IMPORT_ERROR = None if _WESTWORLDJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the westworldjs adapter"
)


_logger = logging.getLogger("oktimas.westworldjs")


def is_westworldjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WESTWORLDJS_AVAILABLE


def westworldjs_memory_add(text: str, namespace: str = "westworldjs") -> str:
    """Store a note in the OKTIMAS memory layer under the westworldjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def westworldjs_memory_search(query: str, namespace: str = "westworldjs", k: int = 3) -> list:
    """Search OKTIMAS memory for westworldjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def westworldjs_get_info() -> dict:
    """Return westworldjs integration info for discovery/registry."""
    return {
        "name": "westworldjs",
        "repo": "https://github.com/TheoLvs/westworldjs",
        "license": "MIT",
        "kind": "adapter",
        "available": _WESTWORLDJS_AVAILABLE,
        "load_error": _WESTWORLDJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_westworldjs_available",
            "westworldjs_memory_add",
            "westworldjs_memory_search",
        ],
    }


__all__ = [
    "is_westworldjs_available",
    "westworldjs_memory_add",
    "westworldjs_memory_search",
    "westworldjs_get_info",
]

if _WESTWORLDJS_AVAILABLE:
    _logger.info("westworldjs adapter configured")
else:
    _logger.debug("westworldjs adapter not configured")

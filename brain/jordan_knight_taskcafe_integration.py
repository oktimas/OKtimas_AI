"""jordan-knight/taskcafe integration for OKTIMAS.

jordan-knight/taskcafe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jordan-knight/taskcafe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JORDAN_KNIGHT_TASKCAFE_URL',)
_JORDAN_KNIGHT_TASKCAFE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JORDAN_KNIGHT_TASKCAFE_ENDPOINT = _val
        break
_JORDAN_KNIGHT_TASKCAFE_AVAILABLE = bool(_JORDAN_KNIGHT_TASKCAFE_ENDPOINT)
_JORDAN_KNIGHT_TASKCAFE_IMPORT_ERROR = None if _JORDAN_KNIGHT_TASKCAFE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jordan-knight/taskcafe adapter"
)


_logger = logging.getLogger("oktimas.jordan_knight_taskcafe")


def is_jordan_knight_taskcafe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JORDAN_KNIGHT_TASKCAFE_AVAILABLE


def jordan_knight_taskcafe_memory_add(text: str, namespace: str = "jordan_knight_taskcafe") -> str:
    """Store a note in the OKTIMAS memory layer under the jordan-knight/taskcafe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jordan_knight_taskcafe_memory_search(query: str, namespace: str = "jordan_knight_taskcafe", k: int = 3) -> list:
    """Search OKTIMAS memory for jordan-knight/taskcafe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jordan_knight_taskcafe_get_info() -> dict:
    """Return jordan-knight/taskcafe integration info for discovery/registry."""
    return {
        "name": "jordan-knight/taskcafe",
        "repo": "https://github.com/jordan-knight/taskcafe",
        "license": "unverified",
        "kind": "adapter",
        "available": _JORDAN_KNIGHT_TASKCAFE_AVAILABLE,
        "load_error": _JORDAN_KNIGHT_TASKCAFE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jordan_knight_taskcafe_available",
            "jordan_knight_taskcafe_memory_add",
            "jordan_knight_taskcafe_memory_search",
        ],
    }


__all__ = [
    "is_jordan_knight_taskcafe_available",
    "jordan_knight_taskcafe_memory_add",
    "jordan_knight_taskcafe_memory_search",
    "jordan_knight_taskcafe_get_info",
]

if _JORDAN_KNIGHT_TASKCAFE_AVAILABLE:
    _logger.info("jordan-knight/taskcafe adapter configured")
else:
    _logger.debug("jordan-knight/taskcafe adapter not configured")

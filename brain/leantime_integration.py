"""Leantime integration for OKTIMAS.

Project management API.
https://github.com/Leantime/leantime

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEANTIME_BASE_URL',)
_LEANTIME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEANTIME_ENDPOINT = _val
        break
_LEANTIME_AVAILABLE = bool(_LEANTIME_ENDPOINT)
_LEANTIME_IMPORT_ERROR = None if _LEANTIME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Leantime adapter"
)


_logger = logging.getLogger("oktimas.leantime")


def is_leantime_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEANTIME_AVAILABLE


def leantime_memory_add(text: str, namespace: str = "leantime") -> str:
    """Store a note in the OKTIMAS memory layer under the Leantime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leantime_memory_search(query: str, namespace: str = "leantime", k: int = 3) -> list:
    """Search OKTIMAS memory for Leantime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leantime_get_info() -> dict:
    """Return Leantime integration info for discovery/registry."""
    return {
        "name": "Leantime",
        "repo": "https://github.com/Leantime/leantime",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _LEANTIME_AVAILABLE,
        "load_error": _LEANTIME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leantime_available",
            "leantime_memory_add",
            "leantime_memory_search",
        ],
    }


__all__ = [
    "is_leantime_available",
    "leantime_memory_add",
    "leantime_memory_search",
    "leantime_get_info",
]

if _LEANTIME_AVAILABLE:
    _logger.info("Leantime adapter configured")
else:
    _logger.debug("Leantime adapter not configured")

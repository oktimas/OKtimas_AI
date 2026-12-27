"""tastyigniter/TastyIgniter integration for OKTIMAS.

tastyigniter/TastyIgniter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tastyigniter/TastyIgniter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASTYIGNITER_TASTYIGNITER_URL',)
_TASTYIGNITER_TASTYIGNITER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASTYIGNITER_TASTYIGNITER_ENDPOINT = _val
        break
_TASTYIGNITER_TASTYIGNITER_AVAILABLE = bool(_TASTYIGNITER_TASTYIGNITER_ENDPOINT)
_TASTYIGNITER_TASTYIGNITER_IMPORT_ERROR = None if _TASTYIGNITER_TASTYIGNITER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tastyigniter/TastyIgniter adapter"
)


_logger = logging.getLogger("oktimas.tastyigniter_tastyigniter")


def is_tastyigniter_tastyigniter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASTYIGNITER_TASTYIGNITER_AVAILABLE


def tastyigniter_tastyigniter_memory_add(text: str, namespace: str = "tastyigniter_tastyigniter") -> str:
    """Store a note in the OKTIMAS memory layer under the tastyigniter/TastyIgniter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tastyigniter_tastyigniter_memory_search(query: str, namespace: str = "tastyigniter_tastyigniter", k: int = 3) -> list:
    """Search OKTIMAS memory for tastyigniter/TastyIgniter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tastyigniter_tastyigniter_get_info() -> dict:
    """Return tastyigniter/TastyIgniter integration info for discovery/registry."""
    return {
        "name": "tastyigniter/TastyIgniter",
        "repo": "https://github.com/tastyigniter/TastyIgniter",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASTYIGNITER_TASTYIGNITER_AVAILABLE,
        "load_error": _TASTYIGNITER_TASTYIGNITER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tastyigniter_tastyigniter_available",
            "tastyigniter_tastyigniter_memory_add",
            "tastyigniter_tastyigniter_memory_search",
        ],
    }


__all__ = [
    "is_tastyigniter_tastyigniter_available",
    "tastyigniter_tastyigniter_memory_add",
    "tastyigniter_tastyigniter_memory_search",
    "tastyigniter_tastyigniter_get_info",
]

if _TASTYIGNITER_TASTYIGNITER_AVAILABLE:
    _logger.info("tastyigniter/TastyIgniter adapter configured")
else:
    _logger.debug("tastyigniter/TastyIgniter adapter not configured")

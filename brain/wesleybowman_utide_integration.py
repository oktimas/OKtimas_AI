"""wesleybowman/UTide integration for OKTIMAS.

wesleybowman/UTide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wesleybowman/UTide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WESLEYBOWMAN_UTIDE_URL',)
_WESLEYBOWMAN_UTIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WESLEYBOWMAN_UTIDE_ENDPOINT = _val
        break
_WESLEYBOWMAN_UTIDE_AVAILABLE = bool(_WESLEYBOWMAN_UTIDE_ENDPOINT)
_WESLEYBOWMAN_UTIDE_IMPORT_ERROR = None if _WESLEYBOWMAN_UTIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wesleybowman/UTide adapter"
)


_logger = logging.getLogger("oktimas.wesleybowman_utide")


def is_wesleybowman_utide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WESLEYBOWMAN_UTIDE_AVAILABLE


def wesleybowman_utide_memory_add(text: str, namespace: str = "wesleybowman_utide") -> str:
    """Store a note in the OKTIMAS memory layer under the wesleybowman/UTide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wesleybowman_utide_memory_search(query: str, namespace: str = "wesleybowman_utide", k: int = 3) -> list:
    """Search OKTIMAS memory for wesleybowman/UTide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wesleybowman_utide_get_info() -> dict:
    """Return wesleybowman/UTide integration info for discovery/registry."""
    return {
        "name": "wesleybowman/UTide",
        "repo": "https://github.com/wesleybowman/UTide",
        "license": "unverified",
        "kind": "adapter",
        "available": _WESLEYBOWMAN_UTIDE_AVAILABLE,
        "load_error": _WESLEYBOWMAN_UTIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wesleybowman_utide_available",
            "wesleybowman_utide_memory_add",
            "wesleybowman_utide_memory_search",
        ],
    }


__all__ = [
    "is_wesleybowman_utide_available",
    "wesleybowman_utide_memory_add",
    "wesleybowman_utide_memory_search",
    "wesleybowman_utide_get_info",
]

if _WESLEYBOWMAN_UTIDE_AVAILABLE:
    _logger.info("wesleybowman/UTide adapter configured")
else:
    _logger.debug("wesleybowman/UTide adapter not configured")

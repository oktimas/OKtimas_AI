"""thinkrail integration for OKTIMAS.

thinkrail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JetBrains/thinkrail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THINKRAIL_URL',)
_THINKRAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THINKRAIL_ENDPOINT = _val
        break
_THINKRAIL_AVAILABLE = bool(_THINKRAIL_ENDPOINT)
_THINKRAIL_IMPORT_ERROR = None if _THINKRAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the thinkrail adapter"
)


_logger = logging.getLogger("oktimas.thinkrail")


def is_thinkrail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THINKRAIL_AVAILABLE


def thinkrail_memory_add(text: str, namespace: str = "thinkrail") -> str:
    """Store a note in the OKTIMAS memory layer under the thinkrail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thinkrail_memory_search(query: str, namespace: str = "thinkrail", k: int = 3) -> list:
    """Search OKTIMAS memory for thinkrail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thinkrail_get_info() -> dict:
    """Return thinkrail integration info for discovery/registry."""
    return {
        "name": "thinkrail",
        "repo": "https://github.com/JetBrains/thinkrail",
        "license": "unverified",
        "kind": "adapter",
        "available": _THINKRAIL_AVAILABLE,
        "load_error": _THINKRAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thinkrail_available",
            "thinkrail_memory_add",
            "thinkrail_memory_search",
        ],
    }


__all__ = [
    "is_thinkrail_available",
    "thinkrail_memory_add",
    "thinkrail_memory_search",
    "thinkrail_get_info",
]

if _THINKRAIL_AVAILABLE:
    _logger.info("thinkrail adapter configured")
else:
    _logger.debug("thinkrail adapter not configured")

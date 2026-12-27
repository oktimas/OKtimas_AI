"""Onyx integration for OKTIMAS.

Onyx (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/onyx-dot-app/onyx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONYX_URL',)
_ONYX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONYX_ENDPOINT = _val
        break
_ONYX_AVAILABLE = bool(_ONYX_ENDPOINT)
_ONYX_IMPORT_ERROR = None if _ONYX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Onyx adapter"
)


_logger = logging.getLogger("oktimas.onyx")


def is_onyx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONYX_AVAILABLE


def onyx_memory_add(text: str, namespace: str = "onyx") -> str:
    """Store a note in the OKTIMAS memory layer under the Onyx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onyx_memory_search(query: str, namespace: str = "onyx", k: int = 3) -> list:
    """Search OKTIMAS memory for Onyx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onyx_get_info() -> dict:
    """Return Onyx integration info for discovery/registry."""
    return {
        "name": "Onyx",
        "repo": "https://github.com/onyx-dot-app/onyx",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONYX_AVAILABLE,
        "load_error": _ONYX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onyx_available",
            "onyx_memory_add",
            "onyx_memory_search",
        ],
    }


__all__ = [
    "is_onyx_available",
    "onyx_memory_add",
    "onyx_memory_search",
    "onyx_get_info",
]

if _ONYX_AVAILABLE:
    _logger.info("Onyx adapter configured")
else:
    _logger.debug("Onyx adapter not configured")

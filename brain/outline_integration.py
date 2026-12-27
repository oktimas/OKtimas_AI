"""Outline integration for OKTIMAS.

Outline (unverified) [741] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/outline/outline

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OUTLINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OUTLINE_ENDPOINT = _val
        break
_OUTLINE_AVAILABLE = bool(_OUTLINE_ENDPOINT)
_OUTLINE_IMPORT_ERROR = None if _OUTLINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Outline adapter"
)


_logger = logging.getLogger("oktimas.outline")


def is_outline_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OUTLINE_AVAILABLE


def outline_memory_add(text: str, namespace: str = "outline") -> str:
    """Store a note in the OKTIMAS memory layer under the Outline namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def outline_memory_search(query: str, namespace: str = "outline", k: int = 3) -> list:
    """Search OKTIMAS memory for Outline notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def outline_get_info() -> dict:
    """Return Outline integration info for discovery/registry."""
    return {
        "name": "Outline",
        "repo": "https://github.com/outline/outline",
        "license": "unverified",
        "kind": "adapter",
        "available": _OUTLINE_AVAILABLE,
        "load_error": _OUTLINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_outline_available",
            "outline_memory_add",
            "outline_memory_search",
        ],
    }


__all__ = [
    "is_outline_available",
    "outline_memory_add",
    "outline_memory_search",
    "outline_get_info",
]

if _OUTLINE_AVAILABLE:
    _logger.info("Outline adapter configured")
else:
    _logger.debug("Outline adapter not configured")

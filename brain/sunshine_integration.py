"""Sunshine integration for OKTIMAS.

Sunshine (unverified) [61] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SunshineStream/Sunshine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUNSHINE_URL',)
_SUNSHINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUNSHINE_ENDPOINT = _val
        break
_SUNSHINE_AVAILABLE = bool(_SUNSHINE_ENDPOINT)
_SUNSHINE_IMPORT_ERROR = None if _SUNSHINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sunshine adapter"
)


_logger = logging.getLogger("oktimas.sunshine")


def is_sunshine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUNSHINE_AVAILABLE


def sunshine_memory_add(text: str, namespace: str = "sunshine") -> str:
    """Store a note in the OKTIMAS memory layer under the Sunshine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sunshine_memory_search(query: str, namespace: str = "sunshine", k: int = 3) -> list:
    """Search OKTIMAS memory for Sunshine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sunshine_get_info() -> dict:
    """Return Sunshine integration info for discovery/registry."""
    return {
        "name": "Sunshine",
        "repo": "https://github.com/SunshineStream/Sunshine",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUNSHINE_AVAILABLE,
        "load_error": _SUNSHINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sunshine_available",
            "sunshine_memory_add",
            "sunshine_memory_search",
        ],
    }


__all__ = [
    "is_sunshine_available",
    "sunshine_memory_add",
    "sunshine_memory_search",
    "sunshine_get_info",
]

if _SUNSHINE_AVAILABLE:
    _logger.info("Sunshine adapter configured")
else:
    _logger.debug("Sunshine adapter not configured")

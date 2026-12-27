"""Flower integration for OKTIMAS.

Flower (unverified) [404] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flwrlabs/flower

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLOWER_URL',)
_FLOWER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOWER_ENDPOINT = _val
        break
_FLOWER_AVAILABLE = bool(_FLOWER_ENDPOINT)
_FLOWER_IMPORT_ERROR = None if _FLOWER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flower adapter"
)


_logger = logging.getLogger("oktimas.flower")


def is_flower_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOWER_AVAILABLE


def flower_memory_add(text: str, namespace: str = "flower") -> str:
    """Store a note in the OKTIMAS memory layer under the Flower namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flower_memory_search(query: str, namespace: str = "flower", k: int = 3) -> list:
    """Search OKTIMAS memory for Flower notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flower_get_info() -> dict:
    """Return Flower integration info for discovery/registry."""
    return {
        "name": "Flower",
        "repo": "https://github.com/flwrlabs/flower",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLOWER_AVAILABLE,
        "load_error": _FLOWER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flower_available",
            "flower_memory_add",
            "flower_memory_search",
        ],
    }


__all__ = [
    "is_flower_available",
    "flower_memory_add",
    "flower_memory_search",
    "flower_get_info",
]

if _FLOWER_AVAILABLE:
    _logger.info("Flower adapter configured")
else:
    _logger.debug("Flower adapter not configured")

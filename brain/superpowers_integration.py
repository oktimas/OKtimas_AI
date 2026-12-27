"""Superpowers integration for OKTIMAS.

Superpowers (MIT) [B111] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obra/superpowers

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERPOWERS_DIR',)
_SUPERPOWERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERPOWERS_ENDPOINT = _val
        break
_SUPERPOWERS_AVAILABLE = bool(_SUPERPOWERS_ENDPOINT)
_SUPERPOWERS_IMPORT_ERROR = None if _SUPERPOWERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Superpowers adapter"
)


_logger = logging.getLogger("oktimas.superpowers")


def is_superpowers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERPOWERS_AVAILABLE


def superpowers_memory_add(text: str, namespace: str = "superpowers") -> str:
    """Store a note in the OKTIMAS memory layer under the Superpowers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superpowers_memory_search(query: str, namespace: str = "superpowers", k: int = 3) -> list:
    """Search OKTIMAS memory for Superpowers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superpowers_get_info() -> dict:
    """Return Superpowers integration info for discovery/registry."""
    return {
        "name": "Superpowers",
        "repo": "https://github.com/obra/superpowers",
        "license": "MIT",
        "kind": "adapter",
        "available": _SUPERPOWERS_AVAILABLE,
        "load_error": _SUPERPOWERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superpowers_available",
            "superpowers_memory_add",
            "superpowers_memory_search",
        ],
    }


__all__ = [
    "is_superpowers_available",
    "superpowers_memory_add",
    "superpowers_memory_search",
    "superpowers_get_info",
]

if _SUPERPOWERS_AVAILABLE:
    _logger.info("Superpowers adapter configured")
else:
    _logger.debug("Superpowers adapter not configured")

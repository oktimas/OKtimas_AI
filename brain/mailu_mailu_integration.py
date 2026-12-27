"""Mailu/Mailu integration for OKTIMAS.

Mailu/Mailu (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mailu/Mailu

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAILU_MAILU_URL',)
_MAILU_MAILU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAILU_MAILU_ENDPOINT = _val
        break
_MAILU_MAILU_AVAILABLE = bool(_MAILU_MAILU_ENDPOINT)
_MAILU_MAILU_IMPORT_ERROR = None if _MAILU_MAILU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mailu/Mailu adapter"
)


_logger = logging.getLogger("oktimas.mailu_mailu")


def is_mailu_mailu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAILU_MAILU_AVAILABLE


def mailu_mailu_memory_add(text: str, namespace: str = "mailu_mailu") -> str:
    """Store a note in the OKTIMAS memory layer under the Mailu/Mailu namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mailu_mailu_memory_search(query: str, namespace: str = "mailu_mailu", k: int = 3) -> list:
    """Search OKTIMAS memory for Mailu/Mailu notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mailu_mailu_get_info() -> dict:
    """Return Mailu/Mailu integration info for discovery/registry."""
    return {
        "name": "Mailu/Mailu",
        "repo": "https://github.com/Mailu/Mailu",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAILU_MAILU_AVAILABLE,
        "load_error": _MAILU_MAILU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mailu_mailu_available",
            "mailu_mailu_memory_add",
            "mailu_mailu_memory_search",
        ],
    }


__all__ = [
    "is_mailu_mailu_available",
    "mailu_mailu_memory_add",
    "mailu_mailu_memory_search",
    "mailu_mailu_get_info",
]

if _MAILU_MAILU_AVAILABLE:
    _logger.info("Mailu/Mailu adapter configured")
else:
    _logger.debug("Mailu/Mailu adapter not configured")

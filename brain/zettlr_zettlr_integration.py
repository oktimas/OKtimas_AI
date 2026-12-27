"""Zettlr/Zettlr integration for OKTIMAS.

Zettlr/Zettlr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Zettlr/Zettlr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZETTLR_ZETTLR_URL',)
_ZETTLR_ZETTLR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZETTLR_ZETTLR_ENDPOINT = _val
        break
_ZETTLR_ZETTLR_AVAILABLE = bool(_ZETTLR_ZETTLR_ENDPOINT)
_ZETTLR_ZETTLR_IMPORT_ERROR = None if _ZETTLR_ZETTLR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zettlr/Zettlr adapter"
)


_logger = logging.getLogger("oktimas.zettlr_zettlr")


def is_zettlr_zettlr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZETTLR_ZETTLR_AVAILABLE


def zettlr_zettlr_memory_add(text: str, namespace: str = "zettlr_zettlr") -> str:
    """Store a note in the OKTIMAS memory layer under the Zettlr/Zettlr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zettlr_zettlr_memory_search(query: str, namespace: str = "zettlr_zettlr", k: int = 3) -> list:
    """Search OKTIMAS memory for Zettlr/Zettlr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zettlr_zettlr_get_info() -> dict:
    """Return Zettlr/Zettlr integration info for discovery/registry."""
    return {
        "name": "Zettlr/Zettlr",
        "repo": "https://github.com/Zettlr/Zettlr",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZETTLR_ZETTLR_AVAILABLE,
        "load_error": _ZETTLR_ZETTLR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zettlr_zettlr_available",
            "zettlr_zettlr_memory_add",
            "zettlr_zettlr_memory_search",
        ],
    }


__all__ = [
    "is_zettlr_zettlr_available",
    "zettlr_zettlr_memory_add",
    "zettlr_zettlr_memory_search",
    "zettlr_zettlr_get_info",
]

if _ZETTLR_ZETTLR_AVAILABLE:
    _logger.info("Zettlr/Zettlr adapter configured")
else:
    _logger.debug("Zettlr/Zettlr adapter not configured")

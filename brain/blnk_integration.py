"""Blnk integration for OKTIMAS.

Blnk (unverified) [495] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/blnkfinance/blnk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLNK_URL',)
_BLNK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLNK_ENDPOINT = _val
        break
_BLNK_AVAILABLE = bool(_BLNK_ENDPOINT)
_BLNK_IMPORT_ERROR = None if _BLNK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Blnk adapter"
)


_logger = logging.getLogger("oktimas.blnk")


def is_blnk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLNK_AVAILABLE


def blnk_memory_add(text: str, namespace: str = "blnk") -> str:
    """Store a note in the OKTIMAS memory layer under the Blnk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blnk_memory_search(query: str, namespace: str = "blnk", k: int = 3) -> list:
    """Search OKTIMAS memory for Blnk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blnk_get_info() -> dict:
    """Return Blnk integration info for discovery/registry."""
    return {
        "name": "Blnk",
        "repo": "https://github.com/blnkfinance/blnk",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLNK_AVAILABLE,
        "load_error": _BLNK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blnk_available",
            "blnk_memory_add",
            "blnk_memory_search",
        ],
    }


__all__ = [
    "is_blnk_available",
    "blnk_memory_add",
    "blnk_memory_search",
    "blnk_get_info",
]

if _BLNK_AVAILABLE:
    _logger.info("Blnk adapter configured")
else:
    _logger.debug("Blnk adapter not configured")

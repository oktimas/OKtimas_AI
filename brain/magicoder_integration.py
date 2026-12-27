"""Magicoder integration for OKTIMAS.

Magicoder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ise-uiuc/magicoder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGICODER_URL',)
_MAGICODER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGICODER_ENDPOINT = _val
        break
_MAGICODER_AVAILABLE = bool(_MAGICODER_ENDPOINT)
_MAGICODER_IMPORT_ERROR = None if _MAGICODER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Magicoder adapter"
)


_logger = logging.getLogger("oktimas.magicoder")


def is_magicoder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGICODER_AVAILABLE


def magicoder_memory_add(text: str, namespace: str = "magicoder") -> str:
    """Store a note in the OKTIMAS memory layer under the Magicoder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magicoder_memory_search(query: str, namespace: str = "magicoder", k: int = 3) -> list:
    """Search OKTIMAS memory for Magicoder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magicoder_get_info() -> dict:
    """Return Magicoder integration info for discovery/registry."""
    return {
        "name": "Magicoder",
        "repo": "https://github.com/ise-uiuc/magicoder",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGICODER_AVAILABLE,
        "load_error": _MAGICODER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magicoder_available",
            "magicoder_memory_add",
            "magicoder_memory_search",
        ],
    }


__all__ = [
    "is_magicoder_available",
    "magicoder_memory_add",
    "magicoder_memory_search",
    "magicoder_get_info",
]

if _MAGICODER_AVAILABLE:
    _logger.info("Magicoder adapter configured")
else:
    _logger.debug("Magicoder adapter not configured")

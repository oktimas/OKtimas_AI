"""Magick integration for OKTIMAS.

Magick (NOASSERTION) [59] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Oneirocom/Magick

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGICK_URL',)
_MAGICK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGICK_ENDPOINT = _val
        break
_MAGICK_AVAILABLE = bool(_MAGICK_ENDPOINT)
_MAGICK_IMPORT_ERROR = None if _MAGICK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Magick adapter"
)


_logger = logging.getLogger("oktimas.magick")


def is_magick_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGICK_AVAILABLE


def magick_memory_add(text: str, namespace: str = "magick") -> str:
    """Store a note in the OKTIMAS memory layer under the Magick namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magick_memory_search(query: str, namespace: str = "magick", k: int = 3) -> list:
    """Search OKTIMAS memory for Magick notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magick_get_info() -> dict:
    """Return Magick integration info for discovery/registry."""
    return {
        "name": "Magick",
        "repo": "https://github.com/Oneirocom/Magick",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _MAGICK_AVAILABLE,
        "load_error": _MAGICK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magick_available",
            "magick_memory_add",
            "magick_memory_search",
        ],
    }


__all__ = [
    "is_magick_available",
    "magick_memory_add",
    "magick_memory_search",
    "magick_get_info",
]

if _MAGICK_AVAILABLE:
    _logger.info("Magick adapter configured")
else:
    _logger.debug("Magick adapter not configured")

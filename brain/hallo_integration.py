"""Hallo integration for OKTIMAS.

Hallo (unverified) [583] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fudan-generative-vision/hallo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HALLO_URL',)
_HALLO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HALLO_ENDPOINT = _val
        break
_HALLO_AVAILABLE = bool(_HALLO_ENDPOINT)
_HALLO_IMPORT_ERROR = None if _HALLO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hallo adapter"
)


_logger = logging.getLogger("oktimas.hallo")


def is_hallo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HALLO_AVAILABLE


def hallo_memory_add(text: str, namespace: str = "hallo") -> str:
    """Store a note in the OKTIMAS memory layer under the Hallo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hallo_memory_search(query: str, namespace: str = "hallo", k: int = 3) -> list:
    """Search OKTIMAS memory for Hallo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hallo_get_info() -> dict:
    """Return Hallo integration info for discovery/registry."""
    return {
        "name": "Hallo",
        "repo": "https://github.com/fudan-generative-vision/hallo",
        "license": "unverified",
        "kind": "adapter",
        "available": _HALLO_AVAILABLE,
        "load_error": _HALLO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hallo_available",
            "hallo_memory_add",
            "hallo_memory_search",
        ],
    }


__all__ = [
    "is_hallo_available",
    "hallo_memory_add",
    "hallo_memory_search",
    "hallo_get_info",
]

if _HALLO_AVAILABLE:
    _logger.info("Hallo adapter configured")
else:
    _logger.debug("Hallo adapter not configured")

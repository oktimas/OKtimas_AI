"""Mixpost integration for OKTIMAS.

Mixpost (unverified) [730] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inovector/mixpost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MIXPOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIXPOST_ENDPOINT = _val
        break
_MIXPOST_AVAILABLE = bool(_MIXPOST_ENDPOINT)
_MIXPOST_IMPORT_ERROR = None if _MIXPOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mixpost adapter"
)


_logger = logging.getLogger("oktimas.mixpost")


def is_mixpost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIXPOST_AVAILABLE


def mixpost_memory_add(text: str, namespace: str = "mixpost") -> str:
    """Store a note in the OKTIMAS memory layer under the Mixpost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mixpost_memory_search(query: str, namespace: str = "mixpost", k: int = 3) -> list:
    """Search OKTIMAS memory for Mixpost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mixpost_get_info() -> dict:
    """Return Mixpost integration info for discovery/registry."""
    return {
        "name": "Mixpost",
        "repo": "https://github.com/inovector/mixpost",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIXPOST_AVAILABLE,
        "load_error": _MIXPOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mixpost_available",
            "mixpost_memory_add",
            "mixpost_memory_search",
        ],
    }


__all__ = [
    "is_mixpost_available",
    "mixpost_memory_add",
    "mixpost_memory_search",
    "mixpost_get_info",
]

if _MIXPOST_AVAILABLE:
    _logger.info("Mixpost adapter configured")
else:
    _logger.debug("Mixpost adapter not configured")

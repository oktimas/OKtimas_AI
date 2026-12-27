"""Directus integration for OKTIMAS.

Directus (BUSL-1.1) [B296] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/directus/directus

License: BUSL-1.1. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIRECTUS_URL',)
_DIRECTUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIRECTUS_ENDPOINT = _val
        break
_DIRECTUS_AVAILABLE = bool(_DIRECTUS_ENDPOINT)
_DIRECTUS_IMPORT_ERROR = None if _DIRECTUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Directus adapter"
)


_logger = logging.getLogger("oktimas.directus")


def is_directus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIRECTUS_AVAILABLE


def directus_memory_add(text: str, namespace: str = "directus") -> str:
    """Store a note in the OKTIMAS memory layer under the Directus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def directus_memory_search(query: str, namespace: str = "directus", k: int = 3) -> list:
    """Search OKTIMAS memory for Directus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def directus_get_info() -> dict:
    """Return Directus integration info for discovery/registry."""
    return {
        "name": "Directus",
        "repo": "https://github.com/directus/directus",
        "license": "BUSL-1.1",
        "kind": "adapter",
        "available": _DIRECTUS_AVAILABLE,
        "load_error": _DIRECTUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_directus_available",
            "directus_memory_add",
            "directus_memory_search",
        ],
    }


__all__ = [
    "is_directus_available",
    "directus_memory_add",
    "directus_memory_search",
    "directus_get_info",
]

if _DIRECTUS_AVAILABLE:
    _logger.info("Directus adapter configured")
else:
    _logger.debug("Directus adapter not configured")

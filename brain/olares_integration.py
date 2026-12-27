"""Olares integration for OKTIMAS.

Olares (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beclab/olares

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OLARES_URL',)
_OLARES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OLARES_ENDPOINT = _val
        break
_OLARES_AVAILABLE = bool(_OLARES_ENDPOINT)
_OLARES_IMPORT_ERROR = None if _OLARES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Olares adapter"
)


_logger = logging.getLogger("oktimas.olares")


def is_olares_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OLARES_AVAILABLE


def olares_memory_add(text: str, namespace: str = "olares") -> str:
    """Store a note in the OKTIMAS memory layer under the Olares namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def olares_memory_search(query: str, namespace: str = "olares", k: int = 3) -> list:
    """Search OKTIMAS memory for Olares notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def olares_get_info() -> dict:
    """Return Olares integration info for discovery/registry."""
    return {
        "name": "Olares",
        "repo": "https://github.com/beclab/olares",
        "license": "unverified",
        "kind": "adapter",
        "available": _OLARES_AVAILABLE,
        "load_error": _OLARES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_olares_available",
            "olares_memory_add",
            "olares_memory_search",
        ],
    }


__all__ = [
    "is_olares_available",
    "olares_memory_add",
    "olares_memory_search",
    "olares_get_info",
]

if _OLARES_AVAILABLE:
    _logger.info("Olares adapter configured")
else:
    _logger.debug("Olares adapter not configured")

"""Arroyo integration for OKTIMAS.

Arroyo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arroyosystems/arroyo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARROYO_URL',)
_ARROYO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARROYO_ENDPOINT = _val
        break
_ARROYO_AVAILABLE = bool(_ARROYO_ENDPOINT)
_ARROYO_IMPORT_ERROR = None if _ARROYO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Arroyo adapter"
)


_logger = logging.getLogger("oktimas.arroyo")


def is_arroyo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARROYO_AVAILABLE


def arroyo_memory_add(text: str, namespace: str = "arroyo") -> str:
    """Store a note in the OKTIMAS memory layer under the Arroyo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arroyo_memory_search(query: str, namespace: str = "arroyo", k: int = 3) -> list:
    """Search OKTIMAS memory for Arroyo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arroyo_get_info() -> dict:
    """Return Arroyo integration info for discovery/registry."""
    return {
        "name": "Arroyo",
        "repo": "https://github.com/arroyosystems/arroyo",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARROYO_AVAILABLE,
        "load_error": _ARROYO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arroyo_available",
            "arroyo_memory_add",
            "arroyo_memory_search",
        ],
    }


__all__ = [
    "is_arroyo_available",
    "arroyo_memory_add",
    "arroyo_memory_search",
    "arroyo_get_info",
]

if _ARROYO_AVAILABLE:
    _logger.info("Arroyo adapter configured")
else:
    _logger.debug("Arroyo adapter not configured")

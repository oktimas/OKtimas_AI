"""Locomo-Plus integration for OKTIMAS.

Locomo-Plus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xjtuleeyf/Locomo-Plus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOCOMO_PLUS_URL',)
_LOCOMO_PLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCOMO_PLUS_ENDPOINT = _val
        break
_LOCOMO_PLUS_AVAILABLE = bool(_LOCOMO_PLUS_ENDPOINT)
_LOCOMO_PLUS_IMPORT_ERROR = None if _LOCOMO_PLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Locomo-Plus adapter"
)


_logger = logging.getLogger("oktimas.locomo_plus")


def is_locomo_plus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCOMO_PLUS_AVAILABLE


def locomo_plus_memory_add(text: str, namespace: str = "locomo_plus") -> str:
    """Store a note in the OKTIMAS memory layer under the Locomo-Plus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def locomo_plus_memory_search(query: str, namespace: str = "locomo_plus", k: int = 3) -> list:
    """Search OKTIMAS memory for Locomo-Plus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def locomo_plus_get_info() -> dict:
    """Return Locomo-Plus integration info for discovery/registry."""
    return {
        "name": "Locomo-Plus",
        "repo": "https://github.com/xjtuleeyf/Locomo-Plus",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOCOMO_PLUS_AVAILABLE,
        "load_error": _LOCOMO_PLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_locomo_plus_available",
            "locomo_plus_memory_add",
            "locomo_plus_memory_search",
        ],
    }


__all__ = [
    "is_locomo_plus_available",
    "locomo_plus_memory_add",
    "locomo_plus_memory_search",
    "locomo_plus_get_info",
]

if _LOCOMO_PLUS_AVAILABLE:
    _logger.info("Locomo-Plus adapter configured")
else:
    _logger.debug("Locomo-Plus adapter not configured")

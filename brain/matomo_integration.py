"""Matomo integration for OKTIMAS.

Matomo (unverified) [733] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/matomo-org/matomo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MATOMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATOMO_ENDPOINT = _val
        break
_MATOMO_AVAILABLE = bool(_MATOMO_ENDPOINT)
_MATOMO_IMPORT_ERROR = None if _MATOMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Matomo adapter"
)


_logger = logging.getLogger("oktimas.matomo")


def is_matomo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATOMO_AVAILABLE


def matomo_memory_add(text: str, namespace: str = "matomo") -> str:
    """Store a note in the OKTIMAS memory layer under the Matomo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def matomo_memory_search(query: str, namespace: str = "matomo", k: int = 3) -> list:
    """Search OKTIMAS memory for Matomo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def matomo_get_info() -> dict:
    """Return Matomo integration info for discovery/registry."""
    return {
        "name": "Matomo",
        "repo": "https://github.com/matomo-org/matomo",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATOMO_AVAILABLE,
        "load_error": _MATOMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_matomo_available",
            "matomo_memory_add",
            "matomo_memory_search",
        ],
    }


__all__ = [
    "is_matomo_available",
    "matomo_memory_add",
    "matomo_memory_search",
    "matomo_get_info",
]

if _MATOMO_AVAILABLE:
    _logger.info("Matomo adapter configured")
else:
    _logger.debug("Matomo adapter not configured")

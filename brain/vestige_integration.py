"""Vestige integration for OKTIMAS.

Vestige (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samvallad33/vestige

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VESTIGE_URL',)
_VESTIGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VESTIGE_ENDPOINT = _val
        break
_VESTIGE_AVAILABLE = bool(_VESTIGE_ENDPOINT)
_VESTIGE_IMPORT_ERROR = None if _VESTIGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vestige adapter"
)


_logger = logging.getLogger("oktimas.vestige")


def is_vestige_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VESTIGE_AVAILABLE


def vestige_memory_add(text: str, namespace: str = "vestige") -> str:
    """Store a note in the OKTIMAS memory layer under the Vestige namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vestige_memory_search(query: str, namespace: str = "vestige", k: int = 3) -> list:
    """Search OKTIMAS memory for Vestige notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vestige_get_info() -> dict:
    """Return Vestige integration info for discovery/registry."""
    return {
        "name": "Vestige",
        "repo": "https://github.com/samvallad33/vestige",
        "license": "unverified",
        "kind": "adapter",
        "available": _VESTIGE_AVAILABLE,
        "load_error": _VESTIGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vestige_available",
            "vestige_memory_add",
            "vestige_memory_search",
        ],
    }


__all__ = [
    "is_vestige_available",
    "vestige_memory_add",
    "vestige_memory_search",
    "vestige_get_info",
]

if _VESTIGE_AVAILABLE:
    _logger.info("Vestige adapter configured")
else:
    _logger.debug("Vestige adapter not configured")

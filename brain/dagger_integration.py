"""Dagger integration for OKTIMAS.

Dagger (unverified) [377] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dagger/dagger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAGGER_URL',)
_DAGGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAGGER_ENDPOINT = _val
        break
_DAGGER_AVAILABLE = bool(_DAGGER_ENDPOINT)
_DAGGER_IMPORT_ERROR = None if _DAGGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dagger adapter"
)


_logger = logging.getLogger("oktimas.dagger")


def is_dagger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAGGER_AVAILABLE


def dagger_memory_add(text: str, namespace: str = "dagger") -> str:
    """Store a note in the OKTIMAS memory layer under the Dagger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dagger_memory_search(query: str, namespace: str = "dagger", k: int = 3) -> list:
    """Search OKTIMAS memory for Dagger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dagger_get_info() -> dict:
    """Return Dagger integration info for discovery/registry."""
    return {
        "name": "Dagger",
        "repo": "https://github.com/dagger/dagger",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAGGER_AVAILABLE,
        "load_error": _DAGGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dagger_available",
            "dagger_memory_add",
            "dagger_memory_search",
        ],
    }


__all__ = [
    "is_dagger_available",
    "dagger_memory_add",
    "dagger_memory_search",
    "dagger_get_info",
]

if _DAGGER_AVAILABLE:
    _logger.info("Dagger adapter configured")
else:
    _logger.debug("Dagger adapter not configured")

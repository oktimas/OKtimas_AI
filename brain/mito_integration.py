"""Mito integration for OKTIMAS.

Mito (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mito-ds/mito

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MITO_URL',)
_MITO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MITO_ENDPOINT = _val
        break
_MITO_AVAILABLE = bool(_MITO_ENDPOINT)
_MITO_IMPORT_ERROR = None if _MITO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mito adapter"
)


_logger = logging.getLogger("oktimas.mito")


def is_mito_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MITO_AVAILABLE


def mito_memory_add(text: str, namespace: str = "mito") -> str:
    """Store a note in the OKTIMAS memory layer under the Mito namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mito_memory_search(query: str, namespace: str = "mito", k: int = 3) -> list:
    """Search OKTIMAS memory for Mito notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mito_get_info() -> dict:
    """Return Mito integration info for discovery/registry."""
    return {
        "name": "Mito",
        "repo": "https://github.com/mito-ds/mito",
        "license": "unverified",
        "kind": "adapter",
        "available": _MITO_AVAILABLE,
        "load_error": _MITO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mito_available",
            "mito_memory_add",
            "mito_memory_search",
        ],
    }


__all__ = [
    "is_mito_available",
    "mito_memory_add",
    "mito_memory_search",
    "mito_get_info",
]

if _MITO_AVAILABLE:
    _logger.info("Mito adapter configured")
else:
    _logger.debug("Mito adapter not configured")

"""Mochi integration for OKTIMAS.

Mochi (unverified) [563] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genmoai/mochi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOCHI_URL',)
_MOCHI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOCHI_ENDPOINT = _val
        break
_MOCHI_AVAILABLE = bool(_MOCHI_ENDPOINT)
_MOCHI_IMPORT_ERROR = None if _MOCHI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mochi adapter"
)


_logger = logging.getLogger("oktimas.mochi")


def is_mochi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOCHI_AVAILABLE


def mochi_memory_add(text: str, namespace: str = "mochi") -> str:
    """Store a note in the OKTIMAS memory layer under the Mochi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mochi_memory_search(query: str, namespace: str = "mochi", k: int = 3) -> list:
    """Search OKTIMAS memory for Mochi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mochi_get_info() -> dict:
    """Return Mochi integration info for discovery/registry."""
    return {
        "name": "Mochi",
        "repo": "https://github.com/genmoai/mochi",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOCHI_AVAILABLE,
        "load_error": _MOCHI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mochi_available",
            "mochi_memory_add",
            "mochi_memory_search",
        ],
    }


__all__ = [
    "is_mochi_available",
    "mochi_memory_add",
    "mochi_memory_search",
    "mochi_get_info",
]

if _MOCHI_AVAILABLE:
    _logger.info("Mochi adapter configured")
else:
    _logger.debug("Mochi adapter not configured")

"""Rags integration for OKTIMAS.

Rags (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/run-llama/rags

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGS_URL',)
_RAGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGS_ENDPOINT = _val
        break
_RAGS_AVAILABLE = bool(_RAGS_ENDPOINT)
_RAGS_IMPORT_ERROR = None if _RAGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rags adapter"
)


_logger = logging.getLogger("oktimas.rags")


def is_rags_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGS_AVAILABLE


def rags_memory_add(text: str, namespace: str = "rags") -> str:
    """Store a note in the OKTIMAS memory layer under the Rags namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rags_memory_search(query: str, namespace: str = "rags", k: int = 3) -> list:
    """Search OKTIMAS memory for Rags notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rags_get_info() -> dict:
    """Return Rags integration info for discovery/registry."""
    return {
        "name": "Rags",
        "repo": "https://github.com/run-llama/rags",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAGS_AVAILABLE,
        "load_error": _RAGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rags_available",
            "rags_memory_add",
            "rags_memory_search",
        ],
    }


__all__ = [
    "is_rags_available",
    "rags_memory_add",
    "rags_memory_search",
    "rags_get_info",
]

if _RAGS_AVAILABLE:
    _logger.info("Rags adapter configured")
else:
    _logger.debug("Rags adapter not configured")

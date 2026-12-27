"""Dedoc integration for OKTIMAS.

Dedoc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ispras/dedoc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEDOC_URL',)
_DEDOC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEDOC_ENDPOINT = _val
        break
_DEDOC_AVAILABLE = bool(_DEDOC_ENDPOINT)
_DEDOC_IMPORT_ERROR = None if _DEDOC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dedoc adapter"
)


_logger = logging.getLogger("oktimas.dedoc")


def is_dedoc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEDOC_AVAILABLE


def dedoc_memory_add(text: str, namespace: str = "dedoc") -> str:
    """Store a note in the OKTIMAS memory layer under the Dedoc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dedoc_memory_search(query: str, namespace: str = "dedoc", k: int = 3) -> list:
    """Search OKTIMAS memory for Dedoc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dedoc_get_info() -> dict:
    """Return Dedoc integration info for discovery/registry."""
    return {
        "name": "Dedoc",
        "repo": "https://github.com/ispras/dedoc",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEDOC_AVAILABLE,
        "load_error": _DEDOC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dedoc_available",
            "dedoc_memory_add",
            "dedoc_memory_search",
        ],
    }


__all__ = [
    "is_dedoc_available",
    "dedoc_memory_add",
    "dedoc_memory_search",
    "dedoc_get_info",
]

if _DEDOC_AVAILABLE:
    _logger.info("Dedoc adapter configured")
else:
    _logger.debug("Dedoc adapter not configured")

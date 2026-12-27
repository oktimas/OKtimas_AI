"""Neko integration for OKTIMAS.

Neko (unverified) [62] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/m1k1o/neko

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEKO_URL',)
_NEKO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEKO_ENDPOINT = _val
        break
_NEKO_AVAILABLE = bool(_NEKO_ENDPOINT)
_NEKO_IMPORT_ERROR = None if _NEKO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neko adapter"
)


_logger = logging.getLogger("oktimas.neko")


def is_neko_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEKO_AVAILABLE


def neko_memory_add(text: str, namespace: str = "neko") -> str:
    """Store a note in the OKTIMAS memory layer under the Neko namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neko_memory_search(query: str, namespace: str = "neko", k: int = 3) -> list:
    """Search OKTIMAS memory for Neko notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neko_get_info() -> dict:
    """Return Neko integration info for discovery/registry."""
    return {
        "name": "Neko",
        "repo": "https://github.com/m1k1o/neko",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEKO_AVAILABLE,
        "load_error": _NEKO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neko_available",
            "neko_memory_add",
            "neko_memory_search",
        ],
    }


__all__ = [
    "is_neko_available",
    "neko_memory_add",
    "neko_memory_search",
    "neko_get_info",
]

if _NEKO_AVAILABLE:
    _logger.info("Neko adapter configured")
else:
    _logger.debug("Neko adapter not configured")

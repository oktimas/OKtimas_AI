"""Kami integration for OKTIMAS.

Kami (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tw93/Kami

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KAMI_URL',)
_KAMI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KAMI_ENDPOINT = _val
        break
_KAMI_AVAILABLE = bool(_KAMI_ENDPOINT)
_KAMI_IMPORT_ERROR = None if _KAMI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kami adapter"
)


_logger = logging.getLogger("oktimas.kami")


def is_kami_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KAMI_AVAILABLE


def kami_memory_add(text: str, namespace: str = "kami") -> str:
    """Store a note in the OKTIMAS memory layer under the Kami namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kami_memory_search(query: str, namespace: str = "kami", k: int = 3) -> list:
    """Search OKTIMAS memory for Kami notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kami_get_info() -> dict:
    """Return Kami integration info for discovery/registry."""
    return {
        "name": "Kami",
        "repo": "https://github.com/tw93/Kami",
        "license": "unverified",
        "kind": "adapter",
        "available": _KAMI_AVAILABLE,
        "load_error": _KAMI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kami_available",
            "kami_memory_add",
            "kami_memory_search",
        ],
    }


__all__ = [
    "is_kami_available",
    "kami_memory_add",
    "kami_memory_search",
    "kami_get_info",
]

if _KAMI_AVAILABLE:
    _logger.info("Kami adapter configured")
else:
    _logger.debug("Kami adapter not configured")

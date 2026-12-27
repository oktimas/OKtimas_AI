"""Mika integration for OKTIMAS.

Mika (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wangzan101/mika

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIKA_URL',)
_MIKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIKA_ENDPOINT = _val
        break
_MIKA_AVAILABLE = bool(_MIKA_ENDPOINT)
_MIKA_IMPORT_ERROR = None if _MIKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mika adapter"
)


_logger = logging.getLogger("oktimas.mika")


def is_mika_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIKA_AVAILABLE


def mika_memory_add(text: str, namespace: str = "mika") -> str:
    """Store a note in the OKTIMAS memory layer under the Mika namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mika_memory_search(query: str, namespace: str = "mika", k: int = 3) -> list:
    """Search OKTIMAS memory for Mika notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mika_get_info() -> dict:
    """Return Mika integration info for discovery/registry."""
    return {
        "name": "Mika",
        "repo": "https://github.com/wangzan101/mika",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIKA_AVAILABLE,
        "load_error": _MIKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mika_available",
            "mika_memory_add",
            "mika_memory_search",
        ],
    }


__all__ = [
    "is_mika_available",
    "mika_memory_add",
    "mika_memory_search",
    "mika_get_info",
]

if _MIKA_AVAILABLE:
    _logger.info("Mika adapter configured")
else:
    _logger.debug("Mika adapter not configured")

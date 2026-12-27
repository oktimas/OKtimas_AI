"""Zerox integration for OKTIMAS.

Zerox (unverified) [113] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getomni-ai/zerox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEROX_URL',)
_ZEROX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEROX_ENDPOINT = _val
        break
_ZEROX_AVAILABLE = bool(_ZEROX_ENDPOINT)
_ZEROX_IMPORT_ERROR = None if _ZEROX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zerox adapter"
)


_logger = logging.getLogger("oktimas.zerox")


def is_zerox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEROX_AVAILABLE


def zerox_memory_add(text: str, namespace: str = "zerox") -> str:
    """Store a note in the OKTIMAS memory layer under the Zerox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zerox_memory_search(query: str, namespace: str = "zerox", k: int = 3) -> list:
    """Search OKTIMAS memory for Zerox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zerox_get_info() -> dict:
    """Return Zerox integration info for discovery/registry."""
    return {
        "name": "Zerox",
        "repo": "https://github.com/getomni-ai/zerox",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEROX_AVAILABLE,
        "load_error": _ZEROX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zerox_available",
            "zerox_memory_add",
            "zerox_memory_search",
        ],
    }


__all__ = [
    "is_zerox_available",
    "zerox_memory_add",
    "zerox_memory_search",
    "zerox_get_info",
]

if _ZEROX_AVAILABLE:
    _logger.info("Zerox adapter configured")
else:
    _logger.debug("Zerox adapter not configured")

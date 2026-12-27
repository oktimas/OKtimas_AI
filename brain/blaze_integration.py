"""Blaze integration for OKTIMAS.

Blaze (unverified) [956] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samply/blaze

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BLAZE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLAZE_ENDPOINT = _val
        break
_BLAZE_AVAILABLE = bool(_BLAZE_ENDPOINT)
_BLAZE_IMPORT_ERROR = None if _BLAZE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Blaze adapter"
)


_logger = logging.getLogger("oktimas.blaze")


def is_blaze_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLAZE_AVAILABLE


def blaze_memory_add(text: str, namespace: str = "blaze") -> str:
    """Store a note in the OKTIMAS memory layer under the Blaze namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blaze_memory_search(query: str, namespace: str = "blaze", k: int = 3) -> list:
    """Search OKTIMAS memory for Blaze notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blaze_get_info() -> dict:
    """Return Blaze integration info for discovery/registry."""
    return {
        "name": "Blaze",
        "repo": "https://github.com/samply/blaze",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLAZE_AVAILABLE,
        "load_error": _BLAZE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blaze_available",
            "blaze_memory_add",
            "blaze_memory_search",
        ],
    }


__all__ = [
    "is_blaze_available",
    "blaze_memory_add",
    "blaze_memory_search",
    "blaze_get_info",
]

if _BLAZE_AVAILABLE:
    _logger.info("Blaze adapter configured")
else:
    _logger.debug("Blaze adapter not configured")

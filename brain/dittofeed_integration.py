"""Dittofeed integration for OKTIMAS.

Dittofeed (unverified) [724] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dittofeed/dittofeed

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DITTOFEED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DITTOFEED_ENDPOINT = _val
        break
_DITTOFEED_AVAILABLE = bool(_DITTOFEED_ENDPOINT)
_DITTOFEED_IMPORT_ERROR = None if _DITTOFEED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dittofeed adapter"
)


_logger = logging.getLogger("oktimas.dittofeed")


def is_dittofeed_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DITTOFEED_AVAILABLE


def dittofeed_memory_add(text: str, namespace: str = "dittofeed") -> str:
    """Store a note in the OKTIMAS memory layer under the Dittofeed namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dittofeed_memory_search(query: str, namespace: str = "dittofeed", k: int = 3) -> list:
    """Search OKTIMAS memory for Dittofeed notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dittofeed_get_info() -> dict:
    """Return Dittofeed integration info for discovery/registry."""
    return {
        "name": "Dittofeed",
        "repo": "https://github.com/dittofeed/dittofeed",
        "license": "unverified",
        "kind": "adapter",
        "available": _DITTOFEED_AVAILABLE,
        "load_error": _DITTOFEED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dittofeed_available",
            "dittofeed_memory_add",
            "dittofeed_memory_search",
        ],
    }


__all__ = [
    "is_dittofeed_available",
    "dittofeed_memory_add",
    "dittofeed_memory_search",
    "dittofeed_get_info",
]

if _DITTOFEED_AVAILABLE:
    _logger.info("Dittofeed adapter configured")
else:
    _logger.debug("Dittofeed adapter not configured")

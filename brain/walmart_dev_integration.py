"""Walmart Dev integration for OKTIMAS.

Walmart Dev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/walmart/walmart-dev-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WALMART_DEV_URL',)
_WALMART_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WALMART_DEV_ENDPOINT = _val
        break
_WALMART_DEV_AVAILABLE = bool(_WALMART_DEV_ENDPOINT)
_WALMART_DEV_IMPORT_ERROR = None if _WALMART_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Walmart Dev adapter"
)


_logger = logging.getLogger("oktimas.walmart_dev")


def is_walmart_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WALMART_DEV_AVAILABLE


def walmart_dev_memory_add(text: str, namespace: str = "walmart_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the Walmart Dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def walmart_dev_memory_search(query: str, namespace: str = "walmart_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for Walmart Dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def walmart_dev_get_info() -> dict:
    """Return Walmart Dev integration info for discovery/registry."""
    return {
        "name": "Walmart Dev",
        "repo": "https://github.com/walmart/walmart-dev-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WALMART_DEV_AVAILABLE,
        "load_error": _WALMART_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_walmart_dev_available",
            "walmart_dev_memory_add",
            "walmart_dev_memory_search",
        ],
    }


__all__ = [
    "is_walmart_dev_available",
    "walmart_dev_memory_add",
    "walmart_dev_memory_search",
    "walmart_dev_get_info",
]

if _WALMART_DEV_AVAILABLE:
    _logger.info("Walmart Dev adapter configured")
else:
    _logger.debug("Walmart Dev adapter not configured")

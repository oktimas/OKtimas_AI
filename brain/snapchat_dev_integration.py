"""Snapchat Dev integration for OKTIMAS.

Snapchat Dev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snapchat/snapchat-dev-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SNAPCHAT_DEV_URL',)
_SNAPCHAT_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SNAPCHAT_DEV_ENDPOINT = _val
        break
_SNAPCHAT_DEV_AVAILABLE = bool(_SNAPCHAT_DEV_ENDPOINT)
_SNAPCHAT_DEV_IMPORT_ERROR = None if _SNAPCHAT_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Snapchat Dev adapter"
)


_logger = logging.getLogger("oktimas.snapchat_dev")


def is_snapchat_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SNAPCHAT_DEV_AVAILABLE


def snapchat_dev_memory_add(text: str, namespace: str = "snapchat_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the Snapchat Dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snapchat_dev_memory_search(query: str, namespace: str = "snapchat_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for Snapchat Dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snapchat_dev_get_info() -> dict:
    """Return Snapchat Dev integration info for discovery/registry."""
    return {
        "name": "Snapchat Dev",
        "repo": "https://github.com/snapchat/snapchat-dev-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SNAPCHAT_DEV_AVAILABLE,
        "load_error": _SNAPCHAT_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_snapchat_dev_available",
            "snapchat_dev_memory_add",
            "snapchat_dev_memory_search",
        ],
    }


__all__ = [
    "is_snapchat_dev_available",
    "snapchat_dev_memory_add",
    "snapchat_dev_memory_search",
    "snapchat_dev_get_info",
]

if _SNAPCHAT_DEV_AVAILABLE:
    _logger.info("Snapchat Dev adapter configured")
else:
    _logger.debug("Snapchat Dev adapter not configured")

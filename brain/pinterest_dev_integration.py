"""Pinterest Dev integration for OKTIMAS.

Pinterest Dev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pinterest/pinterest-dev-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PINTEREST_DEV_URL',)
_PINTEREST_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PINTEREST_DEV_ENDPOINT = _val
        break
_PINTEREST_DEV_AVAILABLE = bool(_PINTEREST_DEV_ENDPOINT)
_PINTEREST_DEV_IMPORT_ERROR = None if _PINTEREST_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pinterest Dev adapter"
)


_logger = logging.getLogger("oktimas.pinterest_dev")


def is_pinterest_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PINTEREST_DEV_AVAILABLE


def pinterest_dev_memory_add(text: str, namespace: str = "pinterest_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the Pinterest Dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pinterest_dev_memory_search(query: str, namespace: str = "pinterest_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for Pinterest Dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pinterest_dev_get_info() -> dict:
    """Return Pinterest Dev integration info for discovery/registry."""
    return {
        "name": "Pinterest Dev",
        "repo": "https://github.com/pinterest/pinterest-dev-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PINTEREST_DEV_AVAILABLE,
        "load_error": _PINTEREST_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pinterest_dev_available",
            "pinterest_dev_memory_add",
            "pinterest_dev_memory_search",
        ],
    }


__all__ = [
    "is_pinterest_dev_available",
    "pinterest_dev_memory_add",
    "pinterest_dev_memory_search",
    "pinterest_dev_get_info",
]

if _PINTEREST_DEV_AVAILABLE:
    _logger.info("Pinterest Dev adapter configured")
else:
    _logger.debug("Pinterest Dev adapter not configured")

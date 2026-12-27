"""free-for-dev integration for OKTIMAS.

free-for-dev (unverified) [1338] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ripienaar/free-for-dev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREE_FOR_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREE_FOR_DEV_ENDPOINT = _val
        break
_FREE_FOR_DEV_AVAILABLE = bool(_FREE_FOR_DEV_ENDPOINT)
_FREE_FOR_DEV_IMPORT_ERROR = None if _FREE_FOR_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the free-for-dev adapter"
)


_logger = logging.getLogger("oktimas.free_for_dev")


def is_free_for_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREE_FOR_DEV_AVAILABLE


def free_for_dev_memory_add(text: str, namespace: str = "free_for_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the free-for-dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def free_for_dev_memory_search(query: str, namespace: str = "free_for_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for free-for-dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def free_for_dev_get_info() -> dict:
    """Return free-for-dev integration info for discovery/registry."""
    return {
        "name": "free-for-dev",
        "repo": "https://github.com/ripienaar/free-for-dev",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREE_FOR_DEV_AVAILABLE,
        "load_error": _FREE_FOR_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_free_for_dev_available",
            "free_for_dev_memory_add",
            "free_for_dev_memory_search",
        ],
    }


__all__ = [
    "is_free_for_dev_available",
    "free_for_dev_memory_add",
    "free_for_dev_memory_search",
    "free_for_dev_get_info",
]

if _FREE_FOR_DEV_AVAILABLE:
    _logger.info("free-for-dev adapter configured")
else:
    _logger.debug("free-for-dev adapter not configured")

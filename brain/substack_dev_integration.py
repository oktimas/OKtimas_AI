"""Substack Dev integration for OKTIMAS.

Substack Dev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/substack/substack-dev-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_DEV_URL',)
_SUBSTACK_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_DEV_ENDPOINT = _val
        break
_SUBSTACK_DEV_AVAILABLE = bool(_SUBSTACK_DEV_ENDPOINT)
_SUBSTACK_DEV_IMPORT_ERROR = None if _SUBSTACK_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack Dev adapter"
)


_logger = logging.getLogger("oktimas.substack_dev")


def is_substack_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_DEV_AVAILABLE


def substack_dev_memory_add(text: str, namespace: str = "substack_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack Dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_dev_memory_search(query: str, namespace: str = "substack_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack Dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_dev_get_info() -> dict:
    """Return Substack Dev integration info for discovery/registry."""
    return {
        "name": "Substack Dev",
        "repo": "https://github.com/substack/substack-dev-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_DEV_AVAILABLE,
        "load_error": _SUBSTACK_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_dev_available",
            "substack_dev_memory_add",
            "substack_dev_memory_search",
        ],
    }


__all__ = [
    "is_substack_dev_available",
    "substack_dev_memory_add",
    "substack_dev_memory_search",
    "substack_dev_get_info",
]

if _SUBSTACK_DEV_AVAILABLE:
    _logger.info("Substack Dev adapter configured")
else:
    _logger.debug("Substack Dev adapter not configured")

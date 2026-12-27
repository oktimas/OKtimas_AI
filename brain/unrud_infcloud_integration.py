"""Unrud/InfCloud integration for OKTIMAS.

Unrud/InfCloud (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Unrud/InfCloud

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNRUD_INFCLOUD_URL',)
_UNRUD_INFCLOUD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNRUD_INFCLOUD_ENDPOINT = _val
        break
_UNRUD_INFCLOUD_AVAILABLE = bool(_UNRUD_INFCLOUD_ENDPOINT)
_UNRUD_INFCLOUD_IMPORT_ERROR = None if _UNRUD_INFCLOUD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unrud/InfCloud adapter"
)


_logger = logging.getLogger("oktimas.unrud_infcloud")


def is_unrud_infcloud_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNRUD_INFCLOUD_AVAILABLE


def unrud_infcloud_memory_add(text: str, namespace: str = "unrud_infcloud") -> str:
    """Store a note in the OKTIMAS memory layer under the Unrud/InfCloud namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unrud_infcloud_memory_search(query: str, namespace: str = "unrud_infcloud", k: int = 3) -> list:
    """Search OKTIMAS memory for Unrud/InfCloud notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unrud_infcloud_get_info() -> dict:
    """Return Unrud/InfCloud integration info for discovery/registry."""
    return {
        "name": "Unrud/InfCloud",
        "repo": "https://github.com/Unrud/InfCloud",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNRUD_INFCLOUD_AVAILABLE,
        "load_error": _UNRUD_INFCLOUD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unrud_infcloud_available",
            "unrud_infcloud_memory_add",
            "unrud_infcloud_memory_search",
        ],
    }


__all__ = [
    "is_unrud_infcloud_available",
    "unrud_infcloud_memory_add",
    "unrud_infcloud_memory_search",
    "unrud_infcloud_get_info",
]

if _UNRUD_INFCLOUD_AVAILABLE:
    _logger.info("Unrud/InfCloud adapter configured")
else:
    _logger.debug("Unrud/InfCloud adapter not configured")

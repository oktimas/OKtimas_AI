"""Shopware integration for OKTIMAS.

Shopware (unverified) [636] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shopware/shopware

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SHOPWARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHOPWARE_ENDPOINT = _val
        break
_SHOPWARE_AVAILABLE = bool(_SHOPWARE_ENDPOINT)
_SHOPWARE_IMPORT_ERROR = None if _SHOPWARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Shopware adapter"
)


_logger = logging.getLogger("oktimas.shopware")


def is_shopware_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHOPWARE_AVAILABLE


def shopware_memory_add(text: str, namespace: str = "shopware") -> str:
    """Store a note in the OKTIMAS memory layer under the Shopware namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shopware_memory_search(query: str, namespace: str = "shopware", k: int = 3) -> list:
    """Search OKTIMAS memory for Shopware notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shopware_get_info() -> dict:
    """Return Shopware integration info for discovery/registry."""
    return {
        "name": "Shopware",
        "repo": "https://github.com/shopware/shopware",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHOPWARE_AVAILABLE,
        "load_error": _SHOPWARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shopware_available",
            "shopware_memory_add",
            "shopware_memory_search",
        ],
    }


__all__ = [
    "is_shopware_available",
    "shopware_memory_add",
    "shopware_memory_search",
    "shopware_get_info",
]

if _SHOPWARE_AVAILABLE:
    _logger.info("Shopware adapter configured")
else:
    _logger.debug("Shopware adapter not configured")

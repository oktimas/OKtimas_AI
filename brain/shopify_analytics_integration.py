"""Shopify Analytics integration for OKTIMAS.

Shopify Analytics (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bluemax713/shopify-analytics-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHOPIFY_ANALYTICS_URL',)
_SHOPIFY_ANALYTICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHOPIFY_ANALYTICS_ENDPOINT = _val
        break
_SHOPIFY_ANALYTICS_AVAILABLE = bool(_SHOPIFY_ANALYTICS_ENDPOINT)
_SHOPIFY_ANALYTICS_IMPORT_ERROR = None if _SHOPIFY_ANALYTICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Shopify Analytics adapter"
)


_logger = logging.getLogger("oktimas.shopify_analytics")


def is_shopify_analytics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHOPIFY_ANALYTICS_AVAILABLE


def shopify_analytics_memory_add(text: str, namespace: str = "shopify_analytics") -> str:
    """Store a note in the OKTIMAS memory layer under the Shopify Analytics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shopify_analytics_memory_search(query: str, namespace: str = "shopify_analytics", k: int = 3) -> list:
    """Search OKTIMAS memory for Shopify Analytics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shopify_analytics_get_info() -> dict:
    """Return Shopify Analytics integration info for discovery/registry."""
    return {
        "name": "Shopify Analytics",
        "repo": "https://github.com/bluemax713/shopify-analytics-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHOPIFY_ANALYTICS_AVAILABLE,
        "load_error": _SHOPIFY_ANALYTICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shopify_analytics_available",
            "shopify_analytics_memory_add",
            "shopify_analytics_memory_search",
        ],
    }


__all__ = [
    "is_shopify_analytics_available",
    "shopify_analytics_memory_add",
    "shopify_analytics_memory_search",
    "shopify_analytics_get_info",
]

if _SHOPIFY_ANALYTICS_AVAILABLE:
    _logger.info("Shopify Analytics adapter configured")
else:
    _logger.debug("Shopify Analytics adapter not configured")

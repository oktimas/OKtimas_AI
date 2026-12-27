"""Shopify Ops integration for OKTIMAS.

Shopify Ops (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jpka/shopify-operations-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHOPIFY_OPS_URL',)
_SHOPIFY_OPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHOPIFY_OPS_ENDPOINT = _val
        break
_SHOPIFY_OPS_AVAILABLE = bool(_SHOPIFY_OPS_ENDPOINT)
_SHOPIFY_OPS_IMPORT_ERROR = None if _SHOPIFY_OPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Shopify Ops adapter"
)


_logger = logging.getLogger("oktimas.shopify_ops")


def is_shopify_ops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHOPIFY_OPS_AVAILABLE


def shopify_ops_memory_add(text: str, namespace: str = "shopify_ops") -> str:
    """Store a note in the OKTIMAS memory layer under the Shopify Ops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shopify_ops_memory_search(query: str, namespace: str = "shopify_ops", k: int = 3) -> list:
    """Search OKTIMAS memory for Shopify Ops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shopify_ops_get_info() -> dict:
    """Return Shopify Ops integration info for discovery/registry."""
    return {
        "name": "Shopify Ops",
        "repo": "https://github.com/jpka/shopify-operations-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHOPIFY_OPS_AVAILABLE,
        "load_error": _SHOPIFY_OPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shopify_ops_available",
            "shopify_ops_memory_add",
            "shopify_ops_memory_search",
        ],
    }


__all__ = [
    "is_shopify_ops_available",
    "shopify_ops_memory_add",
    "shopify_ops_memory_search",
    "shopify_ops_get_info",
]

if _SHOPIFY_OPS_AVAILABLE:
    _logger.info("Shopify Ops adapter configured")
else:
    _logger.debug("Shopify Ops adapter not configured")

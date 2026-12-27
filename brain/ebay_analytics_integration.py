"""Ebay Analytics integration for OKTIMAS.

Ebay Analytics (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cdatasoftware/ebay-analytics-mcp-server-by-cdata

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EBAY_ANALYTICS_URL',)
_EBAY_ANALYTICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EBAY_ANALYTICS_ENDPOINT = _val
        break
_EBAY_ANALYTICS_AVAILABLE = bool(_EBAY_ANALYTICS_ENDPOINT)
_EBAY_ANALYTICS_IMPORT_ERROR = None if _EBAY_ANALYTICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ebay Analytics adapter"
)


_logger = logging.getLogger("oktimas.ebay_analytics")


def is_ebay_analytics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EBAY_ANALYTICS_AVAILABLE


def ebay_analytics_memory_add(text: str, namespace: str = "ebay_analytics") -> str:
    """Store a note in the OKTIMAS memory layer under the Ebay Analytics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ebay_analytics_memory_search(query: str, namespace: str = "ebay_analytics", k: int = 3) -> list:
    """Search OKTIMAS memory for Ebay Analytics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ebay_analytics_get_info() -> dict:
    """Return Ebay Analytics integration info for discovery/registry."""
    return {
        "name": "Ebay Analytics",
        "repo": "https://github.com/cdatasoftware/ebay-analytics-mcp-server-by-cdata",
        "license": "unverified",
        "kind": "adapter",
        "available": _EBAY_ANALYTICS_AVAILABLE,
        "load_error": _EBAY_ANALYTICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ebay_analytics_available",
            "ebay_analytics_memory_add",
            "ebay_analytics_memory_search",
        ],
    }


__all__ = [
    "is_ebay_analytics_available",
    "ebay_analytics_memory_add",
    "ebay_analytics_memory_search",
    "ebay_analytics_get_info",
]

if _EBAY_ANALYTICS_AVAILABLE:
    _logger.info("Ebay Analytics adapter configured")
else:
    _logger.debug("Ebay Analytics adapter not configured")

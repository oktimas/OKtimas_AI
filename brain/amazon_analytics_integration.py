"""Amazon Analytics integration for OKTIMAS.

Amazon Analytics (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nova-data-analytics/nova-amazon-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMAZON_ANALYTICS_URL',)
_AMAZON_ANALYTICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMAZON_ANALYTICS_ENDPOINT = _val
        break
_AMAZON_ANALYTICS_AVAILABLE = bool(_AMAZON_ANALYTICS_ENDPOINT)
_AMAZON_ANALYTICS_IMPORT_ERROR = None if _AMAZON_ANALYTICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amazon Analytics adapter"
)


_logger = logging.getLogger("oktimas.amazon_analytics")


def is_amazon_analytics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMAZON_ANALYTICS_AVAILABLE


def amazon_analytics_memory_add(text: str, namespace: str = "amazon_analytics") -> str:
    """Store a note in the OKTIMAS memory layer under the Amazon Analytics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amazon_analytics_memory_search(query: str, namespace: str = "amazon_analytics", k: int = 3) -> list:
    """Search OKTIMAS memory for Amazon Analytics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amazon_analytics_get_info() -> dict:
    """Return Amazon Analytics integration info for discovery/registry."""
    return {
        "name": "Amazon Analytics",
        "repo": "https://github.com/nova-data-analytics/nova-amazon-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMAZON_ANALYTICS_AVAILABLE,
        "load_error": _AMAZON_ANALYTICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amazon_analytics_available",
            "amazon_analytics_memory_add",
            "amazon_analytics_memory_search",
        ],
    }


__all__ = [
    "is_amazon_analytics_available",
    "amazon_analytics_memory_add",
    "amazon_analytics_memory_search",
    "amazon_analytics_get_info",
]

if _AMAZON_ANALYTICS_AVAILABLE:
    _logger.info("Amazon Analytics adapter configured")
else:
    _logger.debug("Amazon Analytics adapter not configured")

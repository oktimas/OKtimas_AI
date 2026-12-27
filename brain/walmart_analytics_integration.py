"""Walmart Analytics integration for OKTIMAS.

Walmart Analytics (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/faith03-hub/walmart-analytics

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WALMART_ANALYTICS_URL',)
_WALMART_ANALYTICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WALMART_ANALYTICS_ENDPOINT = _val
        break
_WALMART_ANALYTICS_AVAILABLE = bool(_WALMART_ANALYTICS_ENDPOINT)
_WALMART_ANALYTICS_IMPORT_ERROR = None if _WALMART_ANALYTICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Walmart Analytics adapter"
)


_logger = logging.getLogger("oktimas.walmart_analytics")


def is_walmart_analytics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WALMART_ANALYTICS_AVAILABLE


def walmart_analytics_memory_add(text: str, namespace: str = "walmart_analytics") -> str:
    """Store a note in the OKTIMAS memory layer under the Walmart Analytics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def walmart_analytics_memory_search(query: str, namespace: str = "walmart_analytics", k: int = 3) -> list:
    """Search OKTIMAS memory for Walmart Analytics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def walmart_analytics_get_info() -> dict:
    """Return Walmart Analytics integration info for discovery/registry."""
    return {
        "name": "Walmart Analytics",
        "repo": "https://github.com/faith03-hub/walmart-analytics",
        "license": "unverified",
        "kind": "adapter",
        "available": _WALMART_ANALYTICS_AVAILABLE,
        "load_error": _WALMART_ANALYTICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_walmart_analytics_available",
            "walmart_analytics_memory_add",
            "walmart_analytics_memory_search",
        ],
    }


__all__ = [
    "is_walmart_analytics_available",
    "walmart_analytics_memory_add",
    "walmart_analytics_memory_search",
    "walmart_analytics_get_info",
]

if _WALMART_ANALYTICS_AVAILABLE:
    _logger.info("Walmart Analytics adapter configured")
else:
    _logger.debug("Walmart Analytics adapter not configured")

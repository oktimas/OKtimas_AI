"""Plausible integration for OKTIMAS.

Plausible (unverified) [731] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plausible/analytics

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ANALYTICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANALYTICS_ENDPOINT = _val
        break
_ANALYTICS_AVAILABLE = bool(_ANALYTICS_ENDPOINT)
_ANALYTICS_IMPORT_ERROR = None if _ANALYTICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Plausible adapter"
)


_logger = logging.getLogger("oktimas.analytics")


def is_analytics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANALYTICS_AVAILABLE


def analytics_memory_add(text: str, namespace: str = "analytics") -> str:
    """Store a note in the OKTIMAS memory layer under the Plausible namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def analytics_memory_search(query: str, namespace: str = "analytics", k: int = 3) -> list:
    """Search OKTIMAS memory for Plausible notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def analytics_get_info() -> dict:
    """Return Plausible integration info for discovery/registry."""
    return {
        "name": "Plausible",
        "repo": "https://github.com/plausible/analytics",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANALYTICS_AVAILABLE,
        "load_error": _ANALYTICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_analytics_available",
            "analytics_memory_add",
            "analytics_memory_search",
        ],
    }


__all__ = [
    "is_analytics_available",
    "analytics_memory_add",
    "analytics_memory_search",
    "analytics_get_info",
]

if _ANALYTICS_AVAILABLE:
    _logger.info("Plausible adapter configured")
else:
    _logger.debug("Plausible adapter not configured")

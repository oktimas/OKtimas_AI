"""HierarchicalForecast integration for OKTIMAS.

HierarchicalForecast (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nixtla/hierarchicalforecast

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIERARCHICALFORECAST_URL',)
_HIERARCHICALFORECAST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIERARCHICALFORECAST_ENDPOINT = _val
        break
_HIERARCHICALFORECAST_AVAILABLE = bool(_HIERARCHICALFORECAST_ENDPOINT)
_HIERARCHICALFORECAST_IMPORT_ERROR = None if _HIERARCHICALFORECAST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HierarchicalForecast adapter"
)


_logger = logging.getLogger("oktimas.hierarchicalforecast")


def is_hierarchicalforecast_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIERARCHICALFORECAST_AVAILABLE


def hierarchicalforecast_memory_add(text: str, namespace: str = "hierarchicalforecast") -> str:
    """Store a note in the OKTIMAS memory layer under the HierarchicalForecast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hierarchicalforecast_memory_search(query: str, namespace: str = "hierarchicalforecast", k: int = 3) -> list:
    """Search OKTIMAS memory for HierarchicalForecast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hierarchicalforecast_get_info() -> dict:
    """Return HierarchicalForecast integration info for discovery/registry."""
    return {
        "name": "HierarchicalForecast",
        "repo": "https://github.com/nixtla/hierarchicalforecast",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIERARCHICALFORECAST_AVAILABLE,
        "load_error": _HIERARCHICALFORECAST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hierarchicalforecast_available",
            "hierarchicalforecast_memory_add",
            "hierarchicalforecast_memory_search",
        ],
    }


__all__ = [
    "is_hierarchicalforecast_available",
    "hierarchicalforecast_memory_add",
    "hierarchicalforecast_memory_search",
    "hierarchicalforecast_get_info",
]

if _HIERARCHICALFORECAST_AVAILABLE:
    _logger.info("HierarchicalForecast adapter configured")
else:
    _logger.debug("HierarchicalForecast adapter not configured")

"""GraphHopper integration for OKTIMAS.

Routing and isochrones API.
https://github.com/graphhopper/graphhopper

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPHHOPPER_BASE_URL',)
_GRAPHHOPPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPHHOPPER_ENDPOINT = _val
        break
_GRAPHHOPPER_AVAILABLE = bool(_GRAPHHOPPER_ENDPOINT)
_GRAPHHOPPER_IMPORT_ERROR = None if _GRAPHHOPPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GraphHopper adapter"
)


_logger = logging.getLogger("oktimas.graphhopper")


def is_graphhopper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPHHOPPER_AVAILABLE


def graphhopper_memory_add(text: str, namespace: str = "graphhopper") -> str:
    """Store a note in the OKTIMAS memory layer under the GraphHopper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphhopper_memory_search(query: str, namespace: str = "graphhopper", k: int = 3) -> list:
    """Search OKTIMAS memory for GraphHopper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphhopper_get_info() -> dict:
    """Return GraphHopper integration info for discovery/registry."""
    return {
        "name": "GraphHopper",
        "repo": "https://github.com/graphhopper/graphhopper",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GRAPHHOPPER_AVAILABLE,
        "load_error": _GRAPHHOPPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graphhopper_available",
            "graphhopper_memory_add",
            "graphhopper_memory_search",
        ],
    }


__all__ = [
    "is_graphhopper_available",
    "graphhopper_memory_add",
    "graphhopper_memory_search",
    "graphhopper_get_info",
]

if _GRAPHHOPPER_AVAILABLE:
    _logger.info("GraphHopper adapter configured")
else:
    _logger.debug("GraphHopper adapter not configured")

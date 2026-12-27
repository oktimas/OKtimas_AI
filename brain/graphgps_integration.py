"""GraphGPS integration for OKTIMAS.

GraphGPS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rampasek/graphgps

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPHGPS_URL',)
_GRAPHGPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPHGPS_ENDPOINT = _val
        break
_GRAPHGPS_AVAILABLE = bool(_GRAPHGPS_ENDPOINT)
_GRAPHGPS_IMPORT_ERROR = None if _GRAPHGPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GraphGPS adapter"
)


_logger = logging.getLogger("oktimas.graphgps")


def is_graphgps_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPHGPS_AVAILABLE


def graphgps_memory_add(text: str, namespace: str = "graphgps") -> str:
    """Store a note in the OKTIMAS memory layer under the GraphGPS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphgps_memory_search(query: str, namespace: str = "graphgps", k: int = 3) -> list:
    """Search OKTIMAS memory for GraphGPS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphgps_get_info() -> dict:
    """Return GraphGPS integration info for discovery/registry."""
    return {
        "name": "GraphGPS",
        "repo": "https://github.com/rampasek/graphgps",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAPHGPS_AVAILABLE,
        "load_error": _GRAPHGPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graphgps_available",
            "graphgps_memory_add",
            "graphgps_memory_search",
        ],
    }


__all__ = [
    "is_graphgps_available",
    "graphgps_memory_add",
    "graphgps_memory_search",
    "graphgps_get_info",
]

if _GRAPHGPS_AVAILABLE:
    _logger.info("GraphGPS adapter configured")
else:
    _logger.debug("GraphGPS adapter not configured")

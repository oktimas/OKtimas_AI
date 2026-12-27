"""OceanParcels/parcels integration for OKTIMAS.

OceanParcels/parcels (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OceanParcels/parcels

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCEANPARCELS_PARCELS_URL',)
_OCEANPARCELS_PARCELS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCEANPARCELS_PARCELS_ENDPOINT = _val
        break
_OCEANPARCELS_PARCELS_AVAILABLE = bool(_OCEANPARCELS_PARCELS_ENDPOINT)
_OCEANPARCELS_PARCELS_IMPORT_ERROR = None if _OCEANPARCELS_PARCELS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OceanParcels/parcels adapter"
)


_logger = logging.getLogger("oktimas.oceanparcels_parcels")


def is_oceanparcels_parcels_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCEANPARCELS_PARCELS_AVAILABLE


def oceanparcels_parcels_memory_add(text: str, namespace: str = "oceanparcels_parcels") -> str:
    """Store a note in the OKTIMAS memory layer under the OceanParcels/parcels namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oceanparcels_parcels_memory_search(query: str, namespace: str = "oceanparcels_parcels", k: int = 3) -> list:
    """Search OKTIMAS memory for OceanParcels/parcels notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oceanparcels_parcels_get_info() -> dict:
    """Return OceanParcels/parcels integration info for discovery/registry."""
    return {
        "name": "OceanParcels/parcels",
        "repo": "https://github.com/OceanParcels/parcels",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCEANPARCELS_PARCELS_AVAILABLE,
        "load_error": _OCEANPARCELS_PARCELS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oceanparcels_parcels_available",
            "oceanparcels_parcels_memory_add",
            "oceanparcels_parcels_memory_search",
        ],
    }


__all__ = [
    "is_oceanparcels_parcels_available",
    "oceanparcels_parcels_memory_add",
    "oceanparcels_parcels_memory_search",
    "oceanparcels_parcels_get_info",
]

if _OCEANPARCELS_PARCELS_AVAILABLE:
    _logger.info("OceanParcels/parcels adapter configured")
else:
    _logger.debug("OceanParcels/parcels adapter not configured")

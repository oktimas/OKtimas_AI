"""mitre-atlas-data integration for OKTIMAS.

mitre-atlas-data (unverified) [1495] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mitre-atlas/atlas-data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ATLAS_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATLAS_DATA_ENDPOINT = _val
        break
_ATLAS_DATA_AVAILABLE = bool(_ATLAS_DATA_ENDPOINT)
_ATLAS_DATA_IMPORT_ERROR = None if _ATLAS_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mitre-atlas-data adapter"
)


_logger = logging.getLogger("oktimas.atlas_data")


def is_atlas_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATLAS_DATA_AVAILABLE


def atlas_data_memory_add(text: str, namespace: str = "atlas_data") -> str:
    """Store a note in the OKTIMAS memory layer under the mitre-atlas-data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atlas_data_memory_search(query: str, namespace: str = "atlas_data", k: int = 3) -> list:
    """Search OKTIMAS memory for mitre-atlas-data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atlas_data_get_info() -> dict:
    """Return mitre-atlas-data integration info for discovery/registry."""
    return {
        "name": "mitre-atlas-data",
        "repo": "https://github.com/mitre-atlas/atlas-data",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATLAS_DATA_AVAILABLE,
        "load_error": _ATLAS_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atlas_data_available",
            "atlas_data_memory_add",
            "atlas_data_memory_search",
        ],
    }


__all__ = [
    "is_atlas_data_available",
    "atlas_data_memory_add",
    "atlas_data_memory_search",
    "atlas_data_get_info",
]

if _ATLAS_DATA_AVAILABLE:
    _logger.info("mitre-atlas-data adapter configured")
else:
    _logger.debug("mitre-atlas-data adapter not configured")

"""OpenRepair/data integration for OKTIMAS.

OpenRepair/data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenRepair/data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENREPAIR_DATA_URL',)
_OPENREPAIR_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENREPAIR_DATA_ENDPOINT = _val
        break
_OPENREPAIR_DATA_AVAILABLE = bool(_OPENREPAIR_DATA_ENDPOINT)
_OPENREPAIR_DATA_IMPORT_ERROR = None if _OPENREPAIR_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenRepair/data adapter"
)


_logger = logging.getLogger("oktimas.openrepair_data")


def is_openrepair_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENREPAIR_DATA_AVAILABLE


def openrepair_data_memory_add(text: str, namespace: str = "openrepair_data") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenRepair/data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openrepair_data_memory_search(query: str, namespace: str = "openrepair_data", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenRepair/data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openrepair_data_get_info() -> dict:
    """Return OpenRepair/data integration info for discovery/registry."""
    return {
        "name": "OpenRepair/data",
        "repo": "https://github.com/OpenRepair/data",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENREPAIR_DATA_AVAILABLE,
        "load_error": _OPENREPAIR_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openrepair_data_available",
            "openrepair_data_memory_add",
            "openrepair_data_memory_search",
        ],
    }


__all__ = [
    "is_openrepair_data_available",
    "openrepair_data_memory_add",
    "openrepair_data_memory_search",
    "openrepair_data_get_info",
]

if _OPENREPAIR_DATA_AVAILABLE:
    _logger.info("OpenRepair/data adapter configured")
else:
    _logger.debug("OpenRepair/data adapter not configured")

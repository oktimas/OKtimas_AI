"""qgis/QGIS integration for OKTIMAS.

qgis/QGIS (unverified) [1287] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qgis/QGIS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QGIS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QGIS_2_ENDPOINT = _val
        break
_QGIS_2_AVAILABLE = bool(_QGIS_2_ENDPOINT)
_QGIS_2_IMPORT_ERROR = None if _QGIS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qgis/QGIS adapter"
)


_logger = logging.getLogger("oktimas.qgis_2")


def is_qgis_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QGIS_2_AVAILABLE


def qgis_2_memory_add(text: str, namespace: str = "qgis_2") -> str:
    """Store a note in the OKTIMAS memory layer under the qgis/QGIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qgis_2_memory_search(query: str, namespace: str = "qgis_2", k: int = 3) -> list:
    """Search OKTIMAS memory for qgis/QGIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qgis_2_get_info() -> dict:
    """Return qgis/QGIS integration info for discovery/registry."""
    return {
        "name": "qgis/QGIS",
        "repo": "https://github.com/qgis/QGIS",
        "license": "unverified",
        "kind": "adapter",
        "available": _QGIS_2_AVAILABLE,
        "load_error": _QGIS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qgis_2_available",
            "qgis_2_memory_add",
            "qgis_2_memory_search",
        ],
    }


__all__ = [
    "is_qgis_2_available",
    "qgis_2_memory_add",
    "qgis_2_memory_search",
    "qgis_2_get_info",
]

if _QGIS_2_AVAILABLE:
    _logger.info("qgis/QGIS adapter configured")
else:
    _logger.debug("qgis/QGIS adapter not configured")

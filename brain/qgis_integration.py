"""QGIS integration for OKTIMAS.

QGIS (unverified) [784] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qgis/QGIS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QGIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QGIS_ENDPOINT = _val
        break
_QGIS_AVAILABLE = bool(_QGIS_ENDPOINT)
_QGIS_IMPORT_ERROR = None if _QGIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the QGIS adapter"
)


_logger = logging.getLogger("oktimas.qgis")


def is_qgis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QGIS_AVAILABLE


def qgis_memory_add(text: str, namespace: str = "qgis") -> str:
    """Store a note in the OKTIMAS memory layer under the QGIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qgis_memory_search(query: str, namespace: str = "qgis", k: int = 3) -> list:
    """Search OKTIMAS memory for QGIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qgis_get_info() -> dict:
    """Return QGIS integration info for discovery/registry."""
    return {
        "name": "QGIS",
        "repo": "https://github.com/qgis/QGIS",
        "license": "unverified",
        "kind": "adapter",
        "available": _QGIS_AVAILABLE,
        "load_error": _QGIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qgis_available",
            "qgis_memory_add",
            "qgis_memory_search",
        ],
    }


__all__ = [
    "is_qgis_available",
    "qgis_memory_add",
    "qgis_memory_search",
    "qgis_get_info",
]

if _QGIS_AVAILABLE:
    _logger.info("QGIS adapter configured")
else:
    _logger.debug("QGIS adapter not configured")

"""Dolibarr integration for OKTIMAS.

ERP/CRM REST API.
https://github.com/Dolibarr/dolibarr

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOLIBARR_BASE_URL',)
_DOLIBARR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOLIBARR_ENDPOINT = _val
        break
_DOLIBARR_AVAILABLE = bool(_DOLIBARR_ENDPOINT)
_DOLIBARR_IMPORT_ERROR = None if _DOLIBARR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dolibarr adapter"
)


_logger = logging.getLogger("oktimas.dolibarr")


def is_dolibarr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOLIBARR_AVAILABLE


def dolibarr_memory_add(text: str, namespace: str = "dolibarr") -> str:
    """Store a note in the OKTIMAS memory layer under the Dolibarr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dolibarr_memory_search(query: str, namespace: str = "dolibarr", k: int = 3) -> list:
    """Search OKTIMAS memory for Dolibarr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dolibarr_get_info() -> dict:
    """Return Dolibarr integration info for discovery/registry."""
    return {
        "name": "Dolibarr",
        "repo": "https://github.com/Dolibarr/dolibarr",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _DOLIBARR_AVAILABLE,
        "load_error": _DOLIBARR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dolibarr_available",
            "dolibarr_memory_add",
            "dolibarr_memory_search",
        ],
    }


__all__ = [
    "is_dolibarr_available",
    "dolibarr_memory_add",
    "dolibarr_memory_search",
    "dolibarr_get_info",
]

if _DOLIBARR_AVAILABLE:
    _logger.info("Dolibarr adapter configured")
else:
    _logger.debug("Dolibarr adapter not configured")

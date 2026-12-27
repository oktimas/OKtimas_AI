"""Unidata/MetPy integration for OKTIMAS.

Unidata/MetPy (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unidata/metpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNIDATA_METPY_URL',)
_UNIDATA_METPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNIDATA_METPY_ENDPOINT = _val
        break
_UNIDATA_METPY_AVAILABLE = bool(_UNIDATA_METPY_ENDPOINT)
_UNIDATA_METPY_IMPORT_ERROR = None if _UNIDATA_METPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unidata/MetPy adapter"
)


_logger = logging.getLogger("oktimas.unidata_metpy")


def is_unidata_metpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNIDATA_METPY_AVAILABLE


def unidata_metpy_memory_add(text: str, namespace: str = "unidata_metpy") -> str:
    """Store a note in the OKTIMAS memory layer under the Unidata/MetPy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unidata_metpy_memory_search(query: str, namespace: str = "unidata_metpy", k: int = 3) -> list:
    """Search OKTIMAS memory for Unidata/MetPy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unidata_metpy_get_info() -> dict:
    """Return Unidata/MetPy integration info for discovery/registry."""
    return {
        "name": "Unidata/MetPy",
        "repo": "https://github.com/unidata/metpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNIDATA_METPY_AVAILABLE,
        "load_error": _UNIDATA_METPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unidata_metpy_available",
            "unidata_metpy_memory_add",
            "unidata_metpy_memory_search",
        ],
    }


__all__ = [
    "is_unidata_metpy_available",
    "unidata_metpy_memory_add",
    "unidata_metpy_memory_search",
    "unidata_metpy_get_info",
]

if _UNIDATA_METPY_AVAILABLE:
    _logger.info("Unidata/MetPy adapter configured")
else:
    _logger.debug("Unidata/MetPy adapter not configured")

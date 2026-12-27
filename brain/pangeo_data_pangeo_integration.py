"""pangeo-data/pangeo integration for OKTIMAS.

pangeo-data/pangeo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pangeo-data/pangeo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PANGEO_DATA_PANGEO_URL',)
_PANGEO_DATA_PANGEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PANGEO_DATA_PANGEO_ENDPOINT = _val
        break
_PANGEO_DATA_PANGEO_AVAILABLE = bool(_PANGEO_DATA_PANGEO_ENDPOINT)
_PANGEO_DATA_PANGEO_IMPORT_ERROR = None if _PANGEO_DATA_PANGEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pangeo-data/pangeo adapter"
)


_logger = logging.getLogger("oktimas.pangeo_data_pangeo")


def is_pangeo_data_pangeo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PANGEO_DATA_PANGEO_AVAILABLE


def pangeo_data_pangeo_memory_add(text: str, namespace: str = "pangeo_data_pangeo") -> str:
    """Store a note in the OKTIMAS memory layer under the pangeo-data/pangeo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pangeo_data_pangeo_memory_search(query: str, namespace: str = "pangeo_data_pangeo", k: int = 3) -> list:
    """Search OKTIMAS memory for pangeo-data/pangeo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pangeo_data_pangeo_get_info() -> dict:
    """Return pangeo-data/pangeo integration info for discovery/registry."""
    return {
        "name": "pangeo-data/pangeo",
        "repo": "https://github.com/pangeo-data/pangeo",
        "license": "unverified",
        "kind": "adapter",
        "available": _PANGEO_DATA_PANGEO_AVAILABLE,
        "load_error": _PANGEO_DATA_PANGEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pangeo_data_pangeo_available",
            "pangeo_data_pangeo_memory_add",
            "pangeo_data_pangeo_memory_search",
        ],
    }


__all__ = [
    "is_pangeo_data_pangeo_available",
    "pangeo_data_pangeo_memory_add",
    "pangeo_data_pangeo_memory_search",
    "pangeo_data_pangeo_get_info",
]

if _PANGEO_DATA_PANGEO_AVAILABLE:
    _logger.info("pangeo-data/pangeo adapter configured")
else:
    _logger.debug("pangeo-data/pangeo adapter not configured")

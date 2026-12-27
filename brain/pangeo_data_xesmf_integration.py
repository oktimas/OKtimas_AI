"""pangeo-data/xESMF integration for OKTIMAS.

pangeo-data/xESMF (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pangeo-data/xESMF

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PANGEO_DATA_XESMF_URL',)
_PANGEO_DATA_XESMF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PANGEO_DATA_XESMF_ENDPOINT = _val
        break
_PANGEO_DATA_XESMF_AVAILABLE = bool(_PANGEO_DATA_XESMF_ENDPOINT)
_PANGEO_DATA_XESMF_IMPORT_ERROR = None if _PANGEO_DATA_XESMF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pangeo-data/xESMF adapter"
)


_logger = logging.getLogger("oktimas.pangeo_data_xesmf")


def is_pangeo_data_xesmf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PANGEO_DATA_XESMF_AVAILABLE


def pangeo_data_xesmf_memory_add(text: str, namespace: str = "pangeo_data_xesmf") -> str:
    """Store a note in the OKTIMAS memory layer under the pangeo-data/xESMF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pangeo_data_xesmf_memory_search(query: str, namespace: str = "pangeo_data_xesmf", k: int = 3) -> list:
    """Search OKTIMAS memory for pangeo-data/xESMF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pangeo_data_xesmf_get_info() -> dict:
    """Return pangeo-data/xESMF integration info for discovery/registry."""
    return {
        "name": "pangeo-data/xESMF",
        "repo": "https://github.com/pangeo-data/xESMF",
        "license": "unverified",
        "kind": "adapter",
        "available": _PANGEO_DATA_XESMF_AVAILABLE,
        "load_error": _PANGEO_DATA_XESMF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pangeo_data_xesmf_available",
            "pangeo_data_xesmf_memory_add",
            "pangeo_data_xesmf_memory_search",
        ],
    }


__all__ = [
    "is_pangeo_data_xesmf_available",
    "pangeo_data_xesmf_memory_add",
    "pangeo_data_xesmf_memory_search",
    "pangeo_data_xesmf_get_info",
]

if _PANGEO_DATA_XESMF_AVAILABLE:
    _logger.info("pangeo-data/xESMF adapter configured")
else:
    _logger.debug("pangeo-data/xESMF adapter not configured")

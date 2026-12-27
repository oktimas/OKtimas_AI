"""IQSS/dataverse-uploader integration for OKTIMAS.

IQSS/dataverse-uploader (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IQSS/dataverse-uploader

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IQSS_DATAVERSE_UPLOADER_URL',)
_IQSS_DATAVERSE_UPLOADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IQSS_DATAVERSE_UPLOADER_ENDPOINT = _val
        break
_IQSS_DATAVERSE_UPLOADER_AVAILABLE = bool(_IQSS_DATAVERSE_UPLOADER_ENDPOINT)
_IQSS_DATAVERSE_UPLOADER_IMPORT_ERROR = None if _IQSS_DATAVERSE_UPLOADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IQSS/dataverse-uploader adapter"
)


_logger = logging.getLogger("oktimas.iqss_dataverse_uploader")


def is_iqss_dataverse_uploader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IQSS_DATAVERSE_UPLOADER_AVAILABLE


def iqss_dataverse_uploader_memory_add(text: str, namespace: str = "iqss_dataverse_uploader") -> str:
    """Store a note in the OKTIMAS memory layer under the IQSS/dataverse-uploader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iqss_dataverse_uploader_memory_search(query: str, namespace: str = "iqss_dataverse_uploader", k: int = 3) -> list:
    """Search OKTIMAS memory for IQSS/dataverse-uploader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iqss_dataverse_uploader_get_info() -> dict:
    """Return IQSS/dataverse-uploader integration info for discovery/registry."""
    return {
        "name": "IQSS/dataverse-uploader",
        "repo": "https://github.com/IQSS/dataverse-uploader",
        "license": "unverified",
        "kind": "adapter",
        "available": _IQSS_DATAVERSE_UPLOADER_AVAILABLE,
        "load_error": _IQSS_DATAVERSE_UPLOADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iqss_dataverse_uploader_available",
            "iqss_dataverse_uploader_memory_add",
            "iqss_dataverse_uploader_memory_search",
        ],
    }


__all__ = [
    "is_iqss_dataverse_uploader_available",
    "iqss_dataverse_uploader_memory_add",
    "iqss_dataverse_uploader_memory_search",
    "iqss_dataverse_uploader_get_info",
]

if _IQSS_DATAVERSE_UPLOADER_AVAILABLE:
    _logger.info("IQSS/dataverse-uploader adapter configured")
else:
    _logger.debug("IQSS/dataverse-uploader adapter not configured")

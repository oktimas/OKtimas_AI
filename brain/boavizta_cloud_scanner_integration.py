"""Boavizta/cloud-scanner integration for OKTIMAS.

Boavizta/cloud-scanner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Boavizta/cloud-scanner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOAVIZTA_CLOUD_SCANNER_URL',)
_BOAVIZTA_CLOUD_SCANNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOAVIZTA_CLOUD_SCANNER_ENDPOINT = _val
        break
_BOAVIZTA_CLOUD_SCANNER_AVAILABLE = bool(_BOAVIZTA_CLOUD_SCANNER_ENDPOINT)
_BOAVIZTA_CLOUD_SCANNER_IMPORT_ERROR = None if _BOAVIZTA_CLOUD_SCANNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Boavizta/cloud-scanner adapter"
)


_logger = logging.getLogger("oktimas.boavizta_cloud_scanner")


def is_boavizta_cloud_scanner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOAVIZTA_CLOUD_SCANNER_AVAILABLE


def boavizta_cloud_scanner_memory_add(text: str, namespace: str = "boavizta_cloud_scanner") -> str:
    """Store a note in the OKTIMAS memory layer under the Boavizta/cloud-scanner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boavizta_cloud_scanner_memory_search(query: str, namespace: str = "boavizta_cloud_scanner", k: int = 3) -> list:
    """Search OKTIMAS memory for Boavizta/cloud-scanner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boavizta_cloud_scanner_get_info() -> dict:
    """Return Boavizta/cloud-scanner integration info for discovery/registry."""
    return {
        "name": "Boavizta/cloud-scanner",
        "repo": "https://github.com/Boavizta/cloud-scanner",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOAVIZTA_CLOUD_SCANNER_AVAILABLE,
        "load_error": _BOAVIZTA_CLOUD_SCANNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_boavizta_cloud_scanner_available",
            "boavizta_cloud_scanner_memory_add",
            "boavizta_cloud_scanner_memory_search",
        ],
    }


__all__ = [
    "is_boavizta_cloud_scanner_available",
    "boavizta_cloud_scanner_memory_add",
    "boavizta_cloud_scanner_memory_search",
    "boavizta_cloud_scanner_get_info",
]

if _BOAVIZTA_CLOUD_SCANNER_AVAILABLE:
    _logger.info("Boavizta/cloud-scanner adapter configured")
else:
    _logger.debug("Boavizta/cloud-scanner adapter not configured")

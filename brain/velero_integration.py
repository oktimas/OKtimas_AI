"""Velero integration for OKTIMAS.

Velero (unverified) [388] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/velero-io/velero

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VELERO_URL',)
_VELERO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VELERO_ENDPOINT = _val
        break
_VELERO_AVAILABLE = bool(_VELERO_ENDPOINT)
_VELERO_IMPORT_ERROR = None if _VELERO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Velero adapter"
)


_logger = logging.getLogger("oktimas.velero")


def is_velero_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VELERO_AVAILABLE


def velero_memory_add(text: str, namespace: str = "velero") -> str:
    """Store a note in the OKTIMAS memory layer under the Velero namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def velero_memory_search(query: str, namespace: str = "velero", k: int = 3) -> list:
    """Search OKTIMAS memory for Velero notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def velero_get_info() -> dict:
    """Return Velero integration info for discovery/registry."""
    return {
        "name": "Velero",
        "repo": "https://github.com/velero-io/velero",
        "license": "unverified",
        "kind": "adapter",
        "available": _VELERO_AVAILABLE,
        "load_error": _VELERO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_velero_available",
            "velero_memory_add",
            "velero_memory_search",
        ],
    }


__all__ = [
    "is_velero_available",
    "velero_memory_add",
    "velero_memory_search",
    "velero_get_info",
]

if _VELERO_AVAILABLE:
    _logger.info("Velero adapter configured")
else:
    _logger.debug("Velero adapter not configured")

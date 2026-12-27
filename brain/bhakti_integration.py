"""Bhakti integration for OKTIMAS.

Bhakti (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vortezwohl/bhakti

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BHAKTI_URL',)
_BHAKTI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BHAKTI_ENDPOINT = _val
        break
_BHAKTI_AVAILABLE = bool(_BHAKTI_ENDPOINT)
_BHAKTI_IMPORT_ERROR = None if _BHAKTI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bhakti adapter"
)


_logger = logging.getLogger("oktimas.bhakti")


def is_bhakti_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BHAKTI_AVAILABLE


def bhakti_memory_add(text: str, namespace: str = "bhakti") -> str:
    """Store a note in the OKTIMAS memory layer under the Bhakti namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bhakti_memory_search(query: str, namespace: str = "bhakti", k: int = 3) -> list:
    """Search OKTIMAS memory for Bhakti notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bhakti_get_info() -> dict:
    """Return Bhakti integration info for discovery/registry."""
    return {
        "name": "Bhakti",
        "repo": "https://github.com/vortezwohl/bhakti",
        "license": "unverified",
        "kind": "adapter",
        "available": _BHAKTI_AVAILABLE,
        "load_error": _BHAKTI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bhakti_available",
            "bhakti_memory_add",
            "bhakti_memory_search",
        ],
    }


__all__ = [
    "is_bhakti_available",
    "bhakti_memory_add",
    "bhakti_memory_search",
    "bhakti_get_info",
]

if _BHAKTI_AVAILABLE:
    _logger.info("Bhakti adapter configured")
else:
    _logger.debug("Bhakti adapter not configured")

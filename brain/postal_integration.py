"""Postal integration for OKTIMAS.

Self-hosted mail server admin API.
https://github.com/postalserver/postal

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POSTAL_BASE_URL',)
_POSTAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTAL_ENDPOINT = _val
        break
_POSTAL_AVAILABLE = bool(_POSTAL_ENDPOINT)
_POSTAL_IMPORT_ERROR = None if _POSTAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Postal adapter"
)


_logger = logging.getLogger("oktimas.postal")


def is_postal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTAL_AVAILABLE


def postal_memory_add(text: str, namespace: str = "postal") -> str:
    """Store a note in the OKTIMAS memory layer under the Postal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def postal_memory_search(query: str, namespace: str = "postal", k: int = 3) -> list:
    """Search OKTIMAS memory for Postal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def postal_get_info() -> dict:
    """Return Postal integration info for discovery/registry."""
    return {
        "name": "Postal",
        "repo": "https://github.com/postalserver/postal",
        "license": "MIT",
        "kind": "adapter",
        "available": _POSTAL_AVAILABLE,
        "load_error": _POSTAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_postal_available",
            "postal_memory_add",
            "postal_memory_search",
        ],
    }


__all__ = [
    "is_postal_available",
    "postal_memory_add",
    "postal_memory_search",
    "postal_get_info",
]

if _POSTAL_AVAILABLE:
    _logger.info("Postal adapter configured")
else:
    _logger.debug("Postal adapter not configured")

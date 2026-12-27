"""Medusa integration for OKTIMAS.

Headless commerce backend (Node.js); admin/store REST operations.
https://github.com/medusajs/medusa

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDUSA_BACKEND_URL',)
_MEDUSA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDUSA_ENDPOINT = _val
        break
_MEDUSA_AVAILABLE = bool(_MEDUSA_ENDPOINT)
_MEDUSA_IMPORT_ERROR = None if _MEDUSA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Medusa adapter"
)


_logger = logging.getLogger("oktimas.medusa")


def is_medusa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDUSA_AVAILABLE


def medusa_memory_add(text: str, namespace: str = "medusa") -> str:
    """Store a note in the OKTIMAS memory layer under the Medusa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medusa_memory_search(query: str, namespace: str = "medusa", k: int = 3) -> list:
    """Search OKTIMAS memory for Medusa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medusa_get_info() -> dict:
    """Return Medusa integration info for discovery/registry."""
    return {
        "name": "Medusa",
        "repo": "https://github.com/medusajs/medusa",
        "license": "MIT",
        "kind": "adapter",
        "available": _MEDUSA_AVAILABLE,
        "load_error": _MEDUSA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_medusa_available",
            "medusa_memory_add",
            "medusa_memory_search",
        ],
    }


__all__ = [
    "is_medusa_available",
    "medusa_memory_add",
    "medusa_memory_search",
    "medusa_get_info",
]

if _MEDUSA_AVAILABLE:
    _logger.info("Medusa adapter configured")
else:
    _logger.debug("Medusa adapter not configured")

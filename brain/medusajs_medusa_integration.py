"""medusa integration for OKTIMAS.

medusa (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/medusajs/medusa

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDUSAJS_MEDUSA_URL',)
_MEDUSAJS_MEDUSA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDUSAJS_MEDUSA_ENDPOINT = _val
        break
_MEDUSAJS_MEDUSA_AVAILABLE = bool(_MEDUSAJS_MEDUSA_ENDPOINT)
_MEDUSAJS_MEDUSA_IMPORT_ERROR = None if _MEDUSAJS_MEDUSA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the medusa adapter"
)


_logger = logging.getLogger("oktimas.medusajs_medusa")


def is_medusajs_medusa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDUSAJS_MEDUSA_AVAILABLE


def medusajs_medusa_memory_add(text: str, namespace: str = "medusajs_medusa") -> str:
    """Store a note in the OKTIMAS memory layer under the medusa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medusajs_medusa_memory_search(query: str, namespace: str = "medusajs_medusa", k: int = 3) -> list:
    """Search OKTIMAS memory for medusa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medusajs_medusa_get_info() -> dict:
    """Return medusa integration info for discovery/registry."""
    return {
        "name": "medusa",
        "repo": "https://github.com/medusajs/medusa",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _MEDUSAJS_MEDUSA_AVAILABLE,
        "load_error": _MEDUSAJS_MEDUSA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_medusajs_medusa_available",
            "medusajs_medusa_memory_add",
            "medusajs_medusa_memory_search",
        ],
    }


__all__ = [
    "is_medusajs_medusa_available",
    "medusajs_medusa_memory_add",
    "medusajs_medusa_memory_search",
    "medusajs_medusa_get_info",
]

if _MEDUSAJS_MEDUSA_AVAILABLE:
    _logger.info("medusa adapter configured")
else:
    _logger.debug("medusa adapter not configured")

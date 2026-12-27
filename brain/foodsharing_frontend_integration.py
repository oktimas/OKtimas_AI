"""foodsharing/frontend integration for OKTIMAS.

foodsharing/frontend (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foodsharing/frontend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOODSHARING_FRONTEND_URL',)
_FOODSHARING_FRONTEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOODSHARING_FRONTEND_ENDPOINT = _val
        break
_FOODSHARING_FRONTEND_AVAILABLE = bool(_FOODSHARING_FRONTEND_ENDPOINT)
_FOODSHARING_FRONTEND_IMPORT_ERROR = None if _FOODSHARING_FRONTEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the foodsharing/frontend adapter"
)


_logger = logging.getLogger("oktimas.foodsharing_frontend")


def is_foodsharing_frontend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOODSHARING_FRONTEND_AVAILABLE


def foodsharing_frontend_memory_add(text: str, namespace: str = "foodsharing_frontend") -> str:
    """Store a note in the OKTIMAS memory layer under the foodsharing/frontend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foodsharing_frontend_memory_search(query: str, namespace: str = "foodsharing_frontend", k: int = 3) -> list:
    """Search OKTIMAS memory for foodsharing/frontend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foodsharing_frontend_get_info() -> dict:
    """Return foodsharing/frontend integration info for discovery/registry."""
    return {
        "name": "foodsharing/frontend",
        "repo": "https://github.com/foodsharing/frontend",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOODSHARING_FRONTEND_AVAILABLE,
        "load_error": _FOODSHARING_FRONTEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foodsharing_frontend_available",
            "foodsharing_frontend_memory_add",
            "foodsharing_frontend_memory_search",
        ],
    }


__all__ = [
    "is_foodsharing_frontend_available",
    "foodsharing_frontend_memory_add",
    "foodsharing_frontend_memory_search",
    "foodsharing_frontend_get_info",
]

if _FOODSHARING_FRONTEND_AVAILABLE:
    _logger.info("foodsharing/frontend adapter configured")
else:
    _logger.debug("foodsharing/frontend adapter not configured")

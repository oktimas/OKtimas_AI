"""foodsharing/foodsharing integration for OKTIMAS.

foodsharing/foodsharing (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foodsharing/foodsharing

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOODSHARING_FOODSHARING_URL',)
_FOODSHARING_FOODSHARING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOODSHARING_FOODSHARING_ENDPOINT = _val
        break
_FOODSHARING_FOODSHARING_AVAILABLE = bool(_FOODSHARING_FOODSHARING_ENDPOINT)
_FOODSHARING_FOODSHARING_IMPORT_ERROR = None if _FOODSHARING_FOODSHARING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the foodsharing/foodsharing adapter"
)


_logger = logging.getLogger("oktimas.foodsharing_foodsharing")


def is_foodsharing_foodsharing_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOODSHARING_FOODSHARING_AVAILABLE


def foodsharing_foodsharing_memory_add(text: str, namespace: str = "foodsharing_foodsharing") -> str:
    """Store a note in the OKTIMAS memory layer under the foodsharing/foodsharing namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foodsharing_foodsharing_memory_search(query: str, namespace: str = "foodsharing_foodsharing", k: int = 3) -> list:
    """Search OKTIMAS memory for foodsharing/foodsharing notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foodsharing_foodsharing_get_info() -> dict:
    """Return foodsharing/foodsharing integration info for discovery/registry."""
    return {
        "name": "foodsharing/foodsharing",
        "repo": "https://github.com/foodsharing/foodsharing",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOODSHARING_FOODSHARING_AVAILABLE,
        "load_error": _FOODSHARING_FOODSHARING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foodsharing_foodsharing_available",
            "foodsharing_foodsharing_memory_add",
            "foodsharing_foodsharing_memory_search",
        ],
    }


__all__ = [
    "is_foodsharing_foodsharing_available",
    "foodsharing_foodsharing_memory_add",
    "foodsharing_foodsharing_memory_search",
    "foodsharing_foodsharing_get_info",
]

if _FOODSHARING_FOODSHARING_AVAILABLE:
    _logger.info("foodsharing/foodsharing adapter configured")
else:
    _logger.debug("foodsharing/foodsharing adapter not configured")

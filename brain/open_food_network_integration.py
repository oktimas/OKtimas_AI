"""Open Food Network integration for OKTIMAS.

Open Food Network (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openfoodfoundation/openfoodnetwork

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_FOOD_NETWORK_URL',)
_OPEN_FOOD_NETWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_FOOD_NETWORK_ENDPOINT = _val
        break
_OPEN_FOOD_NETWORK_AVAILABLE = bool(_OPEN_FOOD_NETWORK_ENDPOINT)
_OPEN_FOOD_NETWORK_IMPORT_ERROR = None if _OPEN_FOOD_NETWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Food Network adapter"
)


_logger = logging.getLogger("oktimas.open_food_network")


def is_open_food_network_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_FOOD_NETWORK_AVAILABLE


def open_food_network_memory_add(text: str, namespace: str = "open_food_network") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Food Network namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_food_network_memory_search(query: str, namespace: str = "open_food_network", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Food Network notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_food_network_get_info() -> dict:
    """Return Open Food Network integration info for discovery/registry."""
    return {
        "name": "Open Food Network",
        "repo": "https://github.com/openfoodfoundation/openfoodnetwork",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_FOOD_NETWORK_AVAILABLE,
        "load_error": _OPEN_FOOD_NETWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_food_network_available",
            "open_food_network_memory_add",
            "open_food_network_memory_search",
        ],
    }


__all__ = [
    "is_open_food_network_available",
    "open_food_network_memory_add",
    "open_food_network_memory_search",
    "open_food_network_get_info",
]

if _OPEN_FOOD_NETWORK_AVAILABLE:
    _logger.info("Open Food Network adapter configured")
else:
    _logger.debug("Open Food Network adapter not configured")

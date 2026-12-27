"""EverShop integration for OKTIMAS.

EverShop (unverified) [638] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evershopcommerce/evershop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EVERSHOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVERSHOP_ENDPOINT = _val
        break
_EVERSHOP_AVAILABLE = bool(_EVERSHOP_ENDPOINT)
_EVERSHOP_IMPORT_ERROR = None if _EVERSHOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EverShop adapter"
)


_logger = logging.getLogger("oktimas.evershop")


def is_evershop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVERSHOP_AVAILABLE


def evershop_memory_add(text: str, namespace: str = "evershop") -> str:
    """Store a note in the OKTIMAS memory layer under the EverShop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evershop_memory_search(query: str, namespace: str = "evershop", k: int = 3) -> list:
    """Search OKTIMAS memory for EverShop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evershop_get_info() -> dict:
    """Return EverShop integration info for discovery/registry."""
    return {
        "name": "EverShop",
        "repo": "https://github.com/evershopcommerce/evershop",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVERSHOP_AVAILABLE,
        "load_error": _EVERSHOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evershop_available",
            "evershop_memory_add",
            "evershop_memory_search",
        ],
    }


__all__ = [
    "is_evershop_available",
    "evershop_memory_add",
    "evershop_memory_search",
    "evershop_get_info",
]

if _EVERSHOP_AVAILABLE:
    _logger.info("EverShop adapter configured")
else:
    _logger.debug("EverShop adapter not configured")

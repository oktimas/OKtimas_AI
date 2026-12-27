"""Vane integration for OKTIMAS.

Vane (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/itzcrazykns/vane

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ITZCRAZYKNS_VANE_URL',)
_ITZCRAZYKNS_VANE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ITZCRAZYKNS_VANE_ENDPOINT = _val
        break
_ITZCRAZYKNS_VANE_AVAILABLE = bool(_ITZCRAZYKNS_VANE_ENDPOINT)
_ITZCRAZYKNS_VANE_IMPORT_ERROR = None if _ITZCRAZYKNS_VANE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vane adapter"
)


_logger = logging.getLogger("oktimas.itzcrazykns_vane")


def is_itzcrazykns_vane_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ITZCRAZYKNS_VANE_AVAILABLE


def itzcrazykns_vane_memory_add(text: str, namespace: str = "itzcrazykns_vane") -> str:
    """Store a note in the OKTIMAS memory layer under the Vane namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def itzcrazykns_vane_memory_search(query: str, namespace: str = "itzcrazykns_vane", k: int = 3) -> list:
    """Search OKTIMAS memory for Vane notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def itzcrazykns_vane_get_info() -> dict:
    """Return Vane integration info for discovery/registry."""
    return {
        "name": "Vane",
        "repo": "https://github.com/itzcrazykns/vane",
        "license": "MIT",
        "kind": "adapter",
        "available": _ITZCRAZYKNS_VANE_AVAILABLE,
        "load_error": _ITZCRAZYKNS_VANE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_itzcrazykns_vane_available",
            "itzcrazykns_vane_memory_add",
            "itzcrazykns_vane_memory_search",
        ],
    }


__all__ = [
    "is_itzcrazykns_vane_available",
    "itzcrazykns_vane_memory_add",
    "itzcrazykns_vane_memory_search",
    "itzcrazykns_vane_get_info",
]

if _ITZCRAZYKNS_VANE_AVAILABLE:
    _logger.info("Vane adapter configured")
else:
    _logger.debug("Vane adapter not configured")

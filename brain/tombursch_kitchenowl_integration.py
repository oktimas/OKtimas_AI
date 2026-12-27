"""TomBursch/kitchenowl integration for OKTIMAS.

TomBursch/kitchenowl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TomBursch/kitchenowl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOMBURSCH_KITCHENOWL_URL',)
_TOMBURSCH_KITCHENOWL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOMBURSCH_KITCHENOWL_ENDPOINT = _val
        break
_TOMBURSCH_KITCHENOWL_AVAILABLE = bool(_TOMBURSCH_KITCHENOWL_ENDPOINT)
_TOMBURSCH_KITCHENOWL_IMPORT_ERROR = None if _TOMBURSCH_KITCHENOWL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TomBursch/kitchenowl adapter"
)


_logger = logging.getLogger("oktimas.tombursch_kitchenowl")


def is_tombursch_kitchenowl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOMBURSCH_KITCHENOWL_AVAILABLE


def tombursch_kitchenowl_memory_add(text: str, namespace: str = "tombursch_kitchenowl") -> str:
    """Store a note in the OKTIMAS memory layer under the TomBursch/kitchenowl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tombursch_kitchenowl_memory_search(query: str, namespace: str = "tombursch_kitchenowl", k: int = 3) -> list:
    """Search OKTIMAS memory for TomBursch/kitchenowl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tombursch_kitchenowl_get_info() -> dict:
    """Return TomBursch/kitchenowl integration info for discovery/registry."""
    return {
        "name": "TomBursch/kitchenowl",
        "repo": "https://github.com/TomBursch/kitchenowl",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOMBURSCH_KITCHENOWL_AVAILABLE,
        "load_error": _TOMBURSCH_KITCHENOWL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tombursch_kitchenowl_available",
            "tombursch_kitchenowl_memory_add",
            "tombursch_kitchenowl_memory_search",
        ],
    }


__all__ = [
    "is_tombursch_kitchenowl_available",
    "tombursch_kitchenowl_memory_add",
    "tombursch_kitchenowl_memory_search",
    "tombursch_kitchenowl_get_info",
]

if _TOMBURSCH_KITCHENOWL_AVAILABLE:
    _logger.info("TomBursch/kitchenowl adapter configured")
else:
    _logger.debug("TomBursch/kitchenowl adapter not configured")

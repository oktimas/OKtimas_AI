"""lirantal/daloradius integration for OKTIMAS.

lirantal/daloradius (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lirantal/daloradius

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIRANTAL_DALORADIUS_URL',)
_LIRANTAL_DALORADIUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIRANTAL_DALORADIUS_ENDPOINT = _val
        break
_LIRANTAL_DALORADIUS_AVAILABLE = bool(_LIRANTAL_DALORADIUS_ENDPOINT)
_LIRANTAL_DALORADIUS_IMPORT_ERROR = None if _LIRANTAL_DALORADIUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lirantal/daloradius adapter"
)


_logger = logging.getLogger("oktimas.lirantal_daloradius")


def is_lirantal_daloradius_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIRANTAL_DALORADIUS_AVAILABLE


def lirantal_daloradius_memory_add(text: str, namespace: str = "lirantal_daloradius") -> str:
    """Store a note in the OKTIMAS memory layer under the lirantal/daloradius namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lirantal_daloradius_memory_search(query: str, namespace: str = "lirantal_daloradius", k: int = 3) -> list:
    """Search OKTIMAS memory for lirantal/daloradius notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lirantal_daloradius_get_info() -> dict:
    """Return lirantal/daloradius integration info for discovery/registry."""
    return {
        "name": "lirantal/daloradius",
        "repo": "https://github.com/lirantal/daloradius",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIRANTAL_DALORADIUS_AVAILABLE,
        "load_error": _LIRANTAL_DALORADIUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lirantal_daloradius_available",
            "lirantal_daloradius_memory_add",
            "lirantal_daloradius_memory_search",
        ],
    }


__all__ = [
    "is_lirantal_daloradius_available",
    "lirantal_daloradius_memory_add",
    "lirantal_daloradius_memory_search",
    "lirantal_daloradius_get_info",
]

if _LIRANTAL_DALORADIUS_AVAILABLE:
    _logger.info("lirantal/daloradius adapter configured")
else:
    _logger.debug("lirantal/daloradius adapter not configured")

"""PyJobShop integration for OKTIMAS.

PyJobShop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyjobshop/pyjobshop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYJOBSHOP_URL',)
_PYJOBSHOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYJOBSHOP_ENDPOINT = _val
        break
_PYJOBSHOP_AVAILABLE = bool(_PYJOBSHOP_ENDPOINT)
_PYJOBSHOP_IMPORT_ERROR = None if _PYJOBSHOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyJobShop adapter"
)


_logger = logging.getLogger("oktimas.pyjobshop")


def is_pyjobshop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYJOBSHOP_AVAILABLE


def pyjobshop_memory_add(text: str, namespace: str = "pyjobshop") -> str:
    """Store a note in the OKTIMAS memory layer under the PyJobShop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyjobshop_memory_search(query: str, namespace: str = "pyjobshop", k: int = 3) -> list:
    """Search OKTIMAS memory for PyJobShop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyjobshop_get_info() -> dict:
    """Return PyJobShop integration info for discovery/registry."""
    return {
        "name": "PyJobShop",
        "repo": "https://github.com/pyjobshop/pyjobshop",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYJOBSHOP_AVAILABLE,
        "load_error": _PYJOBSHOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyjobshop_available",
            "pyjobshop_memory_add",
            "pyjobshop_memory_search",
        ],
    }


__all__ = [
    "is_pyjobshop_available",
    "pyjobshop_memory_add",
    "pyjobshop_memory_search",
    "pyjobshop_get_info",
]

if _PYJOBSHOP_AVAILABLE:
    _logger.info("PyJobShop adapter configured")
else:
    _logger.debug("PyJobShop adapter not configured")

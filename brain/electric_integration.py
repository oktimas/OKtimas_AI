"""electric integration for OKTIMAS.

electric (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neondatabase/electric

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELECTRIC_URL',)
_ELECTRIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELECTRIC_ENDPOINT = _val
        break
_ELECTRIC_AVAILABLE = bool(_ELECTRIC_ENDPOINT)
_ELECTRIC_IMPORT_ERROR = None if _ELECTRIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the electric adapter"
)


_logger = logging.getLogger("oktimas.electric")


def is_electric_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELECTRIC_AVAILABLE


def electric_memory_add(text: str, namespace: str = "electric") -> str:
    """Store a note in the OKTIMAS memory layer under the electric namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def electric_memory_search(query: str, namespace: str = "electric", k: int = 3) -> list:
    """Search OKTIMAS memory for electric notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def electric_get_info() -> dict:
    """Return electric integration info for discovery/registry."""
    return {
        "name": "electric",
        "repo": "https://github.com/neondatabase/electric",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELECTRIC_AVAILABLE,
        "load_error": _ELECTRIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_electric_available",
            "electric_memory_add",
            "electric_memory_search",
        ],
    }


__all__ = [
    "is_electric_available",
    "electric_memory_add",
    "electric_memory_search",
    "electric_get_info",
]

if _ELECTRIC_AVAILABLE:
    _logger.info("electric adapter configured")
else:
    _logger.debug("electric adapter not configured")

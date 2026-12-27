"""mailvelope/mailvelope integration for OKTIMAS.

mailvelope/mailvelope (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mailvelope/mailvelope

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAILVELOPE_MAILVELOPE_URL',)
_MAILVELOPE_MAILVELOPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAILVELOPE_MAILVELOPE_ENDPOINT = _val
        break
_MAILVELOPE_MAILVELOPE_AVAILABLE = bool(_MAILVELOPE_MAILVELOPE_ENDPOINT)
_MAILVELOPE_MAILVELOPE_IMPORT_ERROR = None if _MAILVELOPE_MAILVELOPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mailvelope/mailvelope adapter"
)


_logger = logging.getLogger("oktimas.mailvelope_mailvelope")


def is_mailvelope_mailvelope_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAILVELOPE_MAILVELOPE_AVAILABLE


def mailvelope_mailvelope_memory_add(text: str, namespace: str = "mailvelope_mailvelope") -> str:
    """Store a note in the OKTIMAS memory layer under the mailvelope/mailvelope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mailvelope_mailvelope_memory_search(query: str, namespace: str = "mailvelope_mailvelope", k: int = 3) -> list:
    """Search OKTIMAS memory for mailvelope/mailvelope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mailvelope_mailvelope_get_info() -> dict:
    """Return mailvelope/mailvelope integration info for discovery/registry."""
    return {
        "name": "mailvelope/mailvelope",
        "repo": "https://github.com/mailvelope/mailvelope",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAILVELOPE_MAILVELOPE_AVAILABLE,
        "load_error": _MAILVELOPE_MAILVELOPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mailvelope_mailvelope_available",
            "mailvelope_mailvelope_memory_add",
            "mailvelope_mailvelope_memory_search",
        ],
    }


__all__ = [
    "is_mailvelope_mailvelope_available",
    "mailvelope_mailvelope_memory_add",
    "mailvelope_mailvelope_memory_search",
    "mailvelope_mailvelope_get_info",
]

if _MAILVELOPE_MAILVELOPE_AVAILABLE:
    _logger.info("mailvelope/mailvelope adapter configured")
else:
    _logger.debug("mailvelope/mailvelope adapter not configured")

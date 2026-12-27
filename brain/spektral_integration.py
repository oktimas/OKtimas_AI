"""Spektral integration for OKTIMAS.

Spektral (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/danielegrattarola/spektral

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPEKTRAL_URL',)
_SPEKTRAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPEKTRAL_ENDPOINT = _val
        break
_SPEKTRAL_AVAILABLE = bool(_SPEKTRAL_ENDPOINT)
_SPEKTRAL_IMPORT_ERROR = None if _SPEKTRAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spektral adapter"
)


_logger = logging.getLogger("oktimas.spektral")


def is_spektral_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPEKTRAL_AVAILABLE


def spektral_memory_add(text: str, namespace: str = "spektral") -> str:
    """Store a note in the OKTIMAS memory layer under the Spektral namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spektral_memory_search(query: str, namespace: str = "spektral", k: int = 3) -> list:
    """Search OKTIMAS memory for Spektral notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spektral_get_info() -> dict:
    """Return Spektral integration info for discovery/registry."""
    return {
        "name": "Spektral",
        "repo": "https://github.com/danielegrattarola/spektral",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPEKTRAL_AVAILABLE,
        "load_error": _SPEKTRAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spektral_available",
            "spektral_memory_add",
            "spektral_memory_search",
        ],
    }


__all__ = [
    "is_spektral_available",
    "spektral_memory_add",
    "spektral_memory_search",
    "spektral_get_info",
]

if _SPEKTRAL_AVAILABLE:
    _logger.info("Spektral adapter configured")
else:
    _logger.debug("Spektral adapter not configured")

"""Dokku integration for OKTIMAS.

Dokku (unverified) [411] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dokku/dokku

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOKKU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOKKU_ENDPOINT = _val
        break
_DOKKU_AVAILABLE = bool(_DOKKU_ENDPOINT)
_DOKKU_IMPORT_ERROR = None if _DOKKU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dokku adapter"
)


_logger = logging.getLogger("oktimas.dokku")


def is_dokku_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOKKU_AVAILABLE


def dokku_memory_add(text: str, namespace: str = "dokku") -> str:
    """Store a note in the OKTIMAS memory layer under the Dokku namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dokku_memory_search(query: str, namespace: str = "dokku", k: int = 3) -> list:
    """Search OKTIMAS memory for Dokku notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dokku_get_info() -> dict:
    """Return Dokku integration info for discovery/registry."""
    return {
        "name": "Dokku",
        "repo": "https://github.com/dokku/dokku",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOKKU_AVAILABLE,
        "load_error": _DOKKU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dokku_available",
            "dokku_memory_add",
            "dokku_memory_search",
        ],
    }


__all__ = [
    "is_dokku_available",
    "dokku_memory_add",
    "dokku_memory_search",
    "dokku_get_info",
]

if _DOKKU_AVAILABLE:
    _logger.info("Dokku adapter configured")
else:
    _logger.debug("Dokku adapter not configured")

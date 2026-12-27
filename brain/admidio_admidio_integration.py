"""Admidio/admidio integration for OKTIMAS.

Admidio/admidio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Admidio/admidio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADMIDIO_ADMIDIO_URL',)
_ADMIDIO_ADMIDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADMIDIO_ADMIDIO_ENDPOINT = _val
        break
_ADMIDIO_ADMIDIO_AVAILABLE = bool(_ADMIDIO_ADMIDIO_ENDPOINT)
_ADMIDIO_ADMIDIO_IMPORT_ERROR = None if _ADMIDIO_ADMIDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Admidio/admidio adapter"
)


_logger = logging.getLogger("oktimas.admidio_admidio")


def is_admidio_admidio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADMIDIO_ADMIDIO_AVAILABLE


def admidio_admidio_memory_add(text: str, namespace: str = "admidio_admidio") -> str:
    """Store a note in the OKTIMAS memory layer under the Admidio/admidio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def admidio_admidio_memory_search(query: str, namespace: str = "admidio_admidio", k: int = 3) -> list:
    """Search OKTIMAS memory for Admidio/admidio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def admidio_admidio_get_info() -> dict:
    """Return Admidio/admidio integration info for discovery/registry."""
    return {
        "name": "Admidio/admidio",
        "repo": "https://github.com/Admidio/admidio",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADMIDIO_ADMIDIO_AVAILABLE,
        "load_error": _ADMIDIO_ADMIDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_admidio_admidio_available",
            "admidio_admidio_memory_add",
            "admidio_admidio_memory_search",
        ],
    }


__all__ = [
    "is_admidio_admidio_available",
    "admidio_admidio_memory_add",
    "admidio_admidio_memory_search",
    "admidio_admidio_get_info",
]

if _ADMIDIO_ADMIDIO_AVAILABLE:
    _logger.info("Admidio/admidio adapter configured")
else:
    _logger.debug("Admidio/admidio adapter not configured")

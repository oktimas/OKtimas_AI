"""Easydict integration for OKTIMAS.

Easydict (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tisfeng/Easydict

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASYDICT_URL',)
_EASYDICT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASYDICT_ENDPOINT = _val
        break
_EASYDICT_AVAILABLE = bool(_EASYDICT_ENDPOINT)
_EASYDICT_IMPORT_ERROR = None if _EASYDICT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Easydict adapter"
)


_logger = logging.getLogger("oktimas.easydict")


def is_easydict_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASYDICT_AVAILABLE


def easydict_memory_add(text: str, namespace: str = "easydict") -> str:
    """Store a note in the OKTIMAS memory layer under the Easydict namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easydict_memory_search(query: str, namespace: str = "easydict", k: int = 3) -> list:
    """Search OKTIMAS memory for Easydict notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easydict_get_info() -> dict:
    """Return Easydict integration info for discovery/registry."""
    return {
        "name": "Easydict",
        "repo": "https://github.com/tisfeng/Easydict",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASYDICT_AVAILABLE,
        "load_error": _EASYDICT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easydict_available",
            "easydict_memory_add",
            "easydict_memory_search",
        ],
    }


__all__ = [
    "is_easydict_available",
    "easydict_memory_add",
    "easydict_memory_search",
    "easydict_get_info",
]

if _EASYDICT_AVAILABLE:
    _logger.info("Easydict adapter configured")
else:
    _logger.debug("Easydict adapter not configured")

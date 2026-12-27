"""Agilefant/agilefant integration for OKTIMAS.

Agilefant/agilefant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Agilefant/agilefant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGILEFANT_AGILEFANT_URL',)
_AGILEFANT_AGILEFANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGILEFANT_AGILEFANT_ENDPOINT = _val
        break
_AGILEFANT_AGILEFANT_AVAILABLE = bool(_AGILEFANT_AGILEFANT_ENDPOINT)
_AGILEFANT_AGILEFANT_IMPORT_ERROR = None if _AGILEFANT_AGILEFANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agilefant/agilefant adapter"
)


_logger = logging.getLogger("oktimas.agilefant_agilefant")


def is_agilefant_agilefant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGILEFANT_AGILEFANT_AVAILABLE


def agilefant_agilefant_memory_add(text: str, namespace: str = "agilefant_agilefant") -> str:
    """Store a note in the OKTIMAS memory layer under the Agilefant/agilefant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agilefant_agilefant_memory_search(query: str, namespace: str = "agilefant_agilefant", k: int = 3) -> list:
    """Search OKTIMAS memory for Agilefant/agilefant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agilefant_agilefant_get_info() -> dict:
    """Return Agilefant/agilefant integration info for discovery/registry."""
    return {
        "name": "Agilefant/agilefant",
        "repo": "https://github.com/Agilefant/agilefant",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGILEFANT_AGILEFANT_AVAILABLE,
        "load_error": _AGILEFANT_AGILEFANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agilefant_agilefant_available",
            "agilefant_agilefant_memory_add",
            "agilefant_agilefant_memory_search",
        ],
    }


__all__ = [
    "is_agilefant_agilefant_available",
    "agilefant_agilefant_memory_add",
    "agilefant_agilefant_memory_search",
    "agilefant_agilefant_get_info",
]

if _AGILEFANT_AGILEFANT_AVAILABLE:
    _logger.info("Agilefant/agilefant adapter configured")
else:
    _logger.debug("Agilefant/agilefant adapter not configured")

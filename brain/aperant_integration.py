"""Aperant integration for OKTIMAS.

Aperant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AndyMik90/Aperant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APERANT_URL',)
_APERANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APERANT_ENDPOINT = _val
        break
_APERANT_AVAILABLE = bool(_APERANT_ENDPOINT)
_APERANT_IMPORT_ERROR = None if _APERANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aperant adapter"
)


_logger = logging.getLogger("oktimas.aperant")


def is_aperant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APERANT_AVAILABLE


def aperant_memory_add(text: str, namespace: str = "aperant") -> str:
    """Store a note in the OKTIMAS memory layer under the Aperant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aperant_memory_search(query: str, namespace: str = "aperant", k: int = 3) -> list:
    """Search OKTIMAS memory for Aperant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aperant_get_info() -> dict:
    """Return Aperant integration info for discovery/registry."""
    return {
        "name": "Aperant",
        "repo": "https://github.com/AndyMik90/Aperant",
        "license": "unverified",
        "kind": "adapter",
        "available": _APERANT_AVAILABLE,
        "load_error": _APERANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aperant_available",
            "aperant_memory_add",
            "aperant_memory_search",
        ],
    }


__all__ = [
    "is_aperant_available",
    "aperant_memory_add",
    "aperant_memory_search",
    "aperant_get_info",
]

if _APERANT_AVAILABLE:
    _logger.info("Aperant adapter configured")
else:
    _logger.debug("Aperant adapter not configured")

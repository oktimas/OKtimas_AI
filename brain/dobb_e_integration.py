"""Dobb-E integration for OKTIMAS.

Dobb-E (unverified) [546] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/notmahi/dobb-e

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOBB_E_URL',)
_DOBB_E_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOBB_E_ENDPOINT = _val
        break
_DOBB_E_AVAILABLE = bool(_DOBB_E_ENDPOINT)
_DOBB_E_IMPORT_ERROR = None if _DOBB_E_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dobb-E adapter"
)


_logger = logging.getLogger("oktimas.dobb_e")


def is_dobb_e_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOBB_E_AVAILABLE


def dobb_e_memory_add(text: str, namespace: str = "dobb_e") -> str:
    """Store a note in the OKTIMAS memory layer under the Dobb-E namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dobb_e_memory_search(query: str, namespace: str = "dobb_e", k: int = 3) -> list:
    """Search OKTIMAS memory for Dobb-E notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dobb_e_get_info() -> dict:
    """Return Dobb-E integration info for discovery/registry."""
    return {
        "name": "Dobb-E",
        "repo": "https://github.com/notmahi/dobb-e",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOBB_E_AVAILABLE,
        "load_error": _DOBB_E_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dobb_e_available",
            "dobb_e_memory_add",
            "dobb_e_memory_search",
        ],
    }


__all__ = [
    "is_dobb_e_available",
    "dobb_e_memory_add",
    "dobb_e_memory_search",
    "dobb_e_get_info",
]

if _DOBB_E_AVAILABLE:
    _logger.info("Dobb-E adapter configured")
else:
    _logger.debug("Dobb-E adapter not configured")

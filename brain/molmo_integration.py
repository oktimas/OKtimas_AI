"""Molmo integration for OKTIMAS.

Molmo (unverified) [76] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allenai/molmo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLMO_URL',)
_MOLMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLMO_ENDPOINT = _val
        break
_MOLMO_AVAILABLE = bool(_MOLMO_ENDPOINT)
_MOLMO_IMPORT_ERROR = None if _MOLMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Molmo adapter"
)


_logger = logging.getLogger("oktimas.molmo")


def is_molmo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLMO_AVAILABLE


def molmo_memory_add(text: str, namespace: str = "molmo") -> str:
    """Store a note in the OKTIMAS memory layer under the Molmo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def molmo_memory_search(query: str, namespace: str = "molmo", k: int = 3) -> list:
    """Search OKTIMAS memory for Molmo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def molmo_get_info() -> dict:
    """Return Molmo integration info for discovery/registry."""
    return {
        "name": "Molmo",
        "repo": "https://github.com/allenai/molmo",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLMO_AVAILABLE,
        "load_error": _MOLMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_molmo_available",
            "molmo_memory_add",
            "molmo_memory_search",
        ],
    }


__all__ = [
    "is_molmo_available",
    "molmo_memory_add",
    "molmo_memory_search",
    "molmo_get_info",
]

if _MOLMO_AVAILABLE:
    _logger.info("Molmo adapter configured")
else:
    _logger.debug("Molmo adapter not configured")

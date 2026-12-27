"""Vitess integration for OKTIMAS.

Vitess (unverified) [460] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vitessio/vitess

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VITESS_URL',)
_VITESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VITESS_ENDPOINT = _val
        break
_VITESS_AVAILABLE = bool(_VITESS_ENDPOINT)
_VITESS_IMPORT_ERROR = None if _VITESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vitess adapter"
)


_logger = logging.getLogger("oktimas.vitess")


def is_vitess_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VITESS_AVAILABLE


def vitess_memory_add(text: str, namespace: str = "vitess") -> str:
    """Store a note in the OKTIMAS memory layer under the Vitess namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vitess_memory_search(query: str, namespace: str = "vitess", k: int = 3) -> list:
    """Search OKTIMAS memory for Vitess notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vitess_get_info() -> dict:
    """Return Vitess integration info for discovery/registry."""
    return {
        "name": "Vitess",
        "repo": "https://github.com/vitessio/vitess",
        "license": "unverified",
        "kind": "adapter",
        "available": _VITESS_AVAILABLE,
        "load_error": _VITESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vitess_available",
            "vitess_memory_add",
            "vitess_memory_search",
        ],
    }


__all__ = [
    "is_vitess_available",
    "vitess_memory_add",
    "vitess_memory_search",
    "vitess_get_info",
]

if _VITESS_AVAILABLE:
    _logger.info("Vitess adapter configured")
else:
    _logger.debug("Vitess adapter not configured")

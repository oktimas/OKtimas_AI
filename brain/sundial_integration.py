"""Sundial integration for OKTIMAS.

Sundial (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thuml/sundial

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUNDIAL_URL',)
_SUNDIAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUNDIAL_ENDPOINT = _val
        break
_SUNDIAL_AVAILABLE = bool(_SUNDIAL_ENDPOINT)
_SUNDIAL_IMPORT_ERROR = None if _SUNDIAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sundial adapter"
)


_logger = logging.getLogger("oktimas.sundial")


def is_sundial_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUNDIAL_AVAILABLE


def sundial_memory_add(text: str, namespace: str = "sundial") -> str:
    """Store a note in the OKTIMAS memory layer under the Sundial namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sundial_memory_search(query: str, namespace: str = "sundial", k: int = 3) -> list:
    """Search OKTIMAS memory for Sundial notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sundial_get_info() -> dict:
    """Return Sundial integration info for discovery/registry."""
    return {
        "name": "Sundial",
        "repo": "https://github.com/thuml/sundial",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUNDIAL_AVAILABLE,
        "load_error": _SUNDIAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sundial_available",
            "sundial_memory_add",
            "sundial_memory_search",
        ],
    }


__all__ = [
    "is_sundial_available",
    "sundial_memory_add",
    "sundial_memory_search",
    "sundial_get_info",
]

if _SUNDIAL_AVAILABLE:
    _logger.info("Sundial adapter configured")
else:
    _logger.debug("Sundial adapter not configured")

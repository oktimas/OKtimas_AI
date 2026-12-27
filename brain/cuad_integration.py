"""CUAD integration for OKTIMAS.

CUAD (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theatticusproject/cuad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUAD_URL',)
_CUAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUAD_ENDPOINT = _val
        break
_CUAD_AVAILABLE = bool(_CUAD_ENDPOINT)
_CUAD_IMPORT_ERROR = None if _CUAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CUAD adapter"
)


_logger = logging.getLogger("oktimas.cuad")


def is_cuad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUAD_AVAILABLE


def cuad_memory_add(text: str, namespace: str = "cuad") -> str:
    """Store a note in the OKTIMAS memory layer under the CUAD namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cuad_memory_search(query: str, namespace: str = "cuad", k: int = 3) -> list:
    """Search OKTIMAS memory for CUAD notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cuad_get_info() -> dict:
    """Return CUAD integration info for discovery/registry."""
    return {
        "name": "CUAD",
        "repo": "https://github.com/theatticusproject/cuad",
        "license": "unverified",
        "kind": "adapter",
        "available": _CUAD_AVAILABLE,
        "load_error": _CUAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cuad_available",
            "cuad_memory_add",
            "cuad_memory_search",
        ],
    }


__all__ = [
    "is_cuad_available",
    "cuad_memory_add",
    "cuad_memory_search",
    "cuad_get_info",
]

if _CUAD_AVAILABLE:
    _logger.info("CUAD adapter configured")
else:
    _logger.debug("CUAD adapter not configured")

"""DLinear integration for OKTIMAS.

DLinear (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vivva/dlinear

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DLINEAR_URL',)
_DLINEAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DLINEAR_ENDPOINT = _val
        break
_DLINEAR_AVAILABLE = bool(_DLINEAR_ENDPOINT)
_DLINEAR_IMPORT_ERROR = None if _DLINEAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DLinear adapter"
)


_logger = logging.getLogger("oktimas.dlinear")


def is_dlinear_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DLINEAR_AVAILABLE


def dlinear_memory_add(text: str, namespace: str = "dlinear") -> str:
    """Store a note in the OKTIMAS memory layer under the DLinear namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dlinear_memory_search(query: str, namespace: str = "dlinear", k: int = 3) -> list:
    """Search OKTIMAS memory for DLinear notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dlinear_get_info() -> dict:
    """Return DLinear integration info for discovery/registry."""
    return {
        "name": "DLinear",
        "repo": "https://github.com/vivva/dlinear",
        "license": "unverified",
        "kind": "adapter",
        "available": _DLINEAR_AVAILABLE,
        "load_error": _DLINEAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dlinear_available",
            "dlinear_memory_add",
            "dlinear_memory_search",
        ],
    }


__all__ = [
    "is_dlinear_available",
    "dlinear_memory_add",
    "dlinear_memory_search",
    "dlinear_get_info",
]

if _DLINEAR_AVAILABLE:
    _logger.info("DLinear adapter configured")
else:
    _logger.debug("DLinear adapter not configured")

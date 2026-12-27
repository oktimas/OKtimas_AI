"""nndl integration for OKTIMAS.

nndl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nndl/nndl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NNDL_URL',)
_NNDL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NNDL_ENDPOINT = _val
        break
_NNDL_AVAILABLE = bool(_NNDL_ENDPOINT)
_NNDL_IMPORT_ERROR = None if _NNDL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nndl adapter"
)


_logger = logging.getLogger("oktimas.nndl")


def is_nndl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NNDL_AVAILABLE


def nndl_memory_add(text: str, namespace: str = "nndl") -> str:
    """Store a note in the OKTIMAS memory layer under the nndl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nndl_memory_search(query: str, namespace: str = "nndl", k: int = 3) -> list:
    """Search OKTIMAS memory for nndl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nndl_get_info() -> dict:
    """Return nndl integration info for discovery/registry."""
    return {
        "name": "nndl",
        "repo": "https://github.com/nndl/nndl",
        "license": "unverified",
        "kind": "adapter",
        "available": _NNDL_AVAILABLE,
        "load_error": _NNDL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nndl_available",
            "nndl_memory_add",
            "nndl_memory_search",
        ],
    }


__all__ = [
    "is_nndl_available",
    "nndl_memory_add",
    "nndl_memory_search",
    "nndl_get_info",
]

if _NNDL_AVAILABLE:
    _logger.info("nndl adapter configured")
else:
    _logger.debug("nndl adapter not configured")

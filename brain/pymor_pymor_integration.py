"""pymor/pymor integration for OKTIMAS.

pymor/pymor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pymor/pymor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYMOR_PYMOR_URL',)
_PYMOR_PYMOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYMOR_PYMOR_ENDPOINT = _val
        break
_PYMOR_PYMOR_AVAILABLE = bool(_PYMOR_PYMOR_ENDPOINT)
_PYMOR_PYMOR_IMPORT_ERROR = None if _PYMOR_PYMOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pymor/pymor adapter"
)


_logger = logging.getLogger("oktimas.pymor_pymor")


def is_pymor_pymor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYMOR_PYMOR_AVAILABLE


def pymor_pymor_memory_add(text: str, namespace: str = "pymor_pymor") -> str:
    """Store a note in the OKTIMAS memory layer under the pymor/pymor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymor_pymor_memory_search(query: str, namespace: str = "pymor_pymor", k: int = 3) -> list:
    """Search OKTIMAS memory for pymor/pymor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymor_pymor_get_info() -> dict:
    """Return pymor/pymor integration info for discovery/registry."""
    return {
        "name": "pymor/pymor",
        "repo": "https://github.com/pymor/pymor",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYMOR_PYMOR_AVAILABLE,
        "load_error": _PYMOR_PYMOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pymor_pymor_available",
            "pymor_pymor_memory_add",
            "pymor_pymor_memory_search",
        ],
    }


__all__ = [
    "is_pymor_pymor_available",
    "pymor_pymor_memory_add",
    "pymor_pymor_memory_search",
    "pymor_pymor_get_info",
]

if _PYMOR_PYMOR_AVAILABLE:
    _logger.info("pymor/pymor adapter configured")
else:
    _logger.debug("pymor/pymor adapter not configured")

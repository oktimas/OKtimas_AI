"""bjodah/chempy integration for OKTIMAS.

bjodah/chempy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bjodah/chempy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BJODAH_CHEMPY_URL',)
_BJODAH_CHEMPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BJODAH_CHEMPY_ENDPOINT = _val
        break
_BJODAH_CHEMPY_AVAILABLE = bool(_BJODAH_CHEMPY_ENDPOINT)
_BJODAH_CHEMPY_IMPORT_ERROR = None if _BJODAH_CHEMPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bjodah/chempy adapter"
)


_logger = logging.getLogger("oktimas.bjodah_chempy")


def is_bjodah_chempy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BJODAH_CHEMPY_AVAILABLE


def bjodah_chempy_memory_add(text: str, namespace: str = "bjodah_chempy") -> str:
    """Store a note in the OKTIMAS memory layer under the bjodah/chempy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bjodah_chempy_memory_search(query: str, namespace: str = "bjodah_chempy", k: int = 3) -> list:
    """Search OKTIMAS memory for bjodah/chempy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bjodah_chempy_get_info() -> dict:
    """Return bjodah/chempy integration info for discovery/registry."""
    return {
        "name": "bjodah/chempy",
        "repo": "https://github.com/bjodah/chempy",
        "license": "unverified",
        "kind": "adapter",
        "available": _BJODAH_CHEMPY_AVAILABLE,
        "load_error": _BJODAH_CHEMPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bjodah_chempy_available",
            "bjodah_chempy_memory_add",
            "bjodah_chempy_memory_search",
        ],
    }


__all__ = [
    "is_bjodah_chempy_available",
    "bjodah_chempy_memory_add",
    "bjodah_chempy_memory_search",
    "bjodah_chempy_get_info",
]

if _BJODAH_CHEMPY_AVAILABLE:
    _logger.info("bjodah/chempy adapter configured")
else:
    _logger.debug("bjodah/chempy adapter not configured")

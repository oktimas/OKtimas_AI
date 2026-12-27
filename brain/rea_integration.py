"""rea integration for OKTIMAS.

rea (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/morluto/rea

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REA_URL',)
_REA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REA_ENDPOINT = _val
        break
_REA_AVAILABLE = bool(_REA_ENDPOINT)
_REA_IMPORT_ERROR = None if _REA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rea adapter"
)


_logger = logging.getLogger("oktimas.rea")


def is_rea_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REA_AVAILABLE


def rea_memory_add(text: str, namespace: str = "rea") -> str:
    """Store a note in the OKTIMAS memory layer under the rea namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rea_memory_search(query: str, namespace: str = "rea", k: int = 3) -> list:
    """Search OKTIMAS memory for rea notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rea_get_info() -> dict:
    """Return rea integration info for discovery/registry."""
    return {
        "name": "rea",
        "repo": "https://github.com/morluto/rea",
        "license": "unverified",
        "kind": "adapter",
        "available": _REA_AVAILABLE,
        "load_error": _REA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rea_available",
            "rea_memory_add",
            "rea_memory_search",
        ],
    }


__all__ = [
    "is_rea_available",
    "rea_memory_add",
    "rea_memory_search",
    "rea_get_info",
]

if _REA_AVAILABLE:
    _logger.info("rea adapter configured")
else:
    _logger.debug("rea adapter not configured")

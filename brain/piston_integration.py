"""Piston integration for OKTIMAS.

Piston (unverified) [373] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/engineer-man/piston

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PISTON_URL',)
_PISTON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PISTON_ENDPOINT = _val
        break
_PISTON_AVAILABLE = bool(_PISTON_ENDPOINT)
_PISTON_IMPORT_ERROR = None if _PISTON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Piston adapter"
)


_logger = logging.getLogger("oktimas.piston")


def is_piston_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PISTON_AVAILABLE


def piston_memory_add(text: str, namespace: str = "piston") -> str:
    """Store a note in the OKTIMAS memory layer under the Piston namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def piston_memory_search(query: str, namespace: str = "piston", k: int = 3) -> list:
    """Search OKTIMAS memory for Piston notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def piston_get_info() -> dict:
    """Return Piston integration info for discovery/registry."""
    return {
        "name": "Piston",
        "repo": "https://github.com/engineer-man/piston",
        "license": "unverified",
        "kind": "adapter",
        "available": _PISTON_AVAILABLE,
        "load_error": _PISTON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_piston_available",
            "piston_memory_add",
            "piston_memory_search",
        ],
    }


__all__ = [
    "is_piston_available",
    "piston_memory_add",
    "piston_memory_search",
    "piston_get_info",
]

if _PISTON_AVAILABLE:
    _logger.info("Piston adapter configured")
else:
    _logger.debug("Piston adapter not configured")

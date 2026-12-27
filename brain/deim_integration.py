"""DEIM integration for OKTIMAS.

DEIM (unverified) [157] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Intellindust-AI-Lab/DEIM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEIM_URL',)
_DEIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEIM_ENDPOINT = _val
        break
_DEIM_AVAILABLE = bool(_DEIM_ENDPOINT)
_DEIM_IMPORT_ERROR = None if _DEIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DEIM adapter"
)


_logger = logging.getLogger("oktimas.deim")


def is_deim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEIM_AVAILABLE


def deim_memory_add(text: str, namespace: str = "deim") -> str:
    """Store a note in the OKTIMAS memory layer under the DEIM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deim_memory_search(query: str, namespace: str = "deim", k: int = 3) -> list:
    """Search OKTIMAS memory for DEIM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deim_get_info() -> dict:
    """Return DEIM integration info for discovery/registry."""
    return {
        "name": "DEIM",
        "repo": "https://github.com/Intellindust-AI-Lab/DEIM",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEIM_AVAILABLE,
        "load_error": _DEIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deim_available",
            "deim_memory_add",
            "deim_memory_search",
        ],
    }


__all__ = [
    "is_deim_available",
    "deim_memory_add",
    "deim_memory_search",
    "deim_get_info",
]

if _DEIM_AVAILABLE:
    _logger.info("DEIM adapter configured")
else:
    _logger.debug("DEIM adapter not configured")

"""Bindu integration for OKTIMAS.

Bindu (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getbindu/bindu

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETBINDU_BINDU_URL',)
_GETBINDU_BINDU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETBINDU_BINDU_ENDPOINT = _val
        break
_GETBINDU_BINDU_AVAILABLE = bool(_GETBINDU_BINDU_ENDPOINT)
_GETBINDU_BINDU_IMPORT_ERROR = None if _GETBINDU_BINDU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bindu adapter"
)


_logger = logging.getLogger("oktimas.getbindu_bindu")


def is_getbindu_bindu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETBINDU_BINDU_AVAILABLE


def getbindu_bindu_memory_add(text: str, namespace: str = "getbindu_bindu") -> str:
    """Store a note in the OKTIMAS memory layer under the Bindu namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getbindu_bindu_memory_search(query: str, namespace: str = "getbindu_bindu", k: int = 3) -> list:
    """Search OKTIMAS memory for Bindu notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getbindu_bindu_get_info() -> dict:
    """Return Bindu integration info for discovery/registry."""
    return {
        "name": "Bindu",
        "repo": "https://github.com/getbindu/bindu",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _GETBINDU_BINDU_AVAILABLE,
        "load_error": _GETBINDU_BINDU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getbindu_bindu_available",
            "getbindu_bindu_memory_add",
            "getbindu_bindu_memory_search",
        ],
    }


__all__ = [
    "is_getbindu_bindu_available",
    "getbindu_bindu_memory_add",
    "getbindu_bindu_memory_search",
    "getbindu_bindu_get_info",
]

if _GETBINDU_BINDU_AVAILABLE:
    _logger.info("Bindu adapter configured")
else:
    _logger.debug("Bindu adapter not configured")

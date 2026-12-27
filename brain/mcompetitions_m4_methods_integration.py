"""Mcompetitions/M4-methods integration for OKTIMAS.

Mcompetitions/M4-methods (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mcompetitions/m4-methods

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCOMPETITIONS_M4_METHODS_URL',)
_MCOMPETITIONS_M4_METHODS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCOMPETITIONS_M4_METHODS_ENDPOINT = _val
        break
_MCOMPETITIONS_M4_METHODS_AVAILABLE = bool(_MCOMPETITIONS_M4_METHODS_ENDPOINT)
_MCOMPETITIONS_M4_METHODS_IMPORT_ERROR = None if _MCOMPETITIONS_M4_METHODS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mcompetitions/M4-methods adapter"
)


_logger = logging.getLogger("oktimas.mcompetitions_m4_methods")


def is_mcompetitions_m4_methods_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCOMPETITIONS_M4_METHODS_AVAILABLE


def mcompetitions_m4_methods_memory_add(text: str, namespace: str = "mcompetitions_m4_methods") -> str:
    """Store a note in the OKTIMAS memory layer under the Mcompetitions/M4-methods namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcompetitions_m4_methods_memory_search(query: str, namespace: str = "mcompetitions_m4_methods", k: int = 3) -> list:
    """Search OKTIMAS memory for Mcompetitions/M4-methods notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcompetitions_m4_methods_get_info() -> dict:
    """Return Mcompetitions/M4-methods integration info for discovery/registry."""
    return {
        "name": "Mcompetitions/M4-methods",
        "repo": "https://github.com/mcompetitions/m4-methods",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCOMPETITIONS_M4_METHODS_AVAILABLE,
        "load_error": _MCOMPETITIONS_M4_METHODS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcompetitions_m4_methods_available",
            "mcompetitions_m4_methods_memory_add",
            "mcompetitions_m4_methods_memory_search",
        ],
    }


__all__ = [
    "is_mcompetitions_m4_methods_available",
    "mcompetitions_m4_methods_memory_add",
    "mcompetitions_m4_methods_memory_search",
    "mcompetitions_m4_methods_get_info",
]

if _MCOMPETITIONS_M4_METHODS_AVAILABLE:
    _logger.info("Mcompetitions/M4-methods adapter configured")
else:
    _logger.debug("Mcompetitions/M4-methods adapter not configured")

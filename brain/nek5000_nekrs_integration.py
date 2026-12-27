"""Nek5000/nekRS integration for OKTIMAS.

Nek5000/nekRS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Nek5000/nekRS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEK5000_NEKRS_URL',)
_NEK5000_NEKRS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEK5000_NEKRS_ENDPOINT = _val
        break
_NEK5000_NEKRS_AVAILABLE = bool(_NEK5000_NEKRS_ENDPOINT)
_NEK5000_NEKRS_IMPORT_ERROR = None if _NEK5000_NEKRS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nek5000/nekRS adapter"
)


_logger = logging.getLogger("oktimas.nek5000_nekrs")


def is_nek5000_nekrs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEK5000_NEKRS_AVAILABLE


def nek5000_nekrs_memory_add(text: str, namespace: str = "nek5000_nekrs") -> str:
    """Store a note in the OKTIMAS memory layer under the Nek5000/nekRS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nek5000_nekrs_memory_search(query: str, namespace: str = "nek5000_nekrs", k: int = 3) -> list:
    """Search OKTIMAS memory for Nek5000/nekRS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nek5000_nekrs_get_info() -> dict:
    """Return Nek5000/nekRS integration info for discovery/registry."""
    return {
        "name": "Nek5000/nekRS",
        "repo": "https://github.com/Nek5000/nekRS",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEK5000_NEKRS_AVAILABLE,
        "load_error": _NEK5000_NEKRS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nek5000_nekrs_available",
            "nek5000_nekrs_memory_add",
            "nek5000_nekrs_memory_search",
        ],
    }


__all__ = [
    "is_nek5000_nekrs_available",
    "nek5000_nekrs_memory_add",
    "nek5000_nekrs_memory_search",
    "nek5000_nekrs_get_info",
]

if _NEK5000_NEKRS_AVAILABLE:
    _logger.info("Nek5000/nekRS adapter configured")
else:
    _logger.debug("Nek5000/nekRS adapter not configured")

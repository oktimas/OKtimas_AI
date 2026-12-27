"""Notte integration for OKTIMAS.

Notte (unverified) [27] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nottelabs/notte

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOTTE_URL',)
_NOTTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOTTE_ENDPOINT = _val
        break
_NOTTE_AVAILABLE = bool(_NOTTE_ENDPOINT)
_NOTTE_IMPORT_ERROR = None if _NOTTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Notte adapter"
)


_logger = logging.getLogger("oktimas.notte")


def is_notte_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOTTE_AVAILABLE


def notte_memory_add(text: str, namespace: str = "notte") -> str:
    """Store a note in the OKTIMAS memory layer under the Notte namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def notte_memory_search(query: str, namespace: str = "notte", k: int = 3) -> list:
    """Search OKTIMAS memory for Notte notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def notte_get_info() -> dict:
    """Return Notte integration info for discovery/registry."""
    return {
        "name": "Notte",
        "repo": "https://github.com/nottelabs/notte",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOTTE_AVAILABLE,
        "load_error": _NOTTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_notte_available",
            "notte_memory_add",
            "notte_memory_search",
        ],
    }


__all__ = [
    "is_notte_available",
    "notte_memory_add",
    "notte_memory_search",
    "notte_get_info",
]

if _NOTTE_AVAILABLE:
    _logger.info("Notte adapter configured")
else:
    _logger.debug("Notte adapter not configured")

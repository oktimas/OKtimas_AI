"""Raven integration for OKTIMAS.

Raven (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EverMind-AI/Raven

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAVEN_URL',)
_RAVEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAVEN_ENDPOINT = _val
        break
_RAVEN_AVAILABLE = bool(_RAVEN_ENDPOINT)
_RAVEN_IMPORT_ERROR = None if _RAVEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Raven adapter"
)


_logger = logging.getLogger("oktimas.raven")


def is_raven_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAVEN_AVAILABLE


def raven_memory_add(text: str, namespace: str = "raven") -> str:
    """Store a note in the OKTIMAS memory layer under the Raven namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def raven_memory_search(query: str, namespace: str = "raven", k: int = 3) -> list:
    """Search OKTIMAS memory for Raven notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def raven_get_info() -> dict:
    """Return Raven integration info for discovery/registry."""
    return {
        "name": "Raven",
        "repo": "https://github.com/EverMind-AI/Raven",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAVEN_AVAILABLE,
        "load_error": _RAVEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_raven_available",
            "raven_memory_add",
            "raven_memory_search",
        ],
    }


__all__ = [
    "is_raven_available",
    "raven_memory_add",
    "raven_memory_search",
    "raven_get_info",
]

if _RAVEN_AVAILABLE:
    _logger.info("Raven adapter configured")
else:
    _logger.debug("Raven adapter not configured")

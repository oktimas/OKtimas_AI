"""Polis integration for OKTIMAS.

Polis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/compdemocracy/polis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POLIS_URL',)
_POLIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POLIS_ENDPOINT = _val
        break
_POLIS_AVAILABLE = bool(_POLIS_ENDPOINT)
_POLIS_IMPORT_ERROR = None if _POLIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Polis adapter"
)


_logger = logging.getLogger("oktimas.polis")


def is_polis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POLIS_AVAILABLE


def polis_memory_add(text: str, namespace: str = "polis") -> str:
    """Store a note in the OKTIMAS memory layer under the Polis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polis_memory_search(query: str, namespace: str = "polis", k: int = 3) -> list:
    """Search OKTIMAS memory for Polis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polis_get_info() -> dict:
    """Return Polis integration info for discovery/registry."""
    return {
        "name": "Polis",
        "repo": "https://github.com/compdemocracy/polis",
        "license": "unverified",
        "kind": "adapter",
        "available": _POLIS_AVAILABLE,
        "load_error": _POLIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_polis_available",
            "polis_memory_add",
            "polis_memory_search",
        ],
    }


__all__ = [
    "is_polis_available",
    "polis_memory_add",
    "polis_memory_search",
    "polis_get_info",
]

if _POLIS_AVAILABLE:
    _logger.info("Polis adapter configured")
else:
    _logger.debug("Polis adapter not configured")

"""Aelvoxim integration for OKTIMAS.

Aelvoxim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/macor24/aelvoxim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AELVOXIM_URL',)
_AELVOXIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AELVOXIM_ENDPOINT = _val
        break
_AELVOXIM_AVAILABLE = bool(_AELVOXIM_ENDPOINT)
_AELVOXIM_IMPORT_ERROR = None if _AELVOXIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aelvoxim adapter"
)


_logger = logging.getLogger("oktimas.aelvoxim")


def is_aelvoxim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AELVOXIM_AVAILABLE


def aelvoxim_memory_add(text: str, namespace: str = "aelvoxim") -> str:
    """Store a note in the OKTIMAS memory layer under the Aelvoxim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aelvoxim_memory_search(query: str, namespace: str = "aelvoxim", k: int = 3) -> list:
    """Search OKTIMAS memory for Aelvoxim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aelvoxim_get_info() -> dict:
    """Return Aelvoxim integration info for discovery/registry."""
    return {
        "name": "Aelvoxim",
        "repo": "https://github.com/macor24/aelvoxim",
        "license": "unverified",
        "kind": "adapter",
        "available": _AELVOXIM_AVAILABLE,
        "load_error": _AELVOXIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aelvoxim_available",
            "aelvoxim_memory_add",
            "aelvoxim_memory_search",
        ],
    }


__all__ = [
    "is_aelvoxim_available",
    "aelvoxim_memory_add",
    "aelvoxim_memory_search",
    "aelvoxim_get_info",
]

if _AELVOXIM_AVAILABLE:
    _logger.info("Aelvoxim adapter configured")
else:
    _logger.debug("Aelvoxim adapter not configured")

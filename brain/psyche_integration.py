"""Psyche integration for OKTIMAS.

Psyche (unverified) [403] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PsycheFoundation/nousnet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PSYCHE_URL',)
_PSYCHE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PSYCHE_ENDPOINT = _val
        break
_PSYCHE_AVAILABLE = bool(_PSYCHE_ENDPOINT)
_PSYCHE_IMPORT_ERROR = None if _PSYCHE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Psyche adapter"
)


_logger = logging.getLogger("oktimas.psyche")


def is_psyche_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PSYCHE_AVAILABLE


def psyche_memory_add(text: str, namespace: str = "psyche") -> str:
    """Store a note in the OKTIMAS memory layer under the Psyche namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def psyche_memory_search(query: str, namespace: str = "psyche", k: int = 3) -> list:
    """Search OKTIMAS memory for Psyche notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def psyche_get_info() -> dict:
    """Return Psyche integration info for discovery/registry."""
    return {
        "name": "Psyche",
        "repo": "https://github.com/PsycheFoundation/nousnet",
        "license": "unverified",
        "kind": "adapter",
        "available": _PSYCHE_AVAILABLE,
        "load_error": _PSYCHE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_psyche_available",
            "psyche_memory_add",
            "psyche_memory_search",
        ],
    }


__all__ = [
    "is_psyche_available",
    "psyche_memory_add",
    "psyche_memory_search",
    "psyche_get_info",
]

if _PSYCHE_AVAILABLE:
    _logger.info("Psyche adapter configured")
else:
    _logger.debug("Psyche adapter not configured")

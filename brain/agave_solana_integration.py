"""Agave (Solana) integration for OKTIMAS.

Agave (Solana) (unverified) [500] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anza-xyz/agave

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGAVE_SOLANA_URL',)
_AGAVE_SOLANA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGAVE_SOLANA_ENDPOINT = _val
        break
_AGAVE_SOLANA_AVAILABLE = bool(_AGAVE_SOLANA_ENDPOINT)
_AGAVE_SOLANA_IMPORT_ERROR = None if _AGAVE_SOLANA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agave (Solana) adapter"
)


_logger = logging.getLogger("oktimas.agave_solana")


def is_agave_solana_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGAVE_SOLANA_AVAILABLE


def agave_solana_memory_add(text: str, namespace: str = "agave_solana") -> str:
    """Store a note in the OKTIMAS memory layer under the Agave (Solana) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agave_solana_memory_search(query: str, namespace: str = "agave_solana", k: int = 3) -> list:
    """Search OKTIMAS memory for Agave (Solana) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agave_solana_get_info() -> dict:
    """Return Agave (Solana) integration info for discovery/registry."""
    return {
        "name": "Agave (Solana)",
        "repo": "https://github.com/anza-xyz/agave",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGAVE_SOLANA_AVAILABLE,
        "load_error": _AGAVE_SOLANA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agave_solana_available",
            "agave_solana_memory_add",
            "agave_solana_memory_search",
        ],
    }


__all__ = [
    "is_agave_solana_available",
    "agave_solana_memory_add",
    "agave_solana_memory_search",
    "agave_solana_get_info",
]

if _AGAVE_SOLANA_AVAILABLE:
    _logger.info("Agave (Solana) adapter configured")
else:
    _logger.debug("Agave (Solana) adapter not configured")

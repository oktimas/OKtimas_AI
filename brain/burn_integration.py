"""Burn integration for OKTIMAS.

Burn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tracel-ai/burn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BURN_URL',)
_BURN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BURN_ENDPOINT = _val
        break
_BURN_AVAILABLE = bool(_BURN_ENDPOINT)
_BURN_IMPORT_ERROR = None if _BURN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Burn adapter"
)


_logger = logging.getLogger("oktimas.burn")


def is_burn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BURN_AVAILABLE


def burn_memory_add(text: str, namespace: str = "burn") -> str:
    """Store a note in the OKTIMAS memory layer under the Burn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def burn_memory_search(query: str, namespace: str = "burn", k: int = 3) -> list:
    """Search OKTIMAS memory for Burn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def burn_get_info() -> dict:
    """Return Burn integration info for discovery/registry."""
    return {
        "name": "Burn",
        "repo": "https://github.com/tracel-ai/burn",
        "license": "unverified",
        "kind": "adapter",
        "available": _BURN_AVAILABLE,
        "load_error": _BURN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_burn_available",
            "burn_memory_add",
            "burn_memory_search",
        ],
    }


__all__ = [
    "is_burn_available",
    "burn_memory_add",
    "burn_memory_search",
    "burn_get_info",
]

if _BURN_AVAILABLE:
    _logger.info("Burn adapter configured")
else:
    _logger.debug("Burn adapter not configured")

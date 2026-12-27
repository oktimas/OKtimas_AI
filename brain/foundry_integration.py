"""Foundry integration for OKTIMAS.

Foundry (unverified) [617] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foundry-rs/foundry

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FOUNDRY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOUNDRY_ENDPOINT = _val
        break
_FOUNDRY_AVAILABLE = bool(_FOUNDRY_ENDPOINT)
_FOUNDRY_IMPORT_ERROR = None if _FOUNDRY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Foundry adapter"
)


_logger = logging.getLogger("oktimas.foundry")


def is_foundry_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOUNDRY_AVAILABLE


def foundry_memory_add(text: str, namespace: str = "foundry") -> str:
    """Store a note in the OKTIMAS memory layer under the Foundry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foundry_memory_search(query: str, namespace: str = "foundry", k: int = 3) -> list:
    """Search OKTIMAS memory for Foundry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foundry_get_info() -> dict:
    """Return Foundry integration info for discovery/registry."""
    return {
        "name": "Foundry",
        "repo": "https://github.com/foundry-rs/foundry",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOUNDRY_AVAILABLE,
        "load_error": _FOUNDRY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foundry_available",
            "foundry_memory_add",
            "foundry_memory_search",
        ],
    }


__all__ = [
    "is_foundry_available",
    "foundry_memory_add",
    "foundry_memory_search",
    "foundry_get_info",
]

if _FOUNDRY_AVAILABLE:
    _logger.info("Foundry adapter configured")
else:
    _logger.debug("Foundry adapter not configured")

"""Synapse integration for OKTIMAS.

Synapse (unverified) [694] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/matrix-org/synapse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYNAPSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYNAPSE_ENDPOINT = _val
        break
_SYNAPSE_AVAILABLE = bool(_SYNAPSE_ENDPOINT)
_SYNAPSE_IMPORT_ERROR = None if _SYNAPSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Synapse adapter"
)


_logger = logging.getLogger("oktimas.synapse")


def is_synapse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYNAPSE_AVAILABLE


def synapse_memory_add(text: str, namespace: str = "synapse") -> str:
    """Store a note in the OKTIMAS memory layer under the Synapse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def synapse_memory_search(query: str, namespace: str = "synapse", k: int = 3) -> list:
    """Search OKTIMAS memory for Synapse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def synapse_get_info() -> dict:
    """Return Synapse integration info for discovery/registry."""
    return {
        "name": "Synapse",
        "repo": "https://github.com/matrix-org/synapse",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYNAPSE_AVAILABLE,
        "load_error": _SYNAPSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_synapse_available",
            "synapse_memory_add",
            "synapse_memory_search",
        ],
    }


__all__ = [
    "is_synapse_available",
    "synapse_memory_add",
    "synapse_memory_search",
    "synapse_get_info",
]

if _SYNAPSE_AVAILABLE:
    _logger.info("Synapse adapter configured")
else:
    _logger.debug("Synapse adapter not configured")

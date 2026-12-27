"""Agentage Memory integration for OKTIMAS.

Agentage Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentage/server-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTAGE_MEMORY_URL',)
_AGENTAGE_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTAGE_MEMORY_ENDPOINT = _val
        break
_AGENTAGE_MEMORY_AVAILABLE = bool(_AGENTAGE_MEMORY_ENDPOINT)
_AGENTAGE_MEMORY_IMPORT_ERROR = None if _AGENTAGE_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentage Memory adapter"
)


_logger = logging.getLogger("oktimas.agentage_memory")


def is_agentage_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTAGE_MEMORY_AVAILABLE


def agentage_memory_memory_add(text: str, namespace: str = "agentage_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentage Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentage_memory_memory_search(query: str, namespace: str = "agentage_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentage Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentage_memory_get_info() -> dict:
    """Return Agentage Memory integration info for discovery/registry."""
    return {
        "name": "Agentage Memory",
        "repo": "https://github.com/agentage/server-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTAGE_MEMORY_AVAILABLE,
        "load_error": _AGENTAGE_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentage_memory_available",
            "agentage_memory_memory_add",
            "agentage_memory_memory_search",
        ],
    }


__all__ = [
    "is_agentage_memory_available",
    "agentage_memory_memory_add",
    "agentage_memory_memory_search",
    "agentage_memory_get_info",
]

if _AGENTAGE_MEMORY_AVAILABLE:
    _logger.info("Agentage Memory adapter configured")
else:
    _logger.debug("Agentage Memory adapter not configured")

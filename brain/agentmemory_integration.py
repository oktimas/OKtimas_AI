"""agentmemory integration for OKTIMAS.

agentmemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rohitg00/agentmemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTMEMORY_URL',)
_AGENTMEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTMEMORY_ENDPOINT = _val
        break
_AGENTMEMORY_AVAILABLE = bool(_AGENTMEMORY_ENDPOINT)
_AGENTMEMORY_IMPORT_ERROR = None if _AGENTMEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentmemory adapter"
)


_logger = logging.getLogger("oktimas.agentmemory")


def is_agentmemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTMEMORY_AVAILABLE


def agentmemory_memory_add(text: str, namespace: str = "agentmemory") -> str:
    """Store a note in the OKTIMAS memory layer under the agentmemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentmemory_memory_search(query: str, namespace: str = "agentmemory", k: int = 3) -> list:
    """Search OKTIMAS memory for agentmemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentmemory_get_info() -> dict:
    """Return agentmemory integration info for discovery/registry."""
    return {
        "name": "agentmemory",
        "repo": "https://github.com/rohitg00/agentmemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTMEMORY_AVAILABLE,
        "load_error": _AGENTMEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentmemory_available",
            "agentmemory_memory_add",
            "agentmemory_memory_search",
        ],
    }


__all__ = [
    "is_agentmemory_available",
    "agentmemory_memory_add",
    "agentmemory_memory_search",
    "agentmemory_get_info",
]

if _AGENTMEMORY_AVAILABLE:
    _logger.info("agentmemory adapter configured")
else:
    _logger.debug("agentmemory adapter not configured")

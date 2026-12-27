"""AgentWorkingMemory integration for OKTIMAS.

AgentWorkingMemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentworkingmemory/agentworkingmemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTWORKINGMEMORY_URL',)
_AGENTWORKINGMEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTWORKINGMEMORY_ENDPOINT = _val
        break
_AGENTWORKINGMEMORY_AVAILABLE = bool(_AGENTWORKINGMEMORY_ENDPOINT)
_AGENTWORKINGMEMORY_IMPORT_ERROR = None if _AGENTWORKINGMEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentWorkingMemory adapter"
)


_logger = logging.getLogger("oktimas.agentworkingmemory")


def is_agentworkingmemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTWORKINGMEMORY_AVAILABLE


def agentworkingmemory_memory_add(text: str, namespace: str = "agentworkingmemory") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentWorkingMemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentworkingmemory_memory_search(query: str, namespace: str = "agentworkingmemory", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentWorkingMemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentworkingmemory_get_info() -> dict:
    """Return AgentWorkingMemory integration info for discovery/registry."""
    return {
        "name": "AgentWorkingMemory",
        "repo": "https://github.com/agentworkingmemory/agentworkingmemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTWORKINGMEMORY_AVAILABLE,
        "load_error": _AGENTWORKINGMEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentworkingmemory_available",
            "agentworkingmemory_memory_add",
            "agentworkingmemory_memory_search",
        ],
    }


__all__ = [
    "is_agentworkingmemory_available",
    "agentworkingmemory_memory_add",
    "agentworkingmemory_memory_search",
    "agentworkingmemory_get_info",
]

if _AGENTWORKINGMEMORY_AVAILABLE:
    _logger.info("AgentWorkingMemory adapter configured")
else:
    _logger.debug("AgentWorkingMemory adapter not configured")

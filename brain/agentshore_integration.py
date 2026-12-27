"""AgentShore integration for OKTIMAS.

AgentShore (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SuperSwinkAI/Swink-AgentShore

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTSHORE_URL',)
_AGENTSHORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTSHORE_ENDPOINT = _val
        break
_AGENTSHORE_AVAILABLE = bool(_AGENTSHORE_ENDPOINT)
_AGENTSHORE_IMPORT_ERROR = None if _AGENTSHORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentShore adapter"
)


_logger = logging.getLogger("oktimas.agentshore")


def is_agentshore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTSHORE_AVAILABLE


def agentshore_memory_add(text: str, namespace: str = "agentshore") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentShore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentshore_memory_search(query: str, namespace: str = "agentshore", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentShore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentshore_get_info() -> dict:
    """Return AgentShore integration info for discovery/registry."""
    return {
        "name": "AgentShore",
        "repo": "https://github.com/SuperSwinkAI/Swink-AgentShore",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTSHORE_AVAILABLE,
        "load_error": _AGENTSHORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentshore_available",
            "agentshore_memory_add",
            "agentshore_memory_search",
        ],
    }


__all__ = [
    "is_agentshore_available",
    "agentshore_memory_add",
    "agentshore_memory_search",
    "agentshore_get_info",
]

if _AGENTSHORE_AVAILABLE:
    _logger.info("AgentShore adapter configured")
else:
    _logger.debug("AgentShore adapter not configured")

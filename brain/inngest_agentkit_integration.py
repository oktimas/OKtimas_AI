"""Inngest AgentKit integration for OKTIMAS.

Inngest AgentKit (unverified) [284] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inngest/agent-kit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INNGEST_AGENTKIT_URL',)
_INNGEST_AGENTKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INNGEST_AGENTKIT_ENDPOINT = _val
        break
_INNGEST_AGENTKIT_AVAILABLE = bool(_INNGEST_AGENTKIT_ENDPOINT)
_INNGEST_AGENTKIT_IMPORT_ERROR = None if _INNGEST_AGENTKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Inngest AgentKit adapter"
)


_logger = logging.getLogger("oktimas.inngest_agentkit")


def is_inngest_agentkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INNGEST_AGENTKIT_AVAILABLE


def inngest_agentkit_memory_add(text: str, namespace: str = "inngest_agentkit") -> str:
    """Store a note in the OKTIMAS memory layer under the Inngest AgentKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inngest_agentkit_memory_search(query: str, namespace: str = "inngest_agentkit", k: int = 3) -> list:
    """Search OKTIMAS memory for Inngest AgentKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inngest_agentkit_get_info() -> dict:
    """Return Inngest AgentKit integration info for discovery/registry."""
    return {
        "name": "Inngest AgentKit",
        "repo": "https://github.com/inngest/agent-kit",
        "license": "unverified",
        "kind": "adapter",
        "available": _INNGEST_AGENTKIT_AVAILABLE,
        "load_error": _INNGEST_AGENTKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inngest_agentkit_available",
            "inngest_agentkit_memory_add",
            "inngest_agentkit_memory_search",
        ],
    }


__all__ = [
    "is_inngest_agentkit_available",
    "inngest_agentkit_memory_add",
    "inngest_agentkit_memory_search",
    "inngest_agentkit_get_info",
]

if _INNGEST_AGENTKIT_AVAILABLE:
    _logger.info("Inngest AgentKit adapter configured")
else:
    _logger.debug("Inngest AgentKit adapter not configured")

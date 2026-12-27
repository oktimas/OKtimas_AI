"""AgentQL integration for OKTIMAS.

AgentQL (unverified) [37] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tinyfish-io/agentql

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTQL_URL',)
_AGENTQL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTQL_ENDPOINT = _val
        break
_AGENTQL_AVAILABLE = bool(_AGENTQL_ENDPOINT)
_AGENTQL_IMPORT_ERROR = None if _AGENTQL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentQL adapter"
)


_logger = logging.getLogger("oktimas.agentql")


def is_agentql_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTQL_AVAILABLE


def agentql_memory_add(text: str, namespace: str = "agentql") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentql_memory_search(query: str, namespace: str = "agentql", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentql_get_info() -> dict:
    """Return AgentQL integration info for discovery/registry."""
    return {
        "name": "AgentQL",
        "repo": "https://github.com/tinyfish-io/agentql",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTQL_AVAILABLE,
        "load_error": _AGENTQL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentql_available",
            "agentql_memory_add",
            "agentql_memory_search",
        ],
    }


__all__ = [
    "is_agentql_available",
    "agentql_memory_add",
    "agentql_memory_search",
    "agentql_get_info",
]

if _AGENTQL_AVAILABLE:
    _logger.info("AgentQL adapter configured")
else:
    _logger.debug("AgentQL adapter not configured")

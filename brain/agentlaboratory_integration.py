"""Agent Laboratory integration for OKTIMAS.

Agent Laboratory (unverified) [1032] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SamuelSchmidgall/AgentLaboratory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTLABORATORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTLABORATORY_ENDPOINT = _val
        break
_AGENTLABORATORY_AVAILABLE = bool(_AGENTLABORATORY_ENDPOINT)
_AGENTLABORATORY_IMPORT_ERROR = None if _AGENTLABORATORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Laboratory adapter"
)


_logger = logging.getLogger("oktimas.agentlaboratory")


def is_agentlaboratory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTLABORATORY_AVAILABLE


def agentlaboratory_memory_add(text: str, namespace: str = "agentlaboratory") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Laboratory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentlaboratory_memory_search(query: str, namespace: str = "agentlaboratory", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Laboratory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentlaboratory_get_info() -> dict:
    """Return Agent Laboratory integration info for discovery/registry."""
    return {
        "name": "Agent Laboratory",
        "repo": "https://github.com/SamuelSchmidgall/AgentLaboratory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTLABORATORY_AVAILABLE,
        "load_error": _AGENTLABORATORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentlaboratory_available",
            "agentlaboratory_memory_add",
            "agentlaboratory_memory_search",
        ],
    }


__all__ = [
    "is_agentlaboratory_available",
    "agentlaboratory_memory_add",
    "agentlaboratory_memory_search",
    "agentlaboratory_get_info",
]

if _AGENTLABORATORY_AVAILABLE:
    _logger.info("Agent Laboratory adapter configured")
else:
    _logger.debug("Agent Laboratory adapter not configured")

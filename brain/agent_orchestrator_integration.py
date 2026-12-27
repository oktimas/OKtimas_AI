"""agent-orchestrator integration for OKTIMAS.

agent-orchestrator (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OrchestratorInc/agent-orchestrator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_ORCHESTRATOR_URL',)
_AGENT_ORCHESTRATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_ORCHESTRATOR_ENDPOINT = _val
        break
_AGENT_ORCHESTRATOR_AVAILABLE = bool(_AGENT_ORCHESTRATOR_ENDPOINT)
_AGENT_ORCHESTRATOR_IMPORT_ERROR = None if _AGENT_ORCHESTRATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-orchestrator adapter"
)


_logger = logging.getLogger("oktimas.agent_orchestrator")


def is_agent_orchestrator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_ORCHESTRATOR_AVAILABLE


def agent_orchestrator_memory_add(text: str, namespace: str = "agent_orchestrator") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-orchestrator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_orchestrator_memory_search(query: str, namespace: str = "agent_orchestrator", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-orchestrator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_orchestrator_get_info() -> dict:
    """Return agent-orchestrator integration info for discovery/registry."""
    return {
        "name": "agent-orchestrator",
        "repo": "https://github.com/OrchestratorInc/agent-orchestrator",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_ORCHESTRATOR_AVAILABLE,
        "load_error": _AGENT_ORCHESTRATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_orchestrator_available",
            "agent_orchestrator_memory_add",
            "agent_orchestrator_memory_search",
        ],
    }


__all__ = [
    "is_agent_orchestrator_available",
    "agent_orchestrator_memory_add",
    "agent_orchestrator_memory_search",
    "agent_orchestrator_get_info",
]

if _AGENT_ORCHESTRATOR_AVAILABLE:
    _logger.info("agent-orchestrator adapter configured")
else:
    _logger.debug("agent-orchestrator adapter not configured")

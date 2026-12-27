"""agent-orchestrator integration for OKTIMAS.

agent-orchestrator (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/orchestratorinc/agent-orchestrator

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORCHESTRATORINC_AGENT_ORCHESTRATOR_URL',)
_ORCHESTRATORINC_AGENT_ORCHESTRATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORCHESTRATORINC_AGENT_ORCHESTRATOR_ENDPOINT = _val
        break
_ORCHESTRATORINC_AGENT_ORCHESTRATOR_AVAILABLE = bool(_ORCHESTRATORINC_AGENT_ORCHESTRATOR_ENDPOINT)
_ORCHESTRATORINC_AGENT_ORCHESTRATOR_IMPORT_ERROR = None if _ORCHESTRATORINC_AGENT_ORCHESTRATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-orchestrator adapter"
)


_logger = logging.getLogger("oktimas.orchestratorinc_agent_orchestrator")


def is_orchestratorinc_agent_orchestrator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORCHESTRATORINC_AGENT_ORCHESTRATOR_AVAILABLE


def orchestratorinc_agent_orchestrator_memory_add(text: str, namespace: str = "orchestratorinc_agent_orchestrator") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-orchestrator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orchestratorinc_agent_orchestrator_memory_search(query: str, namespace: str = "orchestratorinc_agent_orchestrator", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-orchestrator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orchestratorinc_agent_orchestrator_get_info() -> dict:
    """Return agent-orchestrator integration info for discovery/registry."""
    return {
        "name": "agent-orchestrator",
        "repo": "https://github.com/orchestratorinc/agent-orchestrator",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ORCHESTRATORINC_AGENT_ORCHESTRATOR_AVAILABLE,
        "load_error": _ORCHESTRATORINC_AGENT_ORCHESTRATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orchestratorinc_agent_orchestrator_available",
            "orchestratorinc_agent_orchestrator_memory_add",
            "orchestratorinc_agent_orchestrator_memory_search",
        ],
    }


__all__ = [
    "is_orchestratorinc_agent_orchestrator_available",
    "orchestratorinc_agent_orchestrator_memory_add",
    "orchestratorinc_agent_orchestrator_memory_search",
    "orchestratorinc_agent_orchestrator_get_info",
]

if _ORCHESTRATORINC_AGENT_ORCHESTRATOR_AVAILABLE:
    _logger.info("agent-orchestrator adapter configured")
else:
    _logger.debug("agent-orchestrator adapter not configured")
